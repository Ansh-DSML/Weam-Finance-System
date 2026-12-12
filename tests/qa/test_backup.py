"""
FILE: tests/qa/test_backup.py
DOES: Tests the backup tool (Task 11.1): a backup must restore, damage must be noticed, old archives must go, and passwords must never appear on a command line.
HOLDS: A real round trip with two SQLite databases and an uploads folder (backup, verify, restore, drill), a database that is being written while it is copied, tampered and truncated
      archives, a hostile archive with ../ paths, restore refusing a non-empty folder, 30-day pruning that keeps the newest archive and ignores other files, the mysqldump and pg_dump
      command lines (password only in the environment), a missing client tool, and a drill on the real local WordPress database when the local stack exists.
"""
import io
import shutil
import sqlite3
import subprocess
import tarfile
import threading
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from qa_helpers import load_script

bk = load_script("backup")


def make_db(path: Path, rows: int, table: str = "wp_posts") -> None:
    con = sqlite3.connect(path)
    con.execute(f"create table {table} (id integer primary key, title text)")
    con.executemany(f"insert into {table} (title) values (?)", [(f"row {i}",) for i in range(rows)])
    con.execute("create table wp_options (k text, v text)")
    con.execute("insert into wp_options values ('siteurl', 'http://localhost')")
    con.commit()
    con.close()


@pytest.fixture()
def site(tmp_path):
    wp, lead, up = tmp_path / "wp.sqlite", tmp_path / "lead.db", tmp_path / "uploads"
    make_db(wp, 12)
    make_db(lead, 5, "leads")
    (up / "2026" / "12").mkdir(parents=True)
    (up / "2026" / "12" / "logo.png").write_bytes(b"\x89PNG" + b"x" * 500)
    (up / "readme.txt").write_text("hello", encoding="utf-8")
    return {"wp": wp, "lead": f"sqlite:///{lead.as_posix()}", "uploads": up, "dest": tmp_path / "backups"}


def backup(site, now=None):
    return bk.create_backup(site["dest"], wp_sqlite=site["wp"], lead_url=site["lead"], uploads=site["uploads"], now=now)


def test_a_backup_restores_to_what_was_backed_up(site, tmp_path):
    archive = backup(site)
    assert bk.NAME_RE.match(archive.name) and not list(site["dest"].glob("*.partial"))
    report = bk.verify(archive)
    assert {p["name"] for p in report["parts"]} == {"wordpress.sqlite", "lead.sqlite", "uploads"}
    out = tmp_path / "restored"
    bk.restore(archive, out)
    assert bk.sqlite_counts(out / "wordpress.sqlite") == bk.sqlite_counts(site["wp"]) == {"wp_options": 1, "wp_posts": 12}
    assert bk.sqlite_counts(out / "lead.sqlite")["leads"] == 5
    assert (out / "uploads/2026/12/logo.png").read_bytes() == (site["uploads"] / "2026/12/logo.png").read_bytes()
    assert (out / "uploads/readme.txt").read_text(encoding="utf-8") == "hello"


def test_the_drill_restores_into_a_temporary_folder_and_cleans_up(site):
    archive = backup(site)
    report = bk.drill(archive)
    assert report["restored_files"] == 5 and archive.exists()          # manifest + 2 databases + 2 uploads


def test_a_database_that_is_being_written_is_copied_consistently(site):
    stop = threading.Event()

    def writer():
        con = sqlite3.connect(site["wp"], timeout=30)
        while not stop.is_set():
            con.execute("insert into wp_posts (title) values ('busy')")
            con.commit()
        con.close()

    t = threading.Thread(target=writer)
    t.start()
    try:
        archive = backup(site)
    finally:
        stop.set()
        t.join()
    assert bk.verify(archive)["parts"], "integrity_check and row counts hold for a copy taken during writes"


def test_a_changed_file_is_noticed(site, tmp_path):
    archive = backup(site)
    bad = tmp_path / "bad.tar.gz"
    with tarfile.open(archive) as src, tarfile.open(bad, "w:gz") as dst:
        for m in src.getmembers():
            data = src.extractfile(m).read() if m.isfile() else None
            if m.name == "lead.sqlite":
                data = data[:-10] + b"\x00" * 10
            if data is None:
                dst.addfile(m)
            else:
                m.size = len(data)
                dst.addfile(m, io.BytesIO(data))
    with pytest.raises(bk.BackupError, match="checksum"):
        bk.verify(bad)


def test_a_truncated_archive_fails_cleanly(site, tmp_path):
    archive = backup(site)
    cut = tmp_path / "cut.tar.gz"
    cut.write_bytes(archive.read_bytes()[:200])
    with pytest.raises(bk.BackupError, match="cannot be read"):
        bk.verify(cut)


def test_an_archive_with_paths_outside_the_folder_is_refused(tmp_path):
    evil = tmp_path / "evil.tar.gz"
    with tarfile.open(evil, "w:gz") as tar:
        info = tarfile.TarInfo("../../escaped.txt")
        info.size = 3
        tar.addfile(info, io.BytesIO(b"bad"))
    with pytest.raises(bk.BackupError, match="unsafe"):
        bk.verify(evil)
    assert not (tmp_path.parent / "escaped.txt").exists()


def test_restore_never_writes_into_a_folder_that_has_files(site, tmp_path):
    archive = backup(site)
    target = tmp_path / "live"
    target.mkdir()
    (target / "keep.txt").write_text("live data", encoding="utf-8")
    with pytest.raises(bk.BackupError, match="not empty"):
        bk.restore(archive, target)
    assert (target / "keep.txt").read_text(encoding="utf-8") == "live data"


