"""
FILE: scripts/local_stack.py
DOES: Runs the whole Weam stack on Windows WITHOUT Docker: nginx gateway, PHP workers + WordPress on SQLite, the six Python services, a mail sink.
HOLDS: setup (one time), up (add --postgres for a real PostgreSQL 16 from the pixeltable-pgserver wheel instead of SQLite for the lead service), reload (after editing nginx snippets), down, status. Tools live OUTSIDE the repo in %USERPROFILE%\\weam-tools (override: WEAM_TOOLS): php, nginx, wp, wp-cli.phar.
      Pure helpers (render_nginx, service_env, wp_env, read_env) are unit-tested. Processes are detached; PID files live in <tools>\\run\\pids. `up` stops what an earlier run left under the same names and refuses to start while a port is held by something it does not know (a second copy would die quietly and the first would keep serving old code).
"""
import argparse
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = Path(os.environ.get("WEAM_TOOLS") or (Path.home() / "weam-tools"))
RUN = TOOLS / "run"
WP = TOOLS / "wp"
PORTS = {"gateway": 8080, "lead": 8001, "calculator": 8002, "integrations": 8003, "reconciliation": 8004,
         "assistant": 8005, "notify": 8006, "smtp": 1025, "mail_ui": 8025}
SERVICES = ["lead", "calculator", "integrations", "reconciliation", "assistant", "notify"]
PHP_BASE_PORT = 9101
SNIPPETS = ["weam-http.conf", "weam-server.conf", "weam-proxy.conf", "weam-headers.conf", "weam-php.conf"]
DETACHED = 0x00000008 | 0x00000200          # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
PG_DATA = TOOLS / "data" / "pg"             # the embedded PostgreSQL's data directory (outside the repo, outside OneDrive)
LEAD_DB_URL: str | None = None              # set by `up --postgres`; service_env uses it for the lead service instead of SQLite


