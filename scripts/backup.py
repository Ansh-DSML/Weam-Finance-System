"""
FILE: scripts/backup.py
DOES: Makes, checks, restores and prunes the daily backup of everything that cannot be rebuilt from the repository (Task 11.1): the WordPress database, the lead database and the uploads folder.
HOLDS: One archive per run, weam-backup-<UTC time>.tar.gz, with a manifest (sha256, size and row counts per part). SQLite databases (the local stack) are copied with SQLite's own
      online-backup call, so a running site is safe to copy; MySQL and PostgreSQL (production) use mysqldump and pg_dump with the password passed in the environment, never on the
      command line. verify() re-reads the archive and checks every hash; restore() unpacks into a folder you name (it never writes over a live site); drill() = verify + restore +
      database integrity check + row counts compared with the manifest, in a temporary folder that is deleted afterwards; prune() keeps 30 days and always keeps the newest archive.
      The archive holds personal data (leads): store it encrypted, outside the web server, with its own access list (docs/SECURITY.md).
Run:  python scripts/backup.py backup --dest D:/backups [--wp-sqlite FILE | --wp-mysql] [--lead-db URL] [--uploads DIR] [--keep-days 30]
      python scripts/backup.py drill D:/backups/weam-backup-....tar.gz
      python scripts/backup.py restore ARCHIVE --into EMPTY_FOLDER      python scripts/backup.py prune --dest D:/backups --keep-days 30
"""
import argparse
import contextlib
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tarfile
import tempfile
import zlib
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
TOOLS = Path.home() / "weam-tools"
NAME_RE = re.compile(r"^weam-backup-(\d{8}T\d{6}Z)\.tar\.gz$")
FORMAT = 1


class BackupError(Exception):
    """Something a person must look at: a missing tool, a failed dump, a hash that does not match. The message never contains a password."""


# ---- helpers --------------------------------------------------------------------------------------------------
def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def local_wp_sqlite() -> Path | None:
    """The local no-Docker stack keeps WordPress in database/.ht.<random>/.ht.sqlite (the folder name is random on purpose)."""
    found = sorted((TOOLS / "wp" / "wp-content" / "database").glob(".ht.*/.ht.sqlite"))
    return found[0] if found else None


def sqlite_path_from_url(url: str) -> Path | None:
    """sqlite:///C:/x/lead.db -> C:/x/lead.db (None when the URL is not SQLite)."""
    if not url.startswith("sqlite"):
        return None
    p = urlparse(url)
    raw = unquote(p.path)
    if re.match(r"^/[A-Za-z]:", raw):
        raw = raw[1:]
    return Path(raw[1:] if raw.startswith("//") else raw) if raw else None


