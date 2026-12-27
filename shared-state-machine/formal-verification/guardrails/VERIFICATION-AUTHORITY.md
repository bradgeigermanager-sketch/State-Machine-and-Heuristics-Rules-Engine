# Verification Authority

The authority converts an authenticated verification report into a short-lived, machine-specific runtime attestation.

## Trust model

- The verification issuer signs canonical JSON using HMAC-SHA256.
- Issuer and attestation keys are supplied out-of-band through environment variables or a secret manager. No secrets belong in this repository.
- The authority checks issuer identity, signature, report freshness, exact profile, machine ID/version, and canonical machine-definition SHA-256.
- Evidence references must be relative paths beneath a configured trusted evidence root. The fail-closed gate rechecks file size and SHA-256.
- Replay protection consumes the issuer/run pair through an atomic ReplayStore interface.
- The returned attestation is independently HMAC-signed and expires with the source report.
- The verify_attestation helper independently checks the attestation signature, key ID, issue/expiry window, and optional audience.

## Production requirements

InMemoryReplayStore is test-only. Production must implement ReplayStore.consume using a durable shared store with an atomic unique constraint or compare-and-set, including expiry cleanup. Process-local memory is not adequate across workers or restarts.

HMAC requires issuer and verifier to share protected secrets. For independently operated CI and runtime services, prefer asymmetric signatures such as Ed25519: CI holds the private signing key and the authority holds public verification keys. Key rotation needs key IDs, overlap windows, revocation, and audit.

A signature authenticates which trusted key signed a report; it does not prove the runner was uncompromised or the tests exhaustive. Protect the signing job, pin CI dependencies/actions, isolate credentials, and retain immutable build provenance.

The current engine callback is trusted host code. A host adapter should call verify_attestation (or an equivalent asymmetric verifier) before returning the attestation mapping to the engine. A future engine-native verifier should enforce those checks directly.

## Integration

Load catalogue, policy, and bindings from the same versioned application release. Configure a durable replay store, trusted evidence root, issuer key ring, and independent attestation signing key. Add verification_report_envelope to the protected machine definition and pass the authority as verification_authorizer.

The report must identify the exact deployed machine ID, version, and canonical definition digest. CI fixture reports are not production authorization tokens.
