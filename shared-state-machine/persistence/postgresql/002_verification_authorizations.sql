-- Additive migration: durable replay protection for authenticated USMS verification reports.
-- Apply after 001_core.sql. The unique issuer/run pair is the atomic replay boundary.
CREATE TABLE IF NOT EXISTS usms.verification_authorizations (
    authorization_id UUID PRIMARY KEY,
    issuer_key_id TEXT NOT NULL CHECK (length(btrim(issuer_key_id)) > 0),
    report_run_id TEXT NOT NULL CHECK (length(btrim(report_run_id)) > 0),
    expires_at TIMESTAMPTZ NOT NULL,
    consumed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (issuer_key_id, report_run_id)
);

CREATE INDEX IF NOT EXISTS verification_authorizations_expiry_idx
    ON usms.verification_authorizations(expires_at);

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
    'Append-only durable replay ledger; one issuer/report-run pair can be consumed once.';
