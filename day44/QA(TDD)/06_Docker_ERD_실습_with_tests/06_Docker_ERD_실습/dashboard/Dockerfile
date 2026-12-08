# React Dashboard용 Dockerfile
# 5_Sentinel_dashboard 폴더에 복사하거나 context를 해당 폴더로 지정

FROM node:20-alpine

WORKDIR /app

# 의존성 설치
COPY package*.json ./
RUN npm ci

# 소스 복사
COPY . .

# 개발 서버 (실습용). 프로덕션은 build 후 nginx 등 사용
EXPOSE 5173
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