def read_env(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^([A-Z][A-Z0-9_]*)=(.*)$", line)
            if m:
                out[m.group(1)] = m.group(2).strip()
    return out


def fwd(p: Path | str) -> str:
    return str(p).replace("\\", "/")


def render_nginx(template: str, run: Path, wp_root: Path, php_workers: int, ports: dict[str, int] | None = None) -> str:
    ports = ports or PORTS
    servers = " ".join(f"server 127.0.0.1:{PHP_BASE_PORT + i};" for i in range(php_workers))
    subs = {"RUN": fwd(run), "WP_ROOT": fwd(wp_root), "PHP_SERVERS": servers,
            "PORT_GATEWAY": str(ports["gateway"]), **{f"PORT_{s.upper()}": str(ports[s]) for s in SERVICES}}
    out = template
    for k, v in subs.items():
        out = out.replace("{{" + k + "}}", v)
    left = re.findall(r"\{\{[A-Z_]+\}\}", out)
    if left:
        raise ValueError(f"unresolved placeholders in nginx template: {left}")
    return out


def service_env(name: str, env: dict[str, str]) -> dict[str, str]:
    """Process environment for one Python service: repo .env values plus loopback overrides (no Docker host names)."""
    e = {**os.environ, **env}
    e["PYTHONPATH"] = os.pathsep.join([str(ROOT / "services" / "common"), str(ROOT / "services" / name)])
    e["PYTHONUNBUFFERED"] = "1"
    e["LEAD_DATABASE_URL"] = LEAD_DB_URL or f"sqlite:///{fwd(TOOLS / 'data' / 'lead.db')}"
    e["LEAD_NOTIFY_URL"] = f"http://127.0.0.1:{PORTS['notify']}"
    e["NOTIFY_SMTP_HOST"] = "127.0.0.1"
    e["NOTIFY_SMTP_PORT"] = str(PORTS["smtp"])
    e["NOTIFY_SMTP_USER"] = ""
    return e


def wp_env(env: dict[str, str]) -> dict[str, str]:
    e = {**os.environ}
    e["WEAM_GATEWAY_URL"] = f"http://127.0.0.1:{PORTS['gateway']}"
    if env.get("WEAM_HMAC_SECRET"):
        e["WEAM_HMAC_SECRET"] = env["WEAM_HMAC_SECRET"]
    return e


# ------------------------------------------------------------------------------------------------- processes
def pid_file(name: str) -> Path:
    return RUN / "pids" / f"{name}.pid"


def port_open(port: int, host: str = "127.0.0.1") -> bool:
    with socket.socket() as s:
        s.settimeout(0.4)
        return s.connect_ex((host, port)) == 0


def spawn(name: str, args: list[str], env: dict[str, str], cwd: Path) -> None:
    (RUN / "logs").mkdir(parents=True, exist_ok=True)
    (RUN / "pids").mkdir(parents=True, exist_ok=True)
    log = open(RUN / "logs" / f"{name}.log", "ab")  # noqa: SIM115 - handed to the child process
    p = subprocess.Popen(args, env=env, cwd=str(cwd), stdout=log, stderr=log, stdin=subprocess.DEVNULL, creationflags=DETACHED)
    pid_file(name).write_text(str(p.pid))


def kill(name: str) -> bool:
    f = pid_file(name)
    if not f.exists():
        return False
    pid = f.read_text().strip()
    subprocess.run(["taskkill", "/PID", pid, "/T", "/F"], capture_output=True)
    f.unlink(missing_ok=True)
    return True


def parse_listening(netstat_text: str, port: int) -> int | None:
    """The pid listening on `port` in `netstat -ano -p tcp` output, or None. (Pure, so it can be tested without a network.)"""
    for line in netstat_text.splitlines():
        parts = line.split()
        if len(parts) >= 5 and parts[3] == "LISTENING" and parts[1].rsplit(":", 1)[-1] == str(port):
            return int(parts[4])
    return None


def listening_pid(port: int) -> int | None:
    r = subprocess.run(["netstat", "-ano", "-p", "tcp"], capture_output=True, text=True)
    return parse_listening(r.stdout, port)


def free_ports_or_explain(wanted: dict[str, list[int]]) -> list[str]:
    """Stop what an earlier `up` left running under these names (by pid file), then report any port that is still held.
    Starting a second copy would fail to bind, die quietly and overwrite the pid file, so `down` could no longer find the first one: the old code would keep serving."""
    for name in wanted:
        kill(name)
    time.sleep(0.6)
    problems = []
    for name, ports in wanted.items():
        for port in ports:
            pid = listening_pid(port)
            if pid is not None:
                problems.append(f"{name}: port {port} is held by pid {pid}, which this tool does not know about. Stop it (taskkill /PID {pid} /T /F) or find out what it is, then run up again.")
    return problems


def wait_http(url: str, timeout: float = 40) -> bool:
    end = time.time() + timeout
    while time.time() < end:
        try:
            with urllib.request.urlopen(url, timeout=3) as r:
                if r.status < 500:
                    return True
        except urllib.error.HTTPError as e:
            if e.code < 500:
                return True
        except Exception:
            pass
        time.sleep(0.5)
    return False


# ------------------------------------------------------------------------------------------------- postgres (no Docker)
def pg_module():
    try:
        import pixeltable_pgserver
    except ImportError:
        raise SystemExit("--postgres needs the embedded server: pip install pixeltable-pgserver (a ~30 MB wheel; no Docker, no service)") from None
    return pixeltable_pgserver


def start_postgres() -> str:
    """Start (or re-attach to) the local PostgreSQL, make sure database `lead` exists, run Alembic, return the SQLAlchemy URL for the lead service."""
    pg = pg_module()
    PG_DATA.parent.mkdir(parents=True, exist_ok=True)
    srv = pg.get_server(PG_DATA, cleanup_mode=None)          # None = leave it running after this script exits; `down` stops it
    if "lead" not in srv.psql("SELECT datname FROM pg_database;"):
        srv.psql("CREATE DATABASE lead;")
    url = srv.get_uri().replace("postgresql://", "postgresql+psycopg://").rsplit("/", 1)[0] + "/lead"
    r = subprocess.run([str(ROOT / ".venv" / "Scripts" / "python.exe"), "-m", "alembic", "upgrade", "head"], cwd=ROOT / "services" / "lead",
                       env={**os.environ, "LEAD_DATABASE_URL": url, "WEAM_ENV_FILE": ""}, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"alembic upgrade head failed:\n{r.stderr[-800:]}")
    return url


def stop_postgres() -> bool:
    if not (PG_DATA / "postmaster.pid").exists():
        return False
    try:
        pg = pg_module()
        ctl = Path(pg.__file__).parent / "pginstall" / "bin" / "pg_ctl.exe"
        return subprocess.run([str(ctl), "stop", "-D", str(PG_DATA), "-m", "fast"], capture_output=True).returncode == 0
    except SystemExit:
        return False


# ------------------------------------------------------------------------------------------------- commands
def php() -> Path:
    return TOOLS / "php" / "php.exe"


def wpcli(*args: str, env: dict[str, str] | None = None, input_text: str | None = None) -> subprocess.CompletedProcess:
    cmd = [str(php()), "-d", "memory_limit=512M", str(TOOLS / "wp-cli.phar"), f"--path={WP}", *args]
    return subprocess.run(cmd, env=env, input=input_text, capture_output=True, text=True)


def link_repo_into_wordpress() -> None:
    src = ROOT / "wordpress" / "wp-content"
    for rel in ("themes/weam", "plugins/weam-core", "mu-plugins"):
        link, target = WP / "wp-content" / rel, src / rel
        if link.exists() or link.is_symlink():
            continue
        subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)], check=True, capture_output=True)


