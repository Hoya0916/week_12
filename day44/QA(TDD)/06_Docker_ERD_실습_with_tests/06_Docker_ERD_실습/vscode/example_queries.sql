-- VS Code에서 실행할 수 있는 예시 쿼리
-- 사용 DB: PostgreSQL (sentinel)
-- 연결 정보: localhost:5432 / user: sentinel / password: sentinel123 / db: sentinel

-- 1. 전체 엔진 목록
SELECT * FROM engines;

-- 2. 최신 예측과 함께 엔진 조회
SELECT e.unit_id, p.predicted_rul, p.risk_level, p.last_observed_cycle
FROM engines e
LEFT JOIN LATERAL (
    SELECT * FROM predictions 
    WHERE unit_id = e.unit_id 
    ORDER BY created_at DESC 
    LIMIT 1
) p ON true;

-- 3. 특정 엔진의 센서 추이 (예: unit 1, s3)
SELECT cycle, value
FROM sensor_readings
WHERE unit_id = 1 AND sensor_id = 's3'
ORDER BY cycle;

-- 4. 위험 엔진 (RED)
SELECT unit_id, predicted_rul, risk_level
FROM predictions
WHERE risk_level = 'RED'
ORDER BY predicted_rul;

-- 5. 정비 요청 + 최신 결재 상태
SELECT mr.request_id, mr.unit_id, mr.status, mr.reason,
       ah.action, ah.comment, ah.acted_at
FROM maintenance_requests mr
LEFT JOIN approval_history ah ON mr.request_id = ah.request_id
ORDER BY mr.created_at DESC;
