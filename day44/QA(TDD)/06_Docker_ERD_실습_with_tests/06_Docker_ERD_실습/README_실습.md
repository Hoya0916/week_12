# Sentinel Docker + ERD 실습 가이드

## 사용한 DB
**PostgreSQL 15** (Alpine 이미지)  
- 호스트 접속: `localhost:5432`  
- 사용자: `sentinel`  
- 비밀번호: `sentinel123`  
- 데이터베이스: `sentinel`  
- 연결 문자열: `postgresql://sentinel:sentinel123@localhost:5432/sentinel`

스키마는 `db/init.sql`에 정의되어 있으며, `docker compose up` 시 자동으로 생성됩니다.

## 1. Docker Compose 실행

```bash
cd 06_Docker_ERD_실습
cp .env.example .env
docker compose up --build -d
```

- DB: `localhost:5432`
- Dashboard: `http://localhost:5173` (실제 레포를 dashboard/에 넣었을 때)
- Python 컨테이너: 대기 상태 (`docker exec -it sentinel-python bash`)

## 2. Visual Studio Code에서 DB 조회 및 CRUD

### 방법 A: SQLTools 확장 (추천)
1. VS Code에서 **SQLTools** 와 **SQLTools PostgreSQL/Cockroach Driver** 확장 설치
2. `vscode/settings.json.example` 내용을 `.vscode/settings.json`에 복사하거나 Connection을 수동 추가
3. SQLTools 사이드바에서 **Sentinel PostgreSQL** 연결
4. `vscode/example_queries.sql` 파일을 열고 쿼리 실행 (Ctrl+E 또는 우클릭 → Run Query)

### 방법 B: Python 스크립트
```bash
pip install psycopg2-binary
python vscode/crud_example.py
```
`crud_example.py`에서 Create / Read / Update / Delete 예시를 확인할 수 있습니다.

### 방법 C: 터미널에서 psql
```bash
docker exec -it sentinel-db psql -U sentinel -d sentinel
```
또는 로컬에 psql이 있으면:
```bash
psql postgresql://sentinel:sentinel123@localhost:5432/sentinel
```

## 3. 주요 테이블
- `engines` : 엔진 마스터
- `sensors` : 센서 정보
- `sensor_readings` : 사이클별 센서 값
- `predictions` : RUL 예측 및 위험도
- `maintenance_requests` : 정비 요청
- `approval_history` : 결재 이력
- `users` : 사용자/역할

## 4. 정리
```bash
docker compose down        # 컨테이너 중지
docker compose down -v     # 볼륨(데이터)까지 삭제
```

## 참고
- 원본 레포에는 Docker/DB가 없으므로, 이 실습 파일로 추가하는 구조입니다.
- 실제 `5_Sentinel_python`, `5_Sentinel_dashboard`를 `python/`, `dashboard/` 폴더에 배치하면 바로 빌드됩니다.
- ERD 교안(`06-02_DB_ERD_8시간_교안.pptx`)의 설계와 동일한 스키마를 사용합니다.
