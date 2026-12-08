# ERD 빈 템플릿 (수강생용)

아래 엔티티를 기반으로 관계를 그려보세요.  
도구: draw.io, dbdiagram.io, 또는 종이

## 필수 엔티티
- [ ] Engine (unit_id PK, ...)
- [ ] Sensor (sensor_id PK, meaning, unit)
- [ ] SensorReading (unit_id FK, sensor_id FK, cycle, value)
- [ ] Prediction (unit_id FK, predicted_rul, risk_level, ...)
- [ ] MaintenanceRequest (unit_id FK, status, reason, ...)
- [ ] ApprovalHistory (request_id FK, action, comment, ...)
- [ ] User (user_id PK, role, ...)

## 관계 체크리스트
- Engine 1 — N SensorReading
- Engine 1 — N Prediction
- Engine 1 — N MaintenanceRequest
- MaintenanceRequest 1 — N ApprovalHistory
- User 1 — N MaintenanceRequest (요청자)
- User 1 — N ApprovalHistory (승인자)

## 설계 시 고려할 점
- SensorReading을 정규화할 것인가, JSON으로 둘 것인가?
- risk_level은 저장할 것인가, 계산할 것인가?
- 대시보드 화면(엔진 목록, 상세, 결재함)을 지원하는가?

완성 후 `db/init.sql`과 비교해 보세요.
