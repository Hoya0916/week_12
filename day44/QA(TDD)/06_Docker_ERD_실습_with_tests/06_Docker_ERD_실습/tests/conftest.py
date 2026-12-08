"""
PostgreSQL 통합 테스트용 공통 fixture
사용 DB: PostgreSQL 15 (docker compose로 기동된 sentinel-db)

실행 전:
  docker compose up -d db
  pip install pytest psycopg2-binary

실행:
  pytest tests/ -v
"""

import os
import pytest
import psycopg2
from psycopg2.extras import RealDictCursor

# 환경변수로 덮어쓸 수 있게
DB_CONFIG = {
    "host": os.getenv("TEST_DB_HOST", "localhost"),
    "port": int(os.getenv("TEST_DB_PORT", "5432")),
    "user": os.getenv("TEST_DB_USER", "sentinel"),
    "password": os.getenv("TEST_DB_PASSWORD", "sentinel123"),
    "dbname": os.getenv("TEST_DB_NAME", "sentinel"),
}


@pytest.fixture(scope="session")
def db_conn():
    """세션 동안 하나의 연결을 유지 (테스트 간 격리 필요 시 function scope로 변경)"""
    conn = psycopg2.connect(**DB_CONFIG)
    conn.autocommit = False
    yield conn
    conn.close()


@pytest.fixture
def db(db_conn):
    """각 테스트마다 트랜잭션을 시작하고 끝나면 rollback"""
    db_conn.rollback()  # 이전 테스트 잔여 정리
    yield db_conn
    db_conn.rollback()  # 테스트 후 항상 롤백 → 격리


@pytest.fixture
def cursor(db):
    """딕셔너리 형태로 결과를 받는 커서"""
    cur = db.cursor(cursor_factory=RealDictCursor)
    yield cur
    cur.close()


def insert_engine(cursor, unit_id: int = 1):
    cursor.execute(
        "INSERT INTO engines (unit_id) VALUES (%s) ON CONFLICT DO NOTHING;",
        (unit_id,),
    )


def insert_user(cursor, username="tester", role="maintenance"):
    cursor.execute(
        """
        INSERT INTO users (username, role)
        VALUES (%s, %s)
        ON CONFLICT (username) DO UPDATE SET role = EXCLUDED.role
        RETURNING user_id;
        """,
        (username, role),
    )
    return cursor.fetchone()["user_id"]
