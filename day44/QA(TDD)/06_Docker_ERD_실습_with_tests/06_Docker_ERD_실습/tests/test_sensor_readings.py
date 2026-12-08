"""
센서 시계열(sensor_readings) 조회 테스트
대시보드 엔진 상세 화면의 센서 추이 그래프용
"""

import pytest


@pytest.fixture
def sensor_data(db, cursor):
    """테스트용 센서 + 읽기 데이터 준비"""
    cursor.execute(
        """
        INSERT INTO sensors (sensor_id, meaning, unit)
        VALUES ('s3', 'T30 HPC 출구 온도', '°R')
        ON CONFLICT DO NOTHING;
        """
    )
    cursor.execute("INSERT INTO engines (unit_id) VALUES (301) ON CONFLICT DO NOTHING;")

    # 사이클 1~5 데이터
    for cycle, value in [(1, 640.1), (2, 641.5), (3, 643.0), (4, 645.2), (5, 648.8)]:
        cursor.execute(
            """
            INSERT INTO sensor_readings (unit_id, sensor_id, cycle, value)
            VALUES (301, 's3', %s, %s)
            ON CONFLICT DO NOTHING;
            """,
            (cycle, value),
        )
    db.commit()
    yield
    # cleanup은 conftest의 rollback이 처리


def test_sensor_trend_ordered(sensor_data, cursor):
    """센서 값이 사이클 오름차순으로 조회되는가"""
    cursor.execute(
        """
        SELECT cycle, value
        FROM sensor_readings
        WHERE unit_id = 301 AND sensor_id = 's3'
        ORDER BY cycle;
        """
    )
    rows = cursor.fetchall()
    cycles = [r["cycle"] for r in rows]
    values = [float(r["value"]) for r in rows]

    assert cycles == [1, 2, 3, 4, 5]
    assert values == [640.1, 641.5, 643.0, 645.2, 648.8]
    # 이상 징후: 값이 점점 상승하는지 (단순 검증)
    assert values[-1] > values[0]


def test_sensor_range_query(sensor_data, cursor):
    """최근 N 사이클만 조회 (대시보드에서 자주 사용)"""
    cursor.execute(
        """
        SELECT cycle, value
        FROM sensor_readings
        WHERE unit_id = 301 AND sensor_id = 's3' AND cycle >= 3
        ORDER BY cycle;
        """
    )
    rows = cursor.fetchall()
    assert len(rows) == 3
    assert rows[0]["cycle"] == 3
    assert rows[-1]["cycle"] == 5