def sqlite_snapshot(src: Path, dest: Path) -> dict[str, int]:
    """Copy a live SQLite database with the online-backup API (consistent even while the site writes), then return its row counts."""
    if not src.exists():
        raise BackupError(f"database file not found: {src}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    source = sqlite3.connect(f"file:{src.as_posix()}?mode=ro", uri=True, timeout=30)
    target = sqlite3.connect(dest)
    try:
        source.backup(target)
    finally:
        target.close()
        source.close()
    return sqlite_counts(dest)


def sqlite_counts(db: Path) -> dict[str, int]:
    con = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    try:
        tables = [r[0] for r in con.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%' order by name")]
        return {t: con.execute(f'select count(*) from "{t}"').fetchone()[0] for t in tables}
    finally:
        con.close()


def mysql_command(env: dict[str, str]) -> tuple[list[str], dict[str, str]]:
    """mysqldump for the WordPress database. The password goes in MYSQL_PWD, so it is not visible in the process list."""
    for k in ("WP_DB_NAME", "WP_DB_USER", "WP_DB_PASSWORD"):
        if not env.get(k):
            raise BackupError(f"{k} is not set")
    host, _, port = env.get("WP_DB_HOST", "127.0.0.1").partition(":")
    argv = ["mysqldump", "--single-transaction", "--quick", "--no-tablespaces", "-h", host, "-P", port or "3306", "-u", env["WP_DB_USER"], env["WP_DB_NAME"]]
    return argv, {"MYSQL_PWD": env["WP_DB_PASSWORD"]}


def postgres_command(url: str) -> tuple[list[str], dict[str, str]]:
    """pg_dump (custom format: compressed, restorable table by table) for the lead database. The password goes in PGPASSWORD."""
    p = urlparse(url.replace("postgresql+psycopg://", "postgresql://").replace("postgres://", "postgresql://"))
    if p.scheme != "postgresql" or not p.hostname or not p.path.strip("/"):
        raise BackupError("the lead database URL is not a PostgreSQL URL")
    argv = ["pg_dump", "--format=custom", "--no-owner", "-h", p.hostname, "-p", str(p.port or 5432), "-U", unquote(p.username or "postgres"), "-d", p.path.strip("/")]
    return argv, ({"PGPASSWORD": unquote(p.password)} if p.password else {})


def run_dump(argv: list[str], extra_env: dict[str, str], out: Path) -> None:
    if shutil.which(argv[0]) is None:
        raise BackupError(f"{argv[0]} is not installed on this machine (install the database client tools)")
    with out.open("wb") as f:
        r = subprocess.run(argv, env={**os.environ, **extra_env}, stdout=f, stderr=subprocess.PIPE, timeout=3600)
    if r.returncode != 0:
        msg = r.stderr.decode("utf-8", "replace").strip().splitlines()[-1:] or ["no message"]
        raise BackupError(f"{argv[0]} failed: {msg[0][:200]}")
    if out.stat().st_size == 0:
        raise BackupError(f"{argv[0]} produced an empty file")


# ---- backup ---------------------------------------------------------------------------------------------------
def create_backup(dest: Path, *, wp_sqlite: Path | None = None, wp_mysql_env: dict[str, str] | None = None, lead_url: str = "",
                  uploads: Path | None = None, now: datetime | None = None) -> Path:
    now = now or datetime.now(UTC)
    dest.mkdir(parents=True, exist_ok=True)
    name = f"weam-backup-{now.strftime('%Y%m%dT%H%M%SZ')}.tar.gz"
    final = dest / name
    if final.exists():
        raise BackupError(f"{name} already exists")
    parts: list[dict] = []
    with tempfile.TemporaryDirectory(prefix="weam-backup-") as tmp:
        work = Path(tmp)
        if wp_sqlite is not None:
            counts = sqlite_snapshot(wp_sqlite, work / "wordpress.sqlite")
            parts.append({"name": "wordpress.sqlite", "kind": "sqlite", "tables": counts})
        elif wp_mysql_env is not None:
            argv, env = mysql_command(wp_mysql_env)
            run_dump(argv, env, work / "wordpress.sql")
            parts.append({"name": "wordpress.sql", "kind": "mysql-dump"})
        lead_sqlite = sqlite_path_from_url(lead_url) if lead_url else None
        if lead_sqlite is not None:
            counts = sqlite_snapshot(lead_sqlite, work / "lead.sqlite")
            parts.append({"name": "lead.sqlite", "kind": "sqlite", "tables": counts})
        elif lead_url:
            argv, env = postgres_command(lead_url)
            run_dump(argv, env, work / "lead.dump")
            parts.append({"name": "lead.dump", "kind": "pg-dump"})
        for part in parts:
            f = work / part["name"]
            part["bytes"], part["sha256"] = f.stat().st_size, sha256_file(f)
        files: list[tuple[Path, str]] = []
        if uploads is not None and uploads.exists():
            for p in sorted(uploads.rglob("*")):
                if p.is_file() and not p.is_symlink():
                    files.append((p, "uploads/" + p.relative_to(uploads).as_posix()))
            listing = hashlib.sha256()
            for p, arc in files:
                listing.update(f"{arc}\0{sha256_file(p)}\n".encode())
            parts.append({"name": "uploads", "kind": "files", "files": len(files), "bytes": sum(p.stat().st_size for p, _ in files), "sha256": listing.hexdigest()})
        if not parts:
            raise BackupError("nothing to back up: give --wp-sqlite or --wp-mysql, --lead-db and/or --uploads")
        manifest = {"format": FORMAT, "created": now.isoformat(), "parts": parts}
        (work / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        partial = dest / (name + ".partial")
        with tarfile.open(partial, "w:gz") as tar:
            tar.add(work / "manifest.json", arcname="manifest.json")
            for part in parts:
                if part["kind"] != "files":
                    tar.add(work / part["name"], arcname=part["name"])
            for p, arc in files:
                tar.add(p, arcname=arc, recursive=False)
        partial.replace(final)                      # a half-written archive never has the real name
    with contextlib.suppress(OSError):
        final.chmod(0o600)
    return final


# ---- verify / restore / drill ---------------------------------------------------------------------------------
def _safe_extract(archive: Path, into: Path) -> None:
    into.mkdir(parents=True, exist_ok=True)
    root = into.resolve()
    try:
        with tarfile.open(archive, "r:gz") as tar:
            for m in tar.getmembers():
                target = (into / m.name).resolve()
                if not (m.isfile() or m.isdir()) or m.name.startswith(("/", "\\")) or ".." in Path(m.name).parts or root not in (target, *target.parents):
                    raise BackupError(f"unsafe entry in archive: {m.name[:80]!r}")
            tar.extractall(into, filter="data")
    except (tarfile.TarError, EOFError, OSError, zlib.error) as e:
        raise BackupError(f"the archive cannot be read ({type(e).__name__})") from e


def _read_manifest(folder: Path) -> dict:
    mf = folder / "manifest.json"
    if not mf.exists():
        raise BackupError("the archive has no manifest.json")
    m = json.loads(mf.read_text(encoding="utf-8"))
    if m.get("format") != FORMAT or not isinstance(m.get("parts"), list):
        raise BackupError("the manifest is not in a format this tool knows")
    return m


def _check_parts(folder: Path, manifest: dict) -> None:
    for part in manifest["parts"]:
        if part["kind"] == "files":
            listing = hashlib.sha256()
            base = folder / "uploads"
            found = sorted(p for p in base.rglob("*") if p.is_file()) if base.exists() else []
            for p in found:
                listing.update(f"uploads/{p.relative_to(base).as_posix()}\0{sha256_file(p)}\n".encode())
            if len(found) != part["files"] or listing.hexdigest() != part["sha256"]:
                raise BackupError("the uploads folder in the archive does not match its manifest")
            continue
        f = folder / part["name"]
        if not f.exists():
            raise BackupError(f"{part['name']} is missing from the archive")
        if f.stat().st_size != part["bytes"] or sha256_file(f) != part["sha256"]:
            raise BackupError(f"{part['name']} does not match its checksum (damaged or changed)")


def verify(archive: Path) -> dict:
    """Checks every checksum and, for SQLite parts, that the database opens, passes integrity_check and has the recorded row counts."""
    with tempfile.TemporaryDirectory(prefix="weam-verify-") as tmp:
        _safe_extract(archive, Path(tmp))
        manifest = _read_manifest(Path(tmp))
        _check_parts(Path(tmp), manifest)
        for part in manifest["parts"]:
            if part["kind"] == "sqlite":
                db = Path(tmp) / part["name"]
                con = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
                try:
                    if con.execute("pragma integrity_check").fetchone()[0] != "ok":
                        raise BackupError(f"{part['name']} failed SQLite's integrity check")
                finally:
                    con.close()
                if sqlite_counts(db) != part["tables"]:
                    raise BackupError(f"{part['name']} row counts differ from the manifest")
            elif part["kind"] == "mysql-dump":
                tail = (Path(tmp) / part["name"]).read_bytes()[-400:]
                if b"Dump completed" not in tail:
                    raise BackupError("the MySQL dump is cut short (no 'Dump completed' line)")
            elif part["kind"] == "pg-dump" and (Path(tmp) / part["name"]).read_bytes()[:5] != b"PGDMP":
                raise BackupError("the PostgreSQL dump is not in pg_dump custom format")
        return {"created": manifest["created"], "parts": [{k: v for k, v in p.items() if k != "tables"} | ({"tables": len(p["tables"])} if "tables" in p else {}) for p in manifest["parts"]]}


def restore(archive: Path, into: Path) -> dict:
    """Unpack into an empty folder after verifying. Putting the files back into a live site is a deliberate manual step (docs/SECURITY.md runbook)."""
    if into.exists() and any(into.iterdir()):
        raise BackupError(f"{into} is not empty: restore only into a new or empty folder")
    report = verify(archive)
    _safe_extract(archive, into)
    return report


def drill(archive: Path) -> dict:
    """The restore drill: restore into a temporary folder, check the result as a site would use it, delete the folder."""
    with tempfile.TemporaryDirectory(prefix="weam-drill-") as tmp:
        target = Path(tmp) / "restored"
        report = restore(archive, target)
        report["restored_files"] = sum(1 for p in target.rglob("*") if p.is_file())
        return report


# ---- prune ----------------------------------------------------------------------------------------------------
def archive_time(name: str) -> datetime | None:
    m = NAME_RE.match(name)
    return datetime.strptime(m.group(1), "%Y%m%dT%H%M%SZ").replace(tzinfo=UTC) if m else None


def prune(dest: Path, keep_days: int = 30, now: datetime | None = None) -> list[str]:
    """Delete archives older than keep_days (by the time in the file name). Other files are never touched and the newest archive is never deleted."""
    if keep_days < 1:
        raise BackupError("keep at least 1 day")
    now = now or datetime.now(UTC)
    dated = sorted(((archive_time(p.name), p) for p in dest.iterdir() if p.is_file() and archive_time(p.name)), key=lambda x: x[0])
    removed = []
    for when, path in dated[:-1]:                    # [:-1]: the newest one stays even if the schedule has stalled
        if now - when > timedelta(days=keep_days):
            path.unlink()
            removed.append(path.name)
    return removed


# ---- command line ---------------------------------------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("backup")
    b.add_argument("--dest", required=True, type=Path)
    g = b.add_mutually_exclusive_group()
    g.add_argument("--wp-sqlite", type=Path, help="WordPress SQLite file, or the word auto for the local stack")
    g.add_argument("--wp-mysql", action="store_true", help="dump MySQL using WP_DB_HOST, WP_DB_NAME, WP_DB_USER, WP_DB_PASSWORD from the environment")
    b.add_argument("--lead-db", default=os.getenv("LEAD_DATABASE_URL", ""), help="lead database URL (default: LEAD_DATABASE_URL)")
    b.add_argument("--uploads", type=Path)
    b.add_argument("--keep-days", type=int, default=30)
    for name in ("verify", "drill"):
        sub.add_parser(name).add_argument("archive", type=Path)
    r = sub.add_parser("restore")
    r.add_argument("archive", type=Path)
    r.add_argument("--into", required=True, type=Path)
    pr = sub.add_parser("prune")
    pr.add_argument("--dest", required=True, type=Path)
    pr.add_argument("--keep-days", type=int, default=30)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "backup":
            if a.wp_sqlite is not None and str(a.wp_sqlite) == "auto":
                a.wp_sqlite = local_wp_sqlite()
                if a.wp_sqlite is None:
                    raise BackupError("no local WordPress database found under ~/weam-tools")
            path = create_backup(a.dest, wp_sqlite=a.wp_sqlite, wp_mysql_env=dict(os.environ) if a.wp_mysql else None, lead_url=a.lead_db, uploads=a.uploads)
            report = verify(path)
            gone = prune(a.dest, a.keep_days)
            print(f"backup written: {path.name} ({path.stat().st_size} bytes), verified {len(report['parts'])} part(s); pruned {len(gone)} old archive(s)")
        elif a.cmd == "verify":
            print(json.dumps(verify(a.archive), indent=2))
        elif a.cmd == "drill":
            print("PASS restore drill:", json.dumps(drill(a.archive)))
        elif a.cmd == "restore":
            print(f"restored into {a.into}:", json.dumps(restore(a.archive, a.into)))
        elif a.cmd == "prune":
            print("removed:", prune(a.dest, a.keep_days) or "nothing")
    except BackupError as e:
        print(f"FAIL: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
