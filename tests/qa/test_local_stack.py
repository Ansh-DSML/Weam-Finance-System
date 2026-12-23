"""
FILE: tests/qa/test_local_stack.py
DOES: Tests the no-Docker stack tooling and proves the two gateways (Docker and local) share the same behaviour (Task 0.4).
HOLDS: nginx template rendering, per-service environment, shared-snippet consistency, rate-limit zone rules, SMTP sink round trip,
      and `nginx -t` on both rendered configs when nginx.exe is available.
"""
import re
import shutil
import smtplib
import subprocess
import urllib.request
from email.message import EmailMessage
from pathlib import Path

import pytest
from qa_helpers import ROOT, load_script, read

ls = load_script("local_stack")
NGINX = ls.TOOLS / "nginx" / "nginx.exe"
UPSTREAMS = ["lead", "calculator", "integrations", "reconciliation", "assistant"]


def test_ports_are_unique_and_services_covered():
    assert len(set(ls.PORTS.values())) == len(ls.PORTS)
    assert set(ls.SERVICES) <= set(ls.PORTS)


def test_render_nginx_fills_every_placeholder():
    out = ls.render_nginx(read("infra/nginx/local.conf"), Path("C:/t/run"), Path("C:/t/wp"), php_workers=3)
    assert "{{" not in out
    assert "listen 8080;" in out and "root C:/t/wp;" in out
    assert out.count("server 127.0.0.1:91") == 3
    for name in ls.SERVICES[:5]:
        assert f"server 127.0.0.1:{ls.PORTS[name]};" in out


def test_render_nginx_refuses_unknown_placeholder():
    with pytest.raises(ValueError, match="unresolved"):
        ls.render_nginx("x {{NOPE}}", Path("."), Path("."), 1)


def test_service_env_uses_loopback_not_docker_hostnames():
    env = ls.service_env("lead", {"HMAC_SECRET": "s" * 40})
    assert env["LEAD_DATABASE_URL"].startswith("sqlite:///") and "postgres" not in env["LEAD_DATABASE_URL"]
    assert env["LEAD_NOTIFY_URL"] == "http://127.0.0.1:8006"
    assert env["NOTIFY_SMTP_HOST"] == "127.0.0.1" and env["NOTIFY_SMTP_USER"] == ""
    assert env["HMAC_SECRET"] == "s" * 40
    assert str(ROOT / "services" / "common") in env["PYTHONPATH"] and str(ROOT / "services" / "lead") in env["PYTHONPATH"]


def test_both_gateways_share_the_same_snippets_and_upstreams():
    docker, local = read("infra/nginx/default.conf"), read("infra/nginx/local.conf")
    for conf in (docker, local):
        assert "include snippets/weam-http.conf;" in conf and "include snippets/weam-server.conf;" in conf
        for u in [*UPSTREAMS, "wp_php"]:
            assert re.search(rf"upstream {u}\s", conf), f"upstream {u} missing"
        assert "upstream notify" not in conf
    for s in ls.SNIPPETS:
        assert (ROOT / "infra" / "nginx" / s).exists()
    compose = read("docker-compose.yml")
    for s in ls.SNIPPETS:
        assert f"/etc/nginx/snippets/{s}" in compose, f"docker-compose does not mount {s}"


def test_notify_service_is_never_routed_publicly():
    server = "\n".join(line.split("#", 1)[0] for line in read("infra/nginx/weam-server.conf").splitlines())   # ignore comments
    assert "notify" not in server and "/internal" not in server


def test_every_public_api_route_has_a_rate_limit_zone():
    server = read("infra/nginx/weam-server.conf")
    blocks = re.findall(r"location (?:= )?(/api/v1/\S+) \{(.*?)\n\}", server, re.S)
    assert len(blocks) >= 6
    for path, body in blocks:
        assert "limit_req zone=" in body, f"{path} has no rate limit"


