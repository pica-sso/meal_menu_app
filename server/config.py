import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

# 서버 설정
SERVER_HOST = os.getenv("SERVER_HOST", "127.0.0.1")
SERVER_PORT = int(os.getenv("SERVER_PORT", 8000))
DEBUG_MODE = os.getenv("DEBUG_MODE", "True") == "True"

# 로깅 설정
LOG_FILE_PATH = os.getenv("LOG_FILE_PATH", "./logs/server.log")

# 식단 페이지 기본 주소 (예: https://intranet.example.com)
# 사내 주소는 코드에 넣지 않고 .env 에만 둡니다.
MEAL_INTRANET_URL = os.getenv("MEAL_INTRANET_URL", "").strip()