def test_nothing_to_back_up_is_an_error(tmp_path):
    with pytest.raises(bk.BackupError, match="nothing to back up"):
        bk.create_backup(tmp_path / "d")


def test_a_missing_database_is_an_error_and_leaves_no_archive(site):
    site["wp"].unlink()
    with pytest.raises(bk.BackupError, match="not found"):
        backup(site)
    assert not list(site["dest"].glob("*.tar.gz")) and not list(site["dest"].glob("*.partial"))


def test_prune_keeps_thirty_days_and_the_newest_and_ignores_other_files(tmp_path):
    now = datetime(2026, 12, 12, 3, 0, tzinfo=UTC)
    for days in (0, 1, 29, 31, 45, 90):
        (tmp_path / f"weam-backup-{(now - timedelta(days=days)).strftime('%Y%m%dT%H%M%SZ')}.tar.gz").write_bytes(b"x")
    (tmp_path / "notes.txt").write_text("keep me", encoding="utf-8")
    (tmp_path / "weam-backup-notadate.tar.gz").write_bytes(b"x")
    removed = bk.prune(tmp_path, 30, now)
    assert len(removed) == 3 and (tmp_path / "notes.txt").exists() and (tmp_path / "weam-backup-notadate.tar.gz").exists()
    assert len(list(tmp_path.glob("weam-backup-2026*.tar.gz"))) == 3


def test_prune_never_deletes_the_only_backup_even_when_the_schedule_has_stalled(tmp_path):
    now = datetime(2026, 12, 12, tzinfo=UTC)
    old = tmp_path / f"weam-backup-{(now - timedelta(days=200)).strftime('%Y%m%dT%H%M%SZ')}.tar.gz"
    old.write_bytes(b"x")
    assert bk.prune(tmp_path, 30, now) == [] and old.exists()
    with pytest.raises(bk.BackupError):
        bk.prune(tmp_path, 0, now)


def test_mysql_dump_command_keeps_the_password_out_of_the_command_line():
    argv, env = bk.mysql_command({"WP_DB_HOST": "db:3307", "WP_DB_NAME": "wp", "WP_DB_USER": "wpuser", "WP_DB_PASSWORD": "S3cr3t-pass-word"})
    assert argv[0] == "mysqldump" and "--single-transaction" in argv and argv[argv.index("-P") + 1] == "3307" and argv[argv.index("-h") + 1] == "db"
    assert "S3cr3t-pass-word" not in " ".join(argv) and env == {"MYSQL_PWD": "S3cr3t-pass-word"}
    with pytest.raises(bk.BackupError, match="WP_DB_PASSWORD"):
        bk.mysql_command({"WP_DB_NAME": "wp", "WP_DB_USER": "u"})


def test_pg_dump_command_keeps_the_password_out_of_the_command_line():
    argv, env = bk.postgres_command("postgresql+psycopg://lead:p%40ss%2Fword@10.0.0.5:6432/leads")
    assert argv[0] == "pg_dump" and argv[argv.index("-h") + 1] == "10.0.0.5" and argv[argv.index("-p") + 1] == "6432" and argv[-1] == "leads"
    assert env == {"PGPASSWORD": "p@ss/word"} and "p@ss" not in " ".join(argv) and "p%40ss" not in " ".join(argv)
    with pytest.raises(bk.BackupError):
        bk.postgres_command("mysql://x/y")


def test_a_missing_client_tool_says_what_to_install(monkeypatch, tmp_path):
    monkeypatch.setattr(bk.shutil, "which", lambda name: None)
    with pytest.raises(bk.BackupError, match="pg_dump is not installed"):
        bk.create_backup(tmp_path / "d", lead_url="postgresql://u:p@h/db")


def test_a_failing_dump_reports_the_tool_message_but_not_the_password(monkeypatch, tmp_path):
    monkeypatch.setattr(bk.shutil, "which", lambda name: "/usr/bin/" + name)
    monkeypatch.setattr(bk.subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(a[0], 1, b"", b"pg_dump: error: connection refused"))
    with pytest.raises(bk.BackupError) as e:
        bk.create_backup(tmp_path / "d", lead_url="postgresql://u:TopSecretPw1@h/db")
    assert "connection refused" in str(e.value) and "TopSecretPw1" not in str(e.value)
    assert not list((tmp_path / "d").glob("*.tar.gz"))


def test_the_command_line_round_trip(site, tmp_path, capsys):
    assert bk.main(["backup", "--dest", str(site["dest"]), "--wp-sqlite", str(site["wp"]), "--lead-db", site["lead"], "--uploads", str(site["uploads"])]) == 0
    assert "verified 3 part(s)" in capsys.readouterr().out
    archive = next(site["dest"].glob("*.tar.gz"))
    assert bk.main(["drill", str(archive)]) == 0 and "PASS restore drill" in capsys.readouterr().out
    assert bk.main(["verify", str(tmp_path / "missing.tar.gz")]) == 1 and "cannot be read" in capsys.readouterr().out


LOCAL_WP_DB = bk.local_wp_sqlite()


@pytest.mark.skipif(LOCAL_WP_DB is None, reason="the local WordPress stack is not set up")
def test_restore_drill_on_the_real_local_wordpress_database(tmp_path):
    archive = bk.create_backup(tmp_path, wp_sqlite=LOCAL_WP_DB)
    report = bk.drill(archive)
    assert report["parts"][0]["bytes"] > 100_000
    out = tmp_path / "r"
    bk.restore(archive, out)
    counts = bk.sqlite_counts(out / "wordpress.sqlite")
    assert counts.get("wp_posts", 0) > 10 and counts.get("wp_options", 0) > 10, "the pages, cards and settings came back"
    shutil.rmtree(out)