def test_event_beacons_do_not_share_the_form_rate_limit():
    """Regression: the original gateway throttled tracking beacons with the 10/min form zone, so normal browsing returned 503s."""
    server, http = read("infra/nginx/weam-server.conf"), read("infra/nginx/weam-http.conf")
    ev = re.search(r"location = /api/v1/leads/events \{(.*?)\n\}", server, re.S)
    assert ev and "zone=events" in ev.group(1) and "zone=forms" not in ev.group(1)
    rate = lambda z: int(re.search(rf"zone={z}:\d+m\s+rate=(\d+)r/m", http).group(1))  # noqa: E731
    assert rate("events") >= 60 > rate("forms") - 1
    assert "limit_req_status 429" in http


def test_cache_zone_declared_by_each_environment():
    for conf in ("infra/nginx/default.conf", "infra/nginx/local.conf"):
        assert "proxy_cache_path" in read(conf) and "keys_zone=weam_pages" in read(conf)
    assert "keys_zone=weam_api" in read("infra/nginx/local.conf")
    assert "proxy_cache weam_api" in read("infra/nginx/weam-server.conf")


@pytest.mark.skipif(not NGINX.exists(), reason="portable nginx not installed (see PROJECT_MEMORY.md)")
def test_rendered_local_config_passes_nginx_t(tmp_path):
    run = tmp_path / "run"
    (run / "tmp").mkdir(parents=True)
    conf = tmp_path / "nginx" / "conf"
    (conf / "snippets").mkdir(parents=True)
    (tmp_path / "nginx" / "logs").mkdir()
    for f in ("mime.types", "fastcgi.conf", "fastcgi_params"):
        shutil.copy(ls.TOOLS / "nginx" / "conf" / f, conf / f)
    for s in ls.SNIPPETS:
        shutil.copy(ROOT / "infra" / "nginx" / s, conf / "snippets" / s)
    (conf / "nginx.conf").write_text(ls.render_nginx(read("infra/nginx/local.conf"), run, tmp_path, 2), encoding="utf-8")
    r = subprocess.run([str(NGINX), "-p", str(tmp_path / "nginx"), "-c", "conf/nginx.conf", "-t"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


@pytest.mark.skipif(not NGINX.exists(), reason="portable nginx not installed")
def test_docker_config_is_valid_nginx_once_container_names_resolve(tmp_path):
    """The Docker gateway cannot run here, but its syntax can be checked by mapping container host names to loopback."""
    conf_dir = tmp_path / "conf"
    (conf_dir / "snippets").mkdir(parents=True)
    (tmp_path / "logs").mkdir()
    (tmp_path / "cache").mkdir()
    (tmp_path / "temp").mkdir()
    for f in ("mime.types", "fastcgi_params", "fastcgi.conf"):
        shutil.copy(ls.TOOLS / "nginx" / "conf" / f, conf_dir / f)
    for s in ls.SNIPPETS:
        shutil.copy(ROOT / "infra" / "nginx" / s, conf_dir / "snippets" / s)
    site = re.sub(r"server (\w+):8000;", "server 127.0.0.1:8000;", read("infra/nginx/default.conf"))
    site = site.replace("server wordpress:9000;", "server 127.0.0.1:9000;").replace("/var/cache/nginx/weam_pages", (tmp_path / "cache2").as_posix()).replace("/var/cache/nginx/weam", (tmp_path / "cache").as_posix())
    site = site.replace("root /var/www/html;", f"root {tmp_path.as_posix()};")
    (conf_dir / "nginx.conf").write_text(
        f"error_log {tmp_path.as_posix()}/e.log;\npid {tmp_path.as_posix()}/n.pid;\nevents {{}}\nhttp {{\n include mime.types;\n{site}\n}}\n", encoding="utf-8")
    r = subprocess.run([str(NGINX), "-p", str(tmp_path), "-c", "conf/nginx.conf", "-t"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_smtp_sink_round_trip():
    smtp_sink = load_script("smtp_sink")
    sink = smtp_sink.SmtpSink(smtp_port=0, http_port=0).start()
    try:
        msg = EmailMessage()
        msg["From"], msg["To"], msg["Subject"] = "hello@weam.local", "dana@brand.com", "Thanks from Weam"
        msg.set_content("Hi Dana,\n\n.leading dot line survives\n")
        with smtplib.SMTP("127.0.0.1", sink.smtp_port, timeout=5) as s:
            s.send_message(msg)
        raw = urllib.request.urlopen(f"http://127.0.0.1:{sink.http_port}/messages", timeout=5).read().decode()
        import json
        got = json.loads(raw)
        assert len(got) == 1 and got[0]["subject"] == "Thanks from Weam" and got[0]["envelope_to"] == ["dana@brand.com"]
        assert ".leading dot line survives" in got[0]["body"]
        req = urllib.request.Request(f"http://127.0.0.1:{sink.http_port}/messages", method="DELETE")
        urllib.request.urlopen(req, timeout=5)
        assert json.loads(urllib.request.urlopen(f"http://127.0.0.1:{sink.http_port}/messages", timeout=5).read()) == []
    finally:
        sink.stop()


def test_gateway_blocks_wordpress_attack_surface_it_does_not_use():
    server = read("infra/nginx/weam-server.conf")
    assert "location = /xmlrpc.php { return 404; }" in server
    assert "wp-config" in server and "debug" in server
    assert re.search(r"uploads\|upgrade\|cache\)/\.\*\\\.php\$ \{ return 403;", server)


def test_php_gateway_rules_cache_errors_safely_and_cap_one_address():
    php = (ROOT / "infra/nginx/weam-php.conf").read_text(encoding="utf-8")
    http = (ROOT / "infra/nginx/weam-http.conf").read_text(encoding="utf-8")
    assert "limit_req zone=pages" in php and re.search(r"limit_req_zone \$binary_remote_addr zone=pages:", http)
    ignored = re.search(r"fastcgi_ignore_headers ([^;#]+);", php).group(1).split()
    assert set(ignored) == {"Cache-Control", "Expires"}, "never ignore Set-Cookie: that would cache one visitor's session for everyone"
    assert re.search(r"fastcgi_cache_valid 404 10s;", php)
    assert re.search(r'"0:404" "public, max-age=0, s-maxage=10"', http) and 'default "no-store, private"' in http, "errors must default to no-store"


def test_a_missing_static_file_is_never_cached_as_immutable():
    """A 404 for a logo or font must not carry the 30-day "immutable" policy: a browser that stored it (Edge did) keeps showing the file broken after it exists."""
    http = read("infra/nginx/weam-http.conf")
    server = read("infra/nginx/weam-server.conf")
    block = re.search(r"map \$status \$weam_static_cache_control \{(.*?)\n\}", http, re.S).group(1)
    assert re.search(r'default\s+"no-store";', block), "every status that is not a success must default to no-store"
    ok = dict(re.findall(r'^\s*(\d{3})\s+"([^"]+)";', block, re.M))
    assert set(ok) == {"200", "206", "304"}, "only a served file (or a 304 confirming it) may be long-cached"
    assert all("immutable" in v and "max-age=2592000" in v for v in ok.values())
    assert "immutable" not in server, "weam-server.conf must take the policy from the status map, never hard-code it"
    assert server.count("add_header Cache-Control $weam_static_cache_control always;") == 2, "the svg block and the general static block both use the map, with always so a 404 is covered"


def test_the_page_cache_key_never_uses_the_rewritten_uri():
    """Inside the PHP location $uri is always /index.php, so a key built from it makes every page share one cache entry (the whole site then shows one page)."""
    php = (ROOT / "infra/nginx/weam-php.conf").read_text(encoding="utf-8")
    key = re.search(r"fastcgi_cache_key\s+\"([^\"]+)\"", php).group(1)
    assert "$uri" not in key and "$document_uri" not in key, key
    assert "$weam_cache_path" in key or "$request_uri" in key
    http = (ROOT / "infra/nginx/weam-http.conf").read_text(encoding="utf-8")
    assert re.search(r"map \$request_uri \$weam_cache_path", http) and "[^?]*" in http, "the key's path must have the query string removed"


# ---- a second `up` must never leave an old copy of a service running (found in Phase 8: stale services served old code for an hour) ------------------------------------------------
NETSTAT = """
  Proto  Local Address          Foreign Address        State           PID
  TCP    0.0.0.0:135            0.0.0.0:0              LISTENING       1008
  TCP    127.0.0.1:8005         0.0.0.0:0              LISTENING       7152
  TCP    127.0.0.1:80051        0.0.0.0:0              LISTENING       999
  TCP    127.0.0.1:8005         127.0.0.1:55012        ESTABLISHED     7152
  TCP    [::1]:8080             [::]:0                 LISTENING       3068
"""


def test_parse_listening_finds_the_listener_not_a_neighbour_or_a_connection():
    assert ls.parse_listening(NETSTAT, 8005) == 7152
    assert ls.parse_listening(NETSTAT, 8080) == 3068
    assert ls.parse_listening(NETSTAT, 80) is None, "80 must not match 8005 or 80051"
    assert ls.parse_listening(NETSTAT, 55012) is None, "an established connection is not a listener"
    assert ls.parse_listening("", 8005) is None


def test_up_stops_old_copies_and_refuses_to_start_next_to_an_unknown_one(monkeypatch):
    killed = []
    monkeypatch.setattr(ls, "kill", lambda name: killed.append(name) or True)
    monkeypatch.setattr(ls.time, "sleep", lambda s: None)
    monkeypatch.setattr(ls, "listening_pid", lambda port: 4242 if port == 8005 else None)
    problems = ls.free_ports_or_explain({"lead": [8001], "assistant": [8005]})
    assert killed == ["lead", "assistant"], "whatever the previous run left under these names is stopped first"
    assert len(problems) == 1 and "port 8005 is held by pid 4242" in problems[0] and "taskkill" in problems[0]
    monkeypatch.setattr(ls, "listening_pid", lambda port: None)
    assert ls.free_ports_or_explain({"lead": [8001]}) == []


def test_cmd_up_checks_ports_before_it_spawns_anything():
    src = (ROOT / "scripts/local_stack.py").read_text(encoding="utf-8")
    up = src[src.index("def cmd_up"):src.index("def cmd_down")]
    assert up.index("free_ports_or_explain(wanted)") < up.index("spawn("), "ports are checked before the first process is started"


def test_setup_never_uses_the_wsl_bash_launcher(monkeypatch, tmp_path):
    """`bash` on a normal Windows PATH is System32\\bash.exe, the WSL launcher: with no Linux installed it fails with execvpe(/bin/bash). setup must use Git's own bash."""
    git_root = tmp_path / "Git"
    (git_root / "bin").mkdir(parents=True)
    (git_root / "cmd").mkdir()
    (git_root / "bin" / "bash.exe").write_text("")
    (git_root / "cmd" / "git.exe").write_text("")
    launcher = r"C:\Windows\System32\bash.exe"
    monkeypatch.setattr(ls.shutil, "which", lambda name: {"bash": launcher, "git": str(git_root / "cmd" / "git.exe")}.get(name))
    assert ls.git_bash() == str(git_root / "bin" / "bash.exe"), "Git's bash wins over the launcher that is first on PATH"
    monkeypatch.setattr(ls.shutil, "which", lambda name: {"bash": launcher}.get(name))      # no Git found by PATH
    for var in ("ProgramFiles", "ProgramW6432", "ProgramFiles(x86)", "LOCALAPPDATA"):
        monkeypatch.setenv(var, str(tmp_path / "nowhere"))
    assert ls.git_bash() is None, "the launcher is refused, not used as a fallback"
    monkeypatch.setattr(ls.shutil, "which", lambda name: {"bash": r"C:\Users\x\AppData\Local\Microsoft\WindowsApps\bash.exe"}.get(name))
    assert ls.git_bash() is None
    src = (ROOT / "scripts/local_stack.py").read_text(encoding="utf-8")
    assert 'shutil.which("bash")' not in src[src.index("def cmd_setup"):src.index("def relax_snippets")], "setup asks git_bash(), never PATH"


def test_bootstrap_finds_existing_draft_pages_so_setup_can_run_twice():
    """WordPress's post_status=any leaves drafts out, so the draft style guide was created again on every run. The lookups must name every status."""
    sh = read("infra/wordpress/bootstrap.sh")
    assert "--post_status=any" not in sh
    assert sh.count("--post_status=publish,draft,pending,private,future --name=") == 2, "both lookups (a page by slug, and an old slug to rename) name the statuses"