def git_bash() -> str | None:
    """Git for Windows' bash, never the WSL launcher. `bash` on PATH is often C:\\Windows\\System32\\bash.exe (or the WindowsApps stub), which only starts a
    Linux distribution: with none installed it dies with "execvpe(/bin/bash) failed". So look for Git's own copy first and refuse the launchers."""
    def is_launcher(path: str) -> bool:
        low = path.lower().replace("/", "\\")
        return "\\windows\\system32\\" in low or "\\windowsapps\\" in low

    roots = [Path(os.environ.get(v, "")) / "Git" for v in ("ProgramFiles", "ProgramW6432", "ProgramFiles(x86)", "LOCALAPPDATA") if os.environ.get(v)]
    git = shutil.which("git")
    if git:                                           # <root>\cmd\git.exe, <root>\bin\git.exe or <root>\mingw64\bin\git.exe
        roots.insert(0, Path(git).resolve().parent.parent)
        roots.insert(1, Path(git).resolve().parent.parent.parent)
    for root in roots:
        for rel in ("bin/bash.exe", "usr/bin/bash.exe"):
            if (root / rel).is_file():
                return str(root / rel)
    found = shutil.which("bash")
    return found if found and not is_launcher(found) else None


def cmd_setup(_: argparse.Namespace) -> int:
    for tool in (php(), TOOLS / "nginx" / "nginx.exe", TOOLS / "wp-cli.phar", WP / "wp-settings.php"):
        if not tool.exists():
            print(f"missing {tool}. See PROJECT_MEMORY.md section 'No-Docker toolchain' to download PHP, nginx, WordPress, wp-cli.")
            return 1
    env = read_env(ROOT / ".env")
    if not env:
        print("no .env: run  python scripts/gen_env.py  first")
        return 1
    (TOOLS / "data").mkdir(parents=True, exist_ok=True)
    link_repo_into_wordpress()
    if not (WP / "wp-config.php").exists():
        extra = ("define('WP_ENVIRONMENT_TYPE', 'local');\ndefine('WP_DEBUG', true);\ndefine('WP_DEBUG_LOG', true);\n"
                 "define('WP_DEBUG_DISPLAY', false);\ndefine('DISABLE_WP_CRON', true);\n")
        r = wpcli("config", "create", "--dbname=weam", "--dbuser=weam", "--dbpass=weam", "--dbhost=localhost", "--skip-check",
                  "--extra-php", env=wp_env(env), input_text=extra)
        if r.returncode:
            print(r.stderr)
            return 1
    site_url = env.get("WP_SITE_URL", "http://localhost:8080")
    for const in ("WP_HOME", "WP_SITEURL"):          # pin the URL: WordPress would otherwise guess ".../wp" from the tools folder name
        r = wpcli("config", "set", const, site_url, "--type=constant", env=wp_env(env))
        if r.returncode:
            print(r.stderr)
            return 1
    bash = git_bash()
    if not bash:
        print("Git for Windows is needed: setup runs infra/wordpress/bootstrap.sh with its bash. Install it from https://git-scm.com/download/win and run setup again.\n"
              "(Windows also ships a bash.exe that is only the WSL launcher; with no Linux installed it fails with 'execvpe(/bin/bash) failed', so it is never used.)")
        return 1
    bindir = TOOLS / "bin"
    bindir.mkdir(exist_ok=True)
    (bindir / "wp").write_text(f'#!/bin/sh\nexec "{fwd(php())}" -d memory_limit=512M "{fwd(TOOLS / "wp-cli.phar")}" "$@"\n', newline="\n")
    benv = wp_env(env)
    benv.update({"WP_PATH": fwd(WP), "WP_SITE_URL": env.get("WP_SITE_URL", "http://localhost:8080"),
                 "WP_ADMIN_USER": env.get("WP_ADMIN_USER", "admin"), "WP_ADMIN_PASSWORD": env["WP_ADMIN_PASSWORD"],
                 "WP_ADMIN_EMAIL": env.get("WP_ADMIN_EMAIL", "admin@weam.local"),
                 "PATH": fwd(bindir) + os.pathsep + os.environ["PATH"]})
    r = subprocess.run([bash, str(ROOT / "infra" / "wordpress" / "bootstrap.sh")], env=benv, capture_output=True, text=True)
    print(r.stdout[-1500:])
    if r.returncode:
        print(r.stderr[-2500:])
        return 1
    print("setup complete. Next: python scripts/local_stack.py up")
    return 0


