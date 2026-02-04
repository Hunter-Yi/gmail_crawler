# Gmail 크롤러 & 요약 봇

이 프로젝트는 Gmail API를 사용하여 특정 조건의 이메일을 필터링하고, OpenAI API를 통해 이메일 내용을 요약한 후, Telegram으로 전송하는 자동화 도구입니다.

## 기능
- Gmail API를 통한 이메일 필터링 및 수집
- OpenAI API를 활용한 이메일 내용 요약
- Telegram을 통한 요약 내용 전송

## 설치 방법

### 1. 패키지 설치 
```bash
# 가상환경 생성 및 활성화 (생략가능)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 또는
.\venv\Scripts\activate  # Windows

# 필요한 패키지 설치
pip install -r requirements.txt
```

### 2. GCP 설정 및 인증
0. 현재 제 개인 gmail credentials.json 파일로 되어있는데, 원하는 사용자의 GCP 인증 파일을 받아 교체하면됩니다.

1. [Google Cloud Console](https://console.cloud.google.com/)에 접속
2. 새 프로젝트 생성
3. Gmail API 활성화:
   - API 및 서비스 > 라이브러리로 이동
   - "Gmail API" 검색 및 활성화
4. 사용자 인증 정보 생성:
   - API 및 서비스 > 사용자 인증 정보로 이동
   - "사용자 인증 정보 만들기" > "OAuth 클라이언트 ID" 선택
   - 애플리케이션 유형: "데스크톱 앱" 선택
   - 클라이언트 이름 입력 후 생성
5. 생성된 credentials.json 파일을 `config` 폴더에 저장
6. 최초 실행 시 브라우저가 열리며 Google 계정 인증 필요
   - 인증 완료 후 `token.json` 파일이 자동 생성됨



### 3. OpenAI API 설정
0. 현재 제 OPEN AI key를 활용 중인데, 바꿔서 적용하시면 됩니다. 

1. [OpenAI Platform](https://platform.openai.com/)에 접속
2. 계정 생성 또는 로그인
3. API 키 생성:
   - Settings > API Keys로 이동
   - "Create new secret key" 클릭
   - 생성된 API 키를 안전한 곳에 복사

### 4. Telegram 봇 설정 (생략가능)
0. 현재 제가 만든 봇 채널 ID를 그대로 사용하셔도 무방합니다. 

1. Telegram에서 [@BotFather](https://t.me/botfather) 검색
2. `/newbot` 명령어로 새 봇 생성
3. 봇 이름과 사용자명 설정
4. 생성된 봇 토큰을 복사
5. 봇과 대화를 시작하여 chat_id 확인:
   - 봇과 대화 시작
   - 웹 브라우저에서 `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates` 접속
   - 응답에서 "chat" > "id" 값 확인

### 5. 환경 변수 설정 

`.env` 파일을 생성하고 다음 내용을 입력:
```
OPENAI_API_KEY=your_openai_api_key
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
GPT_MODEL=gpt-3.5-turbo
MAX_TOKENS=1000
TEMPERATURE=0.7
```

## 사용 방법
1. 모든 설정이 완료되면 메인 스크립트 실행:
```bash
python main.py
```

## 주의사항
- credentials.json과 token.json은 절대 공개 저장소에 업로드하지 마세요
- API 키와 토큰은 안전하게 보관하세요
- .env 파일을 .gitignore에 추가하여 실수로 공개되지 않도록 하세요