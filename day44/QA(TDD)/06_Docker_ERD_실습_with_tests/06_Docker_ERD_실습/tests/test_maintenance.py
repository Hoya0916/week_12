"""
정비 요청 · 결재 이력 CRUD 통합 테스트
대시보드 “정비 계획 / 결재함” 기능의 DB 계층 검증
"""

import pytest


def test_create_maintenance_request(db, cursor):
    """위험 엔진에 대해 정비 요청 생성"""
    # 사용자 + 엔진 준비
    cursor.execute(
        "INSERT INTO users (username, role) VALUES ('req_user', 'maintenance') ON CONFLICT DO NOTHING RETURNING user_id;"
    )
    # ON CONFLICT DO NOTHING 이면 RETURNING이 없을 수 있으므로 다시 조회
    cursor.execute("SELECT user_id FROM users WHERE username = 'req_user';")
    user_id = cursor.fetchone()["user_id"]

    cursor.execute("INSERT INTO engines (unit_id) VALUES (201) ON CONFLICT DO NOTHING;")

    cursor.execute(
        """
        INSERT INTO maintenance_requests (unit_id, requested_by, reason, status)
        VALUES (%s, %s, %s, 'pending')
        RETURNING request_id, status;
        """,
        (201, user_id, "RUL 30 이하, 긴급 점검 필요"),
    )
    row = cursor.fetchone()
    db.commit()

    assert row["status"] == "pending"
    assert row["request_id"] is not None


def test_approve_request_creates_history(db, cursor):
    """승인 시 status 변경 + approval_history 기록 (원자적)"""
    # 준비
    cursor.execute(
        "INSERT INTO users (username, role) VALUES ('approver', 'manager') ON CONFLICT DO NOTHING;"
    )
    cursor.execute("SELECT user_id FROM users WHERE username = 'approver';")
    approver_id = cursor.fetchone()["user_id"]

    cursor.execute("INSERT INTO engines (unit_id) VALUES (202) ON CONFLICT DO NOTHING;")
    cursor.execute(
        """
        INSERT INTO maintenance_requests (unit_id, reason, status)
        VALUES (202, '테스트 요청', 'pending')
        RETURNING request_id;
        """
    )
    request_id = cursor.fetchone()["request_id"]

    # 승인 처리 (실제 서비스에서는 트랜잭션으로 묶음)
    cursor.execute(
        """
        UPDATE maintenance_requests
        SET status = 'approved'
        WHERE request_id = %s;
        """,
        (request_id,),
    )
    cursor.execute(
        """
        INSERT INTO approval_history (request_id, approver_id, action, comment)
        VALUES (%s, %s, 'approve', '현장 확인 후 승인');
        """,
        (request_id, approver_id),
    )
    db.commit()

    # 검증
    cursor.execute(
        "SELECT status FROM maintenance_requests WHERE request_id = %s;",
        (request_id,),
    )
    assert cursor.fetchone()["status"] == "approved"

    cursor.execute(
        "SELECT action, comment FROM approval_history WHERE request_id = %s;",
        (request_id,),
    )
    hist = cursor.fetchone()
    assert hist["action"] == "approve"
    assert "승인" in hist["comment"]


def test_list_pending_requests(db, cursor):
    """결재함: pending 상태만 조회"""
    cursor.execute("INSERT INTO engines (unit_id) VALUES (203) ON CONFLICT DO NOTHING;")
    cursor.execute(
        """
        INSERT INTO maintenance_requests (unit_id, reason, status)
        VALUES
            (203, '대기1', 'pending'),
            (203, '완료1', 'approved'),
            (203, '대기2', 'pending');
        """
    )
    db.commit()

    cursor.execute(
        """
        SELECT request_id, reason
        FROM maintenance_requests
        WHERE status = 'pending' AND unit_id = 203
        ORDER BY request_id;
        """
    )
    rows = cursor.fetchall()
    assert len(rows) == 2
    assert all("대기" in r["reason"] for r in rows)