def relax_snippets(snippet_dir: Path, limits: bool, cache: bool) -> None:
    """Load-test / development switches. Production keeps both ON; these only rewrite the local copies of the snippets."""
    if not limits:
        for name in ("weam-server.conf", "weam-php.conf"):
            s = snippet_dir / name
            text = re.sub(r"^\s*limit_req zone=\w+ burst=\d+ nodelay;.*$", "", s.read_text(encoding="utf-8"), flags=re.M)
            s.write_text(re.sub(r"^limit_conn perip \d+;\s*$", "", text, flags=re.M), encoding="utf-8")
    if not cache:
        php = snippet_dir / "weam-php.conf"
        php.write_text(php.read_text(encoding="utf-8").replace("fastcgi_cache weam_pages;", "fastcgi_cache off;"), encoding="utf-8")
        srv = snippet_dir / "weam-server.conf"
        srv.write_text(srv.read_text(encoding="utf-8").replace("proxy_cache weam_api;", "proxy_cache off;"), encoding="utf-8")


def prepare_nginx(php_workers: int, limits: bool = True, cache: bool = True) -> Path:
    prefix = RUN / "nginx"
    conf = prefix / "conf"
    (conf / "snippets").mkdir(parents=True, exist_ok=True)
    for sub in ("logs", "tmp"):
        (prefix / sub).mkdir(exist_ok=True)
    for f in ("mime.types", "fastcgi.conf", "fastcgi_params"):
        shutil.copy(TOOLS / "nginx" / "conf" / f, conf / f)
    for s in SNIPPETS:
        shutil.copy(ROOT / "infra" / "nginx" / s, conf / "snippets" / s)
    relax_snippets(conf / "snippets", limits, cache)
    tpl = (ROOT / "infra" / "nginx" / "local.conf").read_text(encoding="utf-8")
    (conf / "nginx.conf").write_text(render_nginx(tpl, RUN, WP, php_workers), encoding="utf-8")
    for d in ("client_body", "proxy", "fastcgi", "uwsgi", "scgi"):
        (RUN / "tmp" / d).mkdir(parents=True, exist_ok=True)
    return prefix


def cmd_up(a: argparse.Namespace) -> int:
    env = read_env(ROOT / ".env")
    if not env:
        print("no .env: run  python scripts/gen_env.py  first")
        return 1
    only = set(a.only.split(",")) if a.only else None
    want = lambda n: only is None or n in only  # noqa: E731
    py = ROOT / ".venv" / "Scripts" / "python.exe"
    (TOOLS / "data").mkdir(parents=True, exist_ok=True)
    wanted: dict[str, list[int]] = {}
    if want("smtp"):
        wanted["smtp"] = [PORTS["smtp"], PORTS["mail_ui"]]
    wanted.update({s: [PORTS[s]] for s in SERVICES if want(s)})
    if want("wordpress"):
        wanted.update({f"php{i}": [PHP_BASE_PORT + i] for i in range(a.php_workers)})
    if want("gateway"):
        wanted["nginx"] = [PORTS["gateway"]]
    problems = free_ports_or_explain(wanted)       # `up` is also a restart: whatever an earlier run left under these names is stopped first
    if problems:
        print("not starting:\n  " + "\n  ".join(problems))
        return 1
    started: list[tuple[str, str]] = []
    global LEAD_DB_URL
    if a.postgres and want("lead"):
        LEAD_DB_URL = start_postgres()
        print("postgres: up (database lead, migrations applied)")
    if want("smtp"):
        spawn("smtp", [str(py), str(ROOT / "scripts" / "smtp_sink.py")], dict(os.environ), ROOT)
        started.append(("smtp", f"http://127.0.0.1:{PORTS['mail_ui']}/health"))
    for s in SERVICES:
        if want(s):
            spawn(s, [str(py), "-m", "uvicorn", f"{s}_service.main:app", "--host", "127.0.0.1", "--port", str(PORTS[s]),
                      "--log-level", "warning"], service_env(s, env), ROOT / "services" / s)
            started.append((s, f"http://127.0.0.1:{PORTS[s]}/health"))
    if want("wordpress"):
        if not (WP / "wp-config.php").exists():
            print("WordPress not set up yet: run  python scripts/local_stack.py setup")
            return 1
        for i in range(a.php_workers):
            spawn(f"php{i}", [str(TOOLS / "php" / "php-cgi.exe"), "-b", f"127.0.0.1:{PHP_BASE_PORT + i}", "-c", str(TOOLS / "php" / "php.ini")],
                  {**wp_env(env), "PHP_FCGI_MAX_REQUESTS": "0"}, WP)
    if want("gateway"):
        prefix = prepare_nginx(a.php_workers, not a.no_limits, not a.no_cache)
        r = subprocess.run([str(TOOLS / "nginx" / "nginx.exe"), "-p", str(prefix), "-c", "conf/nginx.conf", "-t"], capture_output=True, text=True)
        if r.returncode:
            print("nginx config test failed:\n", r.stderr)
            return 1
        spawn("nginx", [str(TOOLS / "nginx" / "nginx.exe"), "-p", str(prefix), "-c", "conf/nginx.conf"], dict(os.environ), prefix)
        started.append(("gateway", f"http://127.0.0.1:{PORTS['gateway']}/"))
    bad = [n for n, url in started if not wait_http(url, 45)]
    print("up:", ", ".join(n for n, _ in started if n not in bad) or "-")
    if bad:
        print("NOT healthy:", ", ".join(bad), f"(see {RUN / 'logs'})")
        return 1
    print(f"site: http://localhost:{PORTS['gateway']}   mail: http://127.0.0.1:{PORTS['mail_ui']}/messages")
    return 0


