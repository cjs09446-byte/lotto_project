# 1. 파이썬 3.11 환경을 베이스로 사용
FROM python:3.11

# 2. 컨테이너 안에서 작업할 폴더 설정
WORKDIR /app

# 3. 라이브러리 목록 복사 및 설치
COPY requirements.txt .
RUN pip install -r requirements.txt

# 4. 현재 폴더의 모든 코드를 컨테이너로 복사
COPY . .

# 5. 서버 실행 (0.0.0.0으로 열어야 외부 접속 가능)
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]