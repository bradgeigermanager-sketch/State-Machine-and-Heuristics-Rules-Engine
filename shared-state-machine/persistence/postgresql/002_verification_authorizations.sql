-- Additive migration: durable replay protection for authenticated USMS verification reports.
-- Apply after 001_core.sql. Each issuer/run pair can be consumed exactly once.
CREATE TABLE IF NOT EXISTS usms.verification_authorizations (
    authorization_id UUID PRIMARY KEY,
    issuer_key_id TEXT NOT NULL,
    report_run_id TEXT NOT NULL,
    profile_id TEXT NOT NULL,
    machine_id TEXT NOT NULL,
    machine_version TEXT NOT NULL,
    machine_definition_sha256 CHAR(64) NOT NULL
        CHECK (machine_definition_sha256 ~ '^[0-9a-f]{64}$'),
    report_generated_at TIMESTAMPTZ NOT NULL,
    expires_at TIMESTAMPTZ NOT NULL,
    decision TEXT NOT NULL CHECK (decision IN ('ALLOW', 'BLOCK')),
    consumed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (issuer_key_id, report_run_id),
    CHECK (expires_at > report_generated_at)
);

CREATE INDEX IF NOT EXISTS verification_authorizations_expiry_idx
    ON usms.verification_authorizations(expires_at);

CREATE INDEX IF NOT EXISTS verification_authorizations_machine_idx
    ON usms.verification_authorizations(machine_id, machine_version, consumed_at DESC);

-- The ledger is append-only. Expired rows may be archived by a separate,
-- explicitly governed retention process; ordinary application roles cannot edit them.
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
    'Append-only durable replay ledger for signed verification report authorizations.';
