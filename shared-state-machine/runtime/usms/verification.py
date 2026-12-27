"""Runtime-side verification of signed authorization attestations.

This is a pluggable HMAC reference verifier. Production deployments should
replace or wrap it with their approved key-management and asymmetric-signature
provider; keys must be provisioned outside machine definitions and source code.
"""
from __future__ import annotations

import hashlib
import hmac
import json
from datetime import datetime, timedelta, timezone
from typing import Any, Mapping


def _canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


class HmacAttestationVerifier:
    """Callable verifier suitable for MachineEngine's trusted verifier hook."""

    def __init__(self, trusted_keys: Mapping[str, bytes], *,
                 allowed_clock_skew: timedelta = timedelta(seconds=30)) -> None:
        if not trusted_keys or any(
            not isinstance(key, bytes) or len(key) < 32 for key in trusted_keys.values()
        ):
            raise ValueError("trusted HMAC keys must contain at least 32 bytes")
        if allowed_clock_skew < timedelta(0):
            raise ValueError("allowed_clock_skew cannot be negative")
        self._trusted_keys = dict(trusted_keys)
        self._allowed_clock_skew = allowed_clock_skew

    def __call__(self, attestation: Mapping[str, Any], expected_audience: str) -> bool:
        if not isinstance(attestation, Mapping) or not isinstance(expected_audience, str):
            return False
        key_id = attestation.get("attestation_key_id")
        signature = attestation.get("attestation_signature")
        key = self._trusted_keys.get(key_id) if isinstance(key_id, str) else None
        if not isinstance(key, bytes) or not isinstance(signature, str):
            return False
        payload = dict(attestation)
        payload.pop("attestation_signature", None)
        try:
            expected = hmac.new(key, _canonical_json(payload), hashlib.sha256).hexdigest()
        except (TypeError, ValueError):
            return False
        if not hmac.compare_digest(expected, signature):
            return False
        if attestation.get("decision") != "ALLOW" or attestation.get("audience") != expected_audience:
            return False
        try:
            issued = datetime.fromisoformat(attestation["issued_at"].replace("Z", "+00:00"))
            expires = datetime.fromisoformat(attestation["expires_at"].replace("Z", "+00:00"))
        except (KeyError, AttributeError, TypeError, ValueError):
            return False
        if issued.tzinfo is None or expires.tzinfo is None or expires <= issued:
            return False
        now = datetime.now(timezone.utc)
        issued, expires = issued.astimezone(timezone.utc), expires.astimezone(timezone.utc)
        if now < issued - self._allowed_clock_skew or now >= expires:
            return False
        return True
