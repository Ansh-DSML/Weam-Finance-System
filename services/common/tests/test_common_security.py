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
