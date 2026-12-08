# PostgreSQL 통합 테스트 실행 가이드

## 사전 준비
```bash
# 1. DB 기동 (프로젝트 루트에서)
docker compose up -d db

# 2. 의존성
pip install pytest psycopg2-binary
```

## 실행
```bash
# 전체
pytest tests/ -v

# 특정 파일
pytest tests/test_predictions.py -v
pytest tests/test_maintenance.py -v
pytest tests/test_sensor_readings.py -v

# 실패 시 더 자세히
pytest tests/ -v --tb=short
```

## 환경변수로 DB 변경 (선택)
```bash
export TEST_DB_HOST=localhost
export TEST_DB_PORT=5432
export TEST_DB_USER=sentinel
export TEST_DB_PASSWORD=sentinel123
export TEST_DB_NAME=sentinel
pytest tests/ -v
```

## 테스트 구조
- `conftest.py` : DB 연결 + 트랜잭션 롤백 fixture
- `test_predictions.py` : 예측 저장/조회/제약/최신값
- `test_maintenance.py` : 정비 요청 생성·승인·목록
- `test_sensor_readings.py` : 센서 시계열 조회

## 주의
- 각 테스트는 `db` fixture가 끝나면서 **rollback** 되므로 데이터가 남지 않습니다.
- 일부 테스트에서 `db.commit()`을 호출한 경우에도 fixture가 최종 rollback 합니다.
- FK·CHECK 제약 위반 테스트는 `pytest.raises`로 확인합니다.

## TDD 연습 방법
1. 새 기능(예: “위험 엔진만 조회”)에 대해 실패하는 테스트를 먼저 작성
2. 최소한의 SQL/코드로 테스트 통과
3. 필요하면 리팩터링
