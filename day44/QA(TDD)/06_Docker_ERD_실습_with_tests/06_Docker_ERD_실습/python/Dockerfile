# Python ML 파이프라인용 Dockerfile
# 5_Sentinel_python 폴더에 복사하거나, context를 해당 폴더로 지정해서 사용

FROM python:3.11-slim

WORKDIR /app

# 시스템 의존성 (필요시)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Python 패키지
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 코드 복사 (데이터는 볼륨으로 마운트 권장)
COPY scripts/ ./scripts/
COPY docs/ ./docs/
# data/ 는 볼륨으로 마운트

# 기본 실행 명령 (필요에 따라 변경)
CMD ["python", "scripts/01_eda.py"]
