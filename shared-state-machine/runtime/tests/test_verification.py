import hashlib
import hmac
from datetime import datetime, timedelta, timezone

from usms.verification import HmacAttestationVerifier, _canonical_json


KEY = b"runtime-verification-test-key-32-bytes!"


def signed_attestation(**overrides):
    now = datetime.now(timezone.utc)
    value = {
        "decision": "ALLOW",
        "audience": "usms-runtime:test",
        "attestation_key_id": "authority-key-1",
        "issued_at": now.isoformat(),
        "expires_at": (now + timedelta(minutes=2)).isoformat(),
        "machine_id": "test.machine",
    }
    value.update(overrides)
    value["attestation_signature"] = hmac.new(
        KEY, _canonical_json(value), hashlib.sha256
    ).hexdigest()
    return value


def test_verifier_accepts_valid_signed_attestation_for_expected_audience():
    verifier = HmacAttestationVerifier({"authority-key-1": KEY})
    assert verifier(signed_attestation(), "usms-runtime:test") is True


def test_verifier_rejects_wrong_audience_even_with_valid_signature():
    verifier = HmacAttestationVerifier({"authority-key-1": KEY})
    assert verifier(signed_attestation(), "usms-runtime:other") is False


def test_verifier_rejects_tampering_and_unknown_key():
    verifier = HmacAttestationVerifier({"authority-key-1": KEY})
    altered = signed_attestation()
    altered["machine_id"] = "attacker.machine"
    assert verifier(altered, "usms-runtime:test") is False
    unknown = signed_attestation(attestation_key_id="unknown")
    assert verifier(unknown, "usms-runtime:test") is False


def test_verifier_rejects_expired_and_timezone_naive_attestations():
    verifier = HmacAttestationVerifier({"authority-key-1": KEY})
    expired = signed_attestation(
        issued_at=(datetime.now(timezone.utc) - timedelta(minutes=3)).isoformat(),
        expires_at=(datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat(),
    )
    assert verifier(expired, "usms-runtime:test") is False
    naive = signed_attestation(
        issued_at=datetime.now().isoformat(),
        expires_at=(datetime.now() + timedelta(minutes=1)).isoformat(),
    )
    assert verifier(naive, "usms-runtime:test") is False
