# Sentinel Docker + PostgreSQL 기본기 실습

터보팬 엔진 예지보전(Sentinel) 프로젝트를 기준으로  
**Docker Compose**와 **PostgreSQL** 기본기를 익히는 실습 파일입니다.

## 사용한 DB
**PostgreSQL 15**

| 항목 | 값 |
|------|-----|
| 호스트 | `localhost` |
| 포트 | `5432` |
| 사용자 | `sentinel` |
| 비밀번호 | `sentinel123` |
| 데이터베이스 | `sentinel` |
| 연결 문자열 | `postgresql://sentinel:sentinel123@localhost:5432/sentinel` |

---

## 사전 준비
- Docker Desktop 설치 (Windows/Mac) 또는 Docker Engine + Compose
- (선택) Visual Studio Code + SQLTools 확장

확인:
```bash
docker --version
docker compose version
```

---

## 1. 실행 방법 (가장 기본)

```bash
# 1) 이 폴더로 이동
cd 06_Docker_ERD_실습

# 2) 환경 파일 복사
cp .env.example .env

# 3) DB 포함 스택 기동 (백그라운드)
docker compose up -d

# 4) 상태 확인
docker compose ps
```

정상 기동되면 `sentinel-db` 컨테이너가 떠 있고,  
스키마(`db/init.sql`)가 자동으로 생성됩니다.

### 중지 / 완전 삭제
```bash
docker compose down          # 컨테이너만 중지
docker compose down -v       # 데이터(볼륨)까지 삭제
```

---

## 2. DB 접속 확인

### 방법 A: Docker 안에서 psql
```bash
docker exec -it sentinel-db psql -U sentinel -d sentinel
```
접속 후 예시:
```sql
\dt                  -- 테이블 목록
SELECT * FROM engines;
SELECT * FROM sensors;
\q                   -- 종료
```

### 방법 B: 호스트에서 (psql 설치되어 있을 때)
```bash
psql postgresql://sentinel:sentinel123@localhost:5432/sentinel
```

---

## 3. Visual Studio Code에서 조회·CRUD

### 추천: SQLTools
1. VS Code 확장 설치  
   - **SQLTools**  
   - **SQLTools PostgreSQL/Cockroach Driver**
2. 연결 추가 (또는 `vscode/settings.json.example` 참고)
   - Server: `localhost`
   - Port: `5432`
   - Database: `sentinel`
   - Username: `sentinel`
   - Password: `sentinel123`
3. `vscode/example_queries.sql` 파일을 열고 쿼리 실행

### Python으로 CRUD 연습
```bash
pip install psycopg2-binary
python vscode/crud_example.py
```
Create / Read / Update / Delete 예시가 들어 있습니다.

---

## 4. 폴더 구성

```
06_Docker_ERD_실습/
├── README.md                 ← 이 파일 (실행 가이드)
├── docker-compose.yml        ← DB + Python + Dashboard 정의
├── .env.example
├── db/
│   └── init.sql              ← 테이블 생성 스크립트 (자동 실행)
├── python/
│   ├── Dockerfile
│   └── requirements.txt
├── dashboard/
│   └── Dockerfile
├── vscode/
│   ├── example_queries.sql   ← 조회 예시
│   ├── crud_example.py       ← CRUD 예시
│   └── settings.json.example
└── ERD_빈템플릿.md           ← 직접 그려보는 용
```

---

## 5. 기본기 연습 순서 (추천)

1. `docker compose up -d` 로 DB 띄우기
2. `docker exec ... psql` 로 접속해서 `\dt` 와 `SELECT` 해보기
3. `vscode/example_queries.sql` 로 조인·조회 연습
4. `crud_example.py` 로 데이터 넣고 조회·수정·삭제 해보기
5. (선택) `ERD_빈템플릿.md`를 보고 테이블 관계를 직접 그려보기

---

## 참고
- 원본 레포(`5_Sentinel_python`, `5_Sentinel_dashboard`)에는 Docker와 DB가 없습니다.  
  이 실습 파일로 **기본 환경을 추가**하는 구조입니다.
- Python/Dashboard 서비스를 실제로 빌드하려면 각 레포 소스를 `python/`, `dashboard/` 폴더에 넣으면 됩니다.  
  **DB만 먼저 익히는 경우에는 넣지 않아도 됩니다.**
- 스키마는 예지보전 시스템(엔진, 센서, 예측, 정비요청, 결재)을 단순화한 것입니다.
