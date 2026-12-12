"""
FILE: services/common/tests/test_common_security.py
DOES: Unit tests for the shared HMAC and internal-key helpers.
HOLDS: Valid signature, tampered body, expired timestamp.
"""
import time

from weam_common.security import sign, verify_signature


def test_signature_roundtrip():
    ts, sig = sign("s3cret", b'{"a":1}')
    assert verify_signature("s3cret", b'{"a":1}', ts, sig)


def test_signature_rejects_tamper_and_expiry():
    ts, sig = sign("s3cret", b'{"a":1}')
    assert not verify_signature("s3cret", b'{"a":2}', ts, sig)
    old_ts, old_sig = sign("s3cret", b"x", ts=int(time.time()) - 4000)
    assert not verify_signature("s3cret", b"x", old_ts, old_sig)


def test_non_ascii_internal_key_is_401_not_500():
    from fastapi import Depends, FastAPI
    from fastapi.testclient import TestClient
    from weam_common.security import require_internal_key

    app = FastAPI()

    @app.get("/x", dependencies=[Depends(require_internal_key("secret-key"))])
    def x():
        return {"ok": True}

    c = TestClient(app)
    assert c.get("/x", headers={"X-Internal-Key": "secret-key"}).status_code == 200
    assert c.get("/x", headers={"X-Internal-Key": "wrong"}).status_code == 401
    assert c.get("/x", headers={b"X-Internal-Key": "sécret-kéy".encode("latin-1")}).status_code == 401


def test_verify_signature_rejects_non_ascii_signature_without_raising():
    import time

    from weam_common.security import verify_signature

    assert verify_signature("s", b"{}", str(int(time.time())), "sïg") is False
