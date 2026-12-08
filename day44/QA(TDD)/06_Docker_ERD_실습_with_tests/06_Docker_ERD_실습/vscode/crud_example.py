"""
VS Code에서 실행 가능한 CRUD 예시 스크립트
사용 DB: PostgreSQL
연결: localhost:5432, user=sentinel, password=sentinel123, db=sentinel

실행 방법 (VS Code 터미널):
  pip install psycopg2-binary
  python crud_example.py
"""

import psycopg2
from psycopg2.extras import RealDictCursor

# 연결 정보 (호스트에서 접속할 때)
CONN_PARAMS = {
    "host": "localhost",
    "port": 5432,
    "user": "sentinel",
    "password": "sentinel123",
    "dbname": "sentinel",
}

def get_conn():
    return psycopg2.connect(**CONN_PARAMS)

def create_prediction(unit_id: int, model_name: str, predicted_rul: float, risk_level: str, last_cycle: int):
    """Create: 예측 결과 저장"""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO predictions (unit_id, model_name, predicted_rul, risk_level, last_observed_cycle)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING prediction_id;
            """, (unit_id, model_name, predicted_rul, risk_level, last_cycle))
            pid = cur.fetchone()[0]
            conn.commit()
            print(f"[CREATE] prediction_id={pid}")
            return pid

def read_predictions(unit_id: int = None):
    """Read: 예측 조회"""
    with get_conn() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            if unit_id:
                cur.execute("SELECT * FROM predictions WHERE unit_id = %s ORDER BY created_at DESC;", (unit_id,))
            else:
                cur.execute("SELECT * FROM predictions ORDER BY created_at DESC LIMIT 20;")
            rows = cur.fetchall()
            for r in rows:
                print(dict(r))
            return rows

def update_request_status(request_id: int, new_status: str):
    """Update: 정비 요청 상태 변경"""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE maintenance_requests
                SET status = %s
                WHERE request_id = %s
                RETURNING request_id, status;
            """, (new_status, request_id))
            row = cur.fetchone()
            conn.commit()
            print(f"[UPDATE] {row}")
            return row

def delete_prediction(prediction_id: int):
    """Delete: 예측 삭제 (실습용)"""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM predictions WHERE prediction_id = %s RETURNING prediction_id;", (prediction_id,))
            row = cur.fetchone()
            conn.commit()
            print(f"[DELETE] {row}")
            return row

def create_maintenance_request(unit_id: int, reason: str, requested_by: int = 1):
    """정비 요청 생성"""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO maintenance_requests (unit_id, requested_by, reason, status)
                VALUES (%s, %s, %s, 'pending')
                RETURNING request_id;
            """, (unit_id, requested_by, reason))
            rid = cur.fetchone()[0]
            conn.commit()
            print(f"[CREATE] request_id={rid}")
            return rid

if __name__ == "__main__":
    print("=== Sentinel DB CRUD 예시 (PostgreSQL) ===\n")

    # Create
    pid = create_prediction(1, "gru", 35.2, "RED", 180)
    create_maintenance_request(1, "RUL 40 이하 예측, 정비 검토 필요")

    # Read
    print("\n--- 최근 예측 ---")
    read_predictions()

    # Update (요청이 있다고 가정)
    # update_request_status(1, "approved")

    # Delete (원하면 주석 해제)
    # delete_prediction(pid)

    print("\n완료. VS Code에서 SQLTools 또는 이 스크립트로 조회·수정하세요.")
