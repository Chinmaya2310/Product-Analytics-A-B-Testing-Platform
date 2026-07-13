-- Analytics Platform — PostgreSQL Schema
-- Run: psql -U analytics_user -d analytics_db -f scripts/init_db.sql

CREATE TABLE IF NOT EXISTS users (
    id              VARCHAR PRIMARY KEY,
    email           VARCHAR UNIQUE,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    country         VARCHAR,
    acquisition_channel VARCHAR,
    plan            VARCHAR DEFAULT 'free',
    is_active       BOOLEAN DEFAULT TRUE,
    lifetime_value  FLOAT DEFAULT 0.0,
    session_count   INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS events (
    id          VARCHAR PRIMARY KEY,
    user_id     VARCHAR NOT NULL,
    event_type  VARCHAR NOT NULL,
    properties  JSONB DEFAULT '{}',
    timestamp   TIMESTAMPTZ DEFAULT NOW(),
    session_id  VARCHAR,
    platform    VARCHAR,
    CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS ix_events_user_id    ON events(user_id);
CREATE INDEX IF NOT EXISTS ix_events_event_type ON events(event_type);
CREATE INDEX IF NOT EXISTS ix_events_timestamp  ON events(timestamp);
CREATE INDEX IF NOT EXISTS ix_events_user_type  ON events(user_id, event_type);

CREATE TABLE IF NOT EXISTS experiments (
    id                          VARCHAR PRIMARY KEY,
    name                        VARCHAR NOT NULL,
    description                 VARCHAR,
    status                      VARCHAR DEFAULT 'draft',
    primary_metric              VARCHAR NOT NULL,
    variants                    JSONB DEFAULT '[]',
    significance_level          FLOAT DEFAULT 0.05,
    power                       FLOAT DEFAULT 0.80,
    minimum_detectable_effect   FLOAT DEFAULT 0.02,
    required_sample_size        INTEGER,
    started_at                  TIMESTAMPTZ,
    ended_at                    TIMESTAMPTZ,
    created_at                  TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS experiment_assignments (
    id              VARCHAR PRIMARY KEY,
    experiment_id   VARCHAR NOT NULL REFERENCES experiments(id) ON DELETE CASCADE,
    user_id         VARCHAR NOT NULL,
    variant         VARCHAR NOT NULL,
    assigned_at     TIMESTAMPTZ DEFAULT NOW(),
    converted       BOOLEAN DEFAULT FALSE,
    converted_at    TIMESTAMPTZ,
    conversion_value FLOAT
);

CREATE INDEX IF NOT EXISTS ix_assignments_exp  ON experiment_assignments(experiment_id);
CREATE INDEX IF NOT EXISTS ix_assignments_user ON experiment_assignments(user_id);
CREATE UNIQUE INDEX IF NOT EXISTS ix_assignments_exp_user
    ON experiment_assignments(experiment_id, user_id);
