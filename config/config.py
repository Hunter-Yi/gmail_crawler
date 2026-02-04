import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

# 기본 디렉토리 설정
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Gmail API 설정
GMAIL_CREDENTIALS_FILE = os.path.join(BASE_DIR, 'config', 'credentials.json')
GMAIL_TOKEN_FILE = os.path.join(BASE_DIR, 'config', 'token.json')
GMAIL_SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send'
]

# GPT API 설정
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

# Telegram 설정
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')
TELEGRAM_CHAT_ID_TEST = os.getenv('TELEGRAM_CHAT_ID_TEST')

# 메일 필터링 설정ㄷ
MAIL_FILTERS = {
    'senders': ['oliver.matthew@clsa.com',
                'msk.ied@morganstanley.com',
                'haibin.zhu@jpmresearchmail.com'],  # 발신자 이메일 주소 리스트
    
    'subject_keywords': ['모간스탠리', 'JPM', 'BENTHOS', 'CLSA', 'MORGAN STANLEY', 'MS', 'japan'],  # 제목 키워드 리스트
    'exclude_subject_keywords': ['webinar'],  # 제목 제외 키워드 리스트
    'recent_days': 60  # 최근 며칠 이메일 검색
}

# GPT 요약 설정
GPT_MODEL = os.getenv('GPT_MODEL')
MAX_TOKENS = os.getenv('MAX_TOKENS')
TEMPERATURE = os.getenv('TEMPERATURE')

# 자금내역 메일 필터링 설정
FUND_MAIL_FILTERS = {
    'senders': ['juyeong.lee1@kbfg.com'],
    'subject_keywords': ['자금 내역 송부', '자금내역'],
    'recent_days': 1  # 당일 메일만 검색
}

# 펀드코드 매핑 (보험사코드 -> 관리코드)
FUND_CODE_MAP = {
    "262922": "#6077",
    "127421": "#6083",
    "262022": "#60A9",
    "272325": "#60C0",
}

print(BASE_DIR)