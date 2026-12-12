"""
FILE: services/common/weam_common/security.py
DOES: Authentication helpers for service-to-service calls and signed WordPress requests.
HOLDS: require_internal_key(settings) dependency factory, sign()/verify_signature() HMAC-SHA256
      helpers with a replay window.
"""
import hashlib
import hmac
import time

from fastapi import Header, HTTPException


def require_internal_key(expected: str):
    """Dependency factory: `Depends(require_internal_key(settings.internal_api_key))`."""
    def dep(x_internal_key: str = Header(default="")):
        # compare bytes: compare_digest raises TypeError (a 500) on non-ASCII str, which an attacker can send
        if not hmac.compare_digest(x_internal_key.encode("utf-8"), expected.encode("utf-8")):
            raise HTTPException(status_code=401, detail="invalid internal key")
    return dep


def sign(secret: str, body: bytes, ts: int | None = None) -> tuple[str, str]:
    ts_s = str(ts if ts is not None else int(time.time()))
    sig = hmac.new(secret.encode(), ts_s.encode() + b"." + body, hashlib.sha256).hexdigest()
    return ts_s, sig


def verify_signature(secret: str, body: bytes, ts: str, sig: str, tolerance: int = 300) -> bool:
    try:
        if abs(time.time() - int(ts)) > tolerance:
            return False
    except ValueError:
        return False
    expected = hmac.new(secret.encode(), ts.encode() + b"." + body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected.encode("utf-8"), sig.encode("utf-8"))
