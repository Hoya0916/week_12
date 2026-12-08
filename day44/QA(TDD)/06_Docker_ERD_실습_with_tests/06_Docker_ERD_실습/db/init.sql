-- Sentinel 예지보전 시스템 ERD 기반 스키마
-- 사용 DB: PostgreSQL 15
-- Docker Compose 기동 시 자동 실행 (init.sql)

-- 확장 (필요시)
-- CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 사용자
CREATE TABLE IF NOT EXISTS users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    role VARCHAR(30) NOT NULL CHECK (role IN ('maintenance', 'manager', 'admin')),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 엔진
CREATE TABLE IF NOT EXISTS engines (
    unit_id INTEGER PRIMARY KEY,
    engine_type VARCHAR(50) DEFAULT 'turbofan',
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 센서 마스터
CREATE TABLE IF NOT EXISTS sensors (
    sensor_id VARCHAR(10) PRIMARY KEY,  -- s1, s2, ...
    meaning TEXT,
    unit VARCHAR(30)
);

-- 센서 읽기 (시계열) - 정규화 방식
CREATE TABLE IF NOT EXISTS sensor_readings (
    reading_id BIGSERIAL PRIMARY KEY,
    unit_id INTEGER NOT NULL REFERENCES engines(unit_id),
    sensor_id VARCHAR(10) NOT NULL REFERENCES sensors(sensor_id),
    cycle INTEGER NOT NULL,
    value DOUBLE PRECISION NOT NULL,
    UNIQUE (unit_id, sensor_id, cycle)
);

CREATE INDEX IF NOT EXISTS idx_sensor_readings_unit_cycle 
    ON sensor_readings (unit_id, cycle);

-- 예측 결과
CREATE TABLE IF NOT EXISTS predictions (
    prediction_id SERIAL PRIMARY KEY,
    unit_id INTEGER NOT NULL REFERENCES engines(unit_id),
    model_name VARCHAR(50) NOT NULL,
    predicted_rul DOUBLE PRECISION,
    risk_level VARCHAR(10) CHECK (risk_level IN ('RED', 'YELLOW', 'GREEN')),
    last_observed_cycle INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_predictions_unit 
    ON predictions (unit_id, created_at DESC);

-- 정비 요청
CREATE TABLE IF NOT EXISTS maintenance_requests (
    request_id SERIAL PRIMARY KEY,
    unit_id INTEGER NOT NULL REFERENCES engines(unit_id),
    requested_by INTEGER REFERENCES users(user_id),
    due_date DATE,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected', 'completed')),
    reason TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 결재 이력
CREATE TABLE IF NOT EXISTS approval_history (
    history_id SERIAL PRIMARY KEY,
    request_id INTEGER NOT NULL REFERENCES maintenance_requests(request_id),
    approver_id INTEGER REFERENCES users(user_id),
    action VARCHAR(20) NOT NULL CHECK (action IN ('approve', 'reject')),
    comment TEXT,
    acted_at TIMESTAMPTZ DEFAULT NOW()
);

-- 시드 데이터 (간단한 예시)
INSERT INTO users (username, role) VALUES
    ('maintainer1', 'maintenance'),
    ('manager1', 'manager')
ON CONFLICT DO NOTHING;

INSERT INTO sensors (sensor_id, meaning, unit) VALUES
    ('s2', 'T24 팬 입구 온도', '°R'),
    ('s3', 'T30 HPC 출구 온도', '°R'),
    ('s4', 'T50 LPT 출구 온도', '°R')
ON CONFLICT DO NOTHING;

-- 예시 엔진 1대
INSERT INTO engines (unit_id) VALUES (1) ON CONFLICT DO NOTHING;

COMMENT ON DATABASE sentinel IS 'Sentinel 예지보전 시스템 - PostgreSQL';
