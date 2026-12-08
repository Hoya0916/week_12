"""
예측 결과(predictions) DB 저장·조회 통합 테스트
이상탐지 대시보드의 핵심: RUL 예측이 올바른 엔진에 올바른 위험도로 저장되는가
"""

import pytest
import psycopg2


def test_insert_and_read_prediction(db, cursor):
    """Red → Green: 예측을 저장하고 다시 읽어 값이 일치하는지"""
    # Arrange
    cursor.execute("INSERT INTO engines (unit_id) VALUES (101) ON CONFLICT DO NOTHING;")

    # Act
    cursor.execute(
        """
        INSERT INTO predictions
            (unit_id, model_name, predicted_rul, risk_level, last_observed_cycle)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING prediction_id;
        """,
        (101, "gru", 32.5, "RED", 180),
    )
    pid = cursor.fetchone()["prediction_id"]
    db.commit()  # 이 테스트에서는 명시적 commit (다른 테스트와 격리 위해 나중에 rollback)

    # Assert
    cursor.execute(
        "SELECT * FROM predictions WHERE prediction_id = %s;",
        (pid,),
    )
    row = cursor.fetchone()
    assert row["unit_id"] == 101
    assert row["model_name"] == "gru"
    assert float(row["predicted_rul"]) == 32.5
    assert row["risk_level"] == "RED"
    assert row["last_observed_cycle"] == 180


def test_risk_level_constraint(db, cursor):
    """잘못된 위험도는 DB 제약으로 거부되어야 함"""
    cursor.execute("INSERT INTO engines (unit_id) VALUES (102) ON CONFLICT DO NOTHING;")

    with pytest.raises(psycopg2.errors.CheckViolation):
        cursor.execute(
            """
            INSERT INTO predictions
                (unit_id, model_name, predicted_rul, risk_level, last_observed_cycle)
            VALUES (102, 'gru', 50, 'INVALID', 100);
            """
        )
        db.commit()


def test_latest_prediction_per_engine(db, cursor):
    """엔진별 최신 예측만 조회 (대시보드 엔진 목록용)"""
    cursor.execute("INSERT INTO engines (unit_id) VALUES (103) ON CONFLICT DO NOTHING;")

    # 오래된 예측
    cursor.execute(
        """
        INSERT INTO predictions (unit_id, model_name, predicted_rul, risk_level, last_observed_cycle)
        VALUES (103, 'gru', 90, 'GREEN', 50);
        """
    )
    # 최신 예측
    cursor.execute(
        """
        INSERT INTO predictions (unit_id, model_name, predicted_rul, risk_level, last_observed_cycle)
        VALUES (103, 'gru', 28, 'RED', 200);
        """
    )
    db.commit()

    cursor.execute(
        """
        SELECT DISTINCT ON (unit_id)
               unit_id, predicted_rul, risk_level, created_at
        FROM predictions
        WHERE unit_id = 103
        ORDER BY unit_id, created_at DESC;
        """
    )
    row = cursor.fetchone()
    assert row["risk_level"] == "RED"
    assert float(row["predicted_rul"]) == 28


def test_foreign_key_engine_must_exist(db, cursor):
    """존재하지 않는 엔진에 예측을 넣으면 FK 위반"""
    with pytest.raises(psycopg2.errors.ForeignKeyViolation):
        cursor.execute(
            """
            INSERT INTO predictions
                (unit_id, model_name, predicted_rul, risk_level, last_observed_cycle)
            VALUES (99999, 'gru', 40, 'RED', 10);
            """
        )
        db.commit()
