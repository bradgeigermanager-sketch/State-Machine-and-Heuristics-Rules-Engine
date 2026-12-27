-- Additive migration: durable, auditable authorization decisions and replay protection.
-- Apply after 001_core.sql. One issuer/report-run pair can authorize at most once.
CREATE TABLE IF NOT EXISTS usms.verification_authorizations (
    authorization_id UUID PRIMARY KEY,
    issuer_key_id TEXT NOT NULL CHECK (length(btrim(issuer_key_id)) > 0),
    report_run_id TEXT NOT NULL CHECK (length(btrim(report_run_id)) > 0),
    profile_id TEXT NOT NULL CHECK (length(btrim(profile_id)) > 0),
    machine_id TEXT NOT NULL CHECK (length(btrim(machine_id)) > 0),
    machine_version TEXT NOT NULL CHECK (length(btrim(machine_version)) > 0),
    machine_definition_sha256 CHAR(64) NOT NULL
        CHECK (machine_definition_sha256 ~ '^[0-9a-f]{64}$'),
    audience TEXT NOT NULL CHECK (length(btrim(audience)) > 0),
    report_generated_at TIMESTAMPTZ NOT NULL,
    issued_at TIMESTAMPTZ NOT NULL,
    expires_at TIMESTAMPTZ NOT NULL,
    decision TEXT NOT NULL CHECK (decision = 'ALLOW'),
    attestation_sha256 CHAR(64) NOT NULL
        CHECK (attestation_sha256 ~ '^[0-9a-f]{64}$'),
    consumed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (issuer_key_id, report_run_id),
    CHECK (issued_at >= report_generated_at - INTERVAL '30 seconds'),
    CHECK (expires_at > issued_at)
);

CREATE INDEX IF NOT EXISTS verification_authorizations_expiry_idx
    ON usms.verification_authorizations(expires_at);
CREATE INDEX IF NOT EXISTS verification_authorizations_machine_idx
    ON usms.verification_authorizations(machine_id, machine_version, consumed_at DESC);

-- Append-only: retention/archival is a separate governed operation.
CREATE OR REPLACE FUNCTION usms.reject_verification_authorization_mutation()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'USMS verification authorization ledger is append-only';
END;
$$;

DROP TRIGGER IF EXISTS verification_authorizations_immutable ON usms.verification_authorizations;
CREATE TRIGGER verification_authorizations_immutable
BEFORE UPDATE OR DELETE ON usms.verification_authorizations
FOR EACH ROW EXECUTE FUNCTION usms.reject_verification_authorization_mutation();

COMMENT ON TABLE usms.verification_authorizations IS
    'Append-only audit ledger of signed, machine-bound verification authorizations and replay consumption.';


-- Every authorization attempt, including denials, is retained independently of
-- the one-time ALLOW/replay ledger above.
CREATE TABLE IF NOT EXISTS usms.verification_authorization_attempts (
    attempt_id UUID PRIMARY KEY,
    attempted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    decision TEXT NOT NULL CHECK (decision IN ('ALLOW', 'BLOCK')),
    reason_code TEXT NOT NULL,
    profile_id TEXT,
    machine_id TEXT,
    machine_version TEXT,
    machine_definition_sha256 CHAR(64),
    audience TEXT,
    report_issuer_key_id TEXT,
    report_run_id TEXT,
    attestation_sha256 CHAR(64),
    CHECK (machine_definition_sha256 IS NULL OR machine_definition_sha256 ~ '^[0-9a-f]{64}$'),
    CHECK (attestation_sha256 IS NULL OR attestation_sha256 ~ '^[0-9a-f]{64}$')
);

CREATE INDEX IF NOT EXISTS verification_authorization_attempts_machine_idx
    ON usms.verification_authorization_attempts(machine_id, attempted_at DESC);
CREATE INDEX IF NOT EXISTS verification_authorization_attempts_decision_idx
    ON usms.verification_authorization_attempts(decision, attempted_at DESC);

DROP TRIGGER IF EXISTS verification_authorization_attempts_immutable ON usms.verification_authorization_attempts;
CREATE TRIGGER verification_authorization_attempts_immutable
BEFORE UPDATE OR DELETE ON usms.verification_authorization_attempts
FOR EACH ROW EXECUTE FUNCTION usms.reject_verification_authorization_mutation();

COMMENT ON TABLE usms.verification_authorization_attempts IS
    'Append-only record of every protected-operation authorization attempt, including denials.';
