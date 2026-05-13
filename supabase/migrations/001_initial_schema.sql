-- FraudLens Schema v1.0
-- Run against Supabase PostgreSQL

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Tenants table
CREATE TABLE IF NOT EXISTS tenants (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    api_key_hash TEXT NOT NULL,
    rate_limit_tier TEXT NOT NULL DEFAULT 'sandbox' CHECK (rate_limit_tier IN ('sandbox', 'starter', 'growth', 'enterprise')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- scored_events table (append-only)
CREATE TABLE IF NOT EXISTS scored_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    audit_log_id TEXT UNIQUE NOT NULL,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    transaction_id TEXT NOT NULL,
    raw_payload JSONB NOT NULL,
    feature_vector JSONB NOT NULL,
    score FLOAT4 NOT NULL,
    risk_level TEXT NOT NULL CHECK (risk_level IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    shap_values JSONB,
    top_reasons TEXT[],
    model_version TEXT NOT NULL,
    scored_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    feedback_label TEXT CHECK (feedback_label IN ('FALSE_POSITIVE', 'FALSE_NEGATIVE', 'CONFIRMED'))
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_scored_events_tenant_id ON scored_events(tenant_id);
CREATE INDEX IF NOT EXISTS idx_scored_events_transaction_id ON scored_events(transaction_id);
CREATE INDEX IF NOT EXISTS idx_scored_events_scored_at ON scored_events(scored_at DESC);
CREATE INDEX IF NOT EXISTS idx_scored_events_risk_level ON scored_events(risk_level);
CREATE INDEX IF NOT EXISTS idx_tenants_api_key_hash ON tenants(api_key_hash);

-- Row Level Security (RLS)
ALTER TABLE tenants ENABLE ROW LEVEL SECURITY;
ALTER TABLE scored_events ENABLE ROW LEVEL SECURITY;

-- Tenant RLS policies
CREATE POLICY " tenants_tenant_select" ON tenants
    FOR SELECT USING (auth.jwt() ->> 'tenant_id' = id::text);

-- scored_events RLS policies
CREATE POLICY " scored_events_tenant_insert" ON scored_events
    FOR INSERT WITH CHECK (true);

CREATE POLICY " scored_events_tenant_select" ON scored_events
    FOR SELECT USING (auth.jwt() ->> 'tenant_id' = tenant_id::text);

-- Append-only enforcement (disable update/delete)
COMMENT ON TABLE scored_events IS 'Append-only: UPDATE and DELETE operations are disabled via RLS';

-- Function to enforce append-only on scored_events
CREATE OR REPLACE FUNCTION prevent_update_delete_scored_events()
RETURNS TRIGGER AS $$
BEGIN
    RAISE EXCEPTION 'UPDATE and DELETE operations are not permitted on scored_events table';
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_prevent_update_delete_scored_events
BEFORE UPDATE OR DELETE ON scored_events
FOR EACH ROW EXECUTE FUNCTION prevent_update_delete_scored_events();