def cmd_down(_: argparse.Namespace) -> int:
    names = ["nginx"] + [f"php{i}" for i in range(8)] + SERVICES + ["smtp"]
    stopped = [n for n in names if kill(n)]
    if stop_postgres():
        stopped.append("postgres")
    nginx_pid = RUN / "nginx" / "nginx.pid"
    nginx_pid.unlink(missing_ok=True)
    print("stopped:", ", ".join(stopped) or "nothing was running")
    return 0


def cmd_reload(a: argparse.Namespace) -> int:
    """Re-render the nginx config from infra/nginx and reload it without dropping connections (use after editing the snippets)."""
    prefix = prepare_nginx(a.php_workers, not a.no_limits, not a.no_cache)
    nginx = [str(TOOLS / "nginx" / "nginx.exe"), "-p", str(prefix), "-c", "conf/nginx.conf"]
    t = subprocess.run([*nginx, "-t"], capture_output=True, text=True)
    if t.returncode:
        print(t.stderr)
        return 1
    r = subprocess.run([*nginx, "-s", "reload"], capture_output=True, text=True)
    print("nginx reloaded" if r.returncode == 0 else r.stderr)
    return r.returncode


def cmd_status(_: argparse.Namespace) -> int:
    print(f"postgres        {'UP' if (PG_DATA / 'postmaster.pid').exists() else 'not used'}")
    rows = [("gateway", PORTS["gateway"]), *[(s, PORTS[s]) for s in SERVICES], ("smtp", PORTS["smtp"]), ("php0", PHP_BASE_PORT)]
    for n, p in rows:
        print(f"{n:15s} :{p:<5d} {'UP' if port_open(p) else 'down'}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("setup").set_defaults(fn=cmd_setup)
    up = sub.add_parser("up")
    up.add_argument("--only", help="comma list: gateway,wordpress,smtp,lead,calculator,... (default all)")
    up.add_argument("--php-workers", type=int, default=3)
    up.add_argument("--no-limits", action="store_true", help="switch rate limits off (load tests from one IP only)")
    up.add_argument("--no-cache", action="store_true", help="switch page and API caches off (template development)")
    up.add_argument("--postgres", action="store_true", help="use a real local PostgreSQL (embedded wheel, no Docker) for the lead service; Alembic runs first")
    up.set_defaults(fn=cmd_up)
    rl = sub.add_parser("reload")
    rl.add_argument("--php-workers", type=int, default=3)
    rl.add_argument("--no-limits", action="store_true")
    rl.add_argument("--no-cache", action="store_true")
    rl.set_defaults(fn=cmd_reload)
    sub.add_parser("down").set_defaults(fn=cmd_down)
    sub.add_parser("status").set_defaults(fn=cmd_status)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
