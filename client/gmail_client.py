import os
import base64
import re
from email.mime.text import MIMEText
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from config.config import GMAIL_CREDENTIALS_FILE, GMAIL_TOKEN_FILE, GMAIL_SCOPES
from email.utils import parsedate_to_datetime
from datetime import datetime

class GmailClient:
    def __init__(self):
        self.service = None
        self.creds = None
        self._authenticate()

    def _authenticate(self):
        """Gmail API 인증을 수행합니다."""
        try:
            if os.path.exists(GMAIL_TOKEN_FILE):
                self.creds = Credentials.from_authorized_user_file(GMAIL_TOKEN_FILE, GMAIL_SCOPES)
            
            if not self.creds or not self.creds.valid:
                if self.creds and self.creds.expired and self.creds.refresh_token:
                    self.creds.refresh(Request())
                else:
                    if not os.path.exists(GMAIL_CREDENTIALS_FILE):
                        raise FileNotFoundError(f"Credentials file not found at: {GMAIL_CREDENTIALS_FILE}")
                    flow = InstalledAppFlow.from_client_secrets_file(
                        GMAIL_CREDENTIALS_FILE, GMAIL_SCOPES)
                    self.creds = flow.run_local_server(port=0)
                
                with open(GMAIL_TOKEN_FILE, 'w') as token:
                    token.write(self.creds.to_json())

            self.service = build('gmail', 'v1', credentials=self.creds)
        except Exception as e:
            print(f"인증 중 오류 발생: {e}")
            raise

    def search_emails(self, query=''):
        """지정된 쿼리로 이메일을 검색합니다."""
        try:
            results = self.service.users().messages().list(
                userId='me', q=query).execute()
            messages = results.get('messages', [])
            return messages
        except Exception as e:
            print(f"이메일 검색 중 오류 발생: {e}")
            return []

    def _clean_text(self, text):
        """텍스트를 정리합니다."""
        if not text:
            return ""
        
        # HTML 태그 제거
        text = re.sub(r'<[^>]+>', '', text)
        
        # 특수 문자 및 개행문자 처리
        text = re.sub(r'[\r\n\t]+', ' ', text)  # 개행문자를 공백으로 변경
        text = re.sub(r'\s+', ' ', text)  # 연속된 공백을 하나로 변경
        
        # 이메일 서명 제거 (일반적인 패턴)
        text = re.sub(r'--\s*\n.*$', '', text, flags=re.DOTALL)  # 이메일 서명 제거
        text = re.sub(r'Best regards,.*$', '', text, flags=re.DOTALL)
        text = re.sub(r'Regards,.*$', '', text, flags=re.DOTALL)
        
        # 앞뒤 공백 제거
        text = text.strip()
        
        return text

    def get_email_content(self, message_id):
        """이메일의 내용을 가져옵니다."""
        try:
            message = self.service.users().messages().get(
                userId='me', id=message_id, format='full').execute()

            def get_text_from_parts(parts):
                text = ""
                for part in parts:
                    if part['mimeType'] == 'text/plain':
                        if 'data' in part['body']:
                            text += base64.urlsafe_b64decode(part['body']['data']).decode()
                    elif part['mimeType'] == 'text/html':
                        if 'data' in part['body']:
                            text += base64.urlsafe_b64decode(part['body']['data']).decode()
                    elif 'parts' in part:
                        text += get_text_from_parts(part['parts'])
                return text

            # 멀티파트 이메일인 경우
            if 'parts' in message['payload']:
                raw_text = get_text_from_parts(message['payload']['parts'])
            # 단일 부분 이메일인 경우
            elif 'body' in message['payload'] and 'data' in message['payload']['body']:
                raw_text = base64.urlsafe_b64decode(message['payload']['body']['data']).decode()
            else:
                return None

            # 텍스트 정리
            cleaned_text = self._clean_text(raw_text)
            return cleaned_text

        except Exception as e:
            print(f"이메일 내용 가져오기 중 오류 발생: {e}")
            return None

    def get_email_html(self, message_id):
        """이메일의 HTML 원본을 가져옵니다 (테이블 파싱용)."""
        try:
            message = self.service.users().messages().get(
                userId='me', id=message_id, format='full').execute()

            def get_html_from_parts(parts):
                html = ""
                for part in parts:
                    if part['mimeType'] == 'text/html':
                        if 'data' in part['body']:
                            html += base64.urlsafe_b64decode(part['body']['data']).decode()
                    elif 'parts' in part:
                        html += get_html_from_parts(part['parts'])
                return html

            # 멀티파트 이메일인 경우
            if 'parts' in message['payload']:
                html_content = get_html_from_parts(message['payload']['parts'])
            # 단일 부분 이메일인 경우
            elif 'body' in message['payload'] and 'data' in message['payload']['body']:
                html_content = base64.urlsafe_b64decode(message['payload']['body']['data']).decode()
            else:
                return None

            return html_content

        except Exception as e:
            print(f"이메일 HTML 가져오기 중 오류 발생: {e}")
            return None

    def get_email_details(self, message_id):
        """이메일의 상세 정보(제목, 발신자 등)를 가져옵니다."""
        try:
            message = self.service.users().messages().get(
                userId='me', id=message_id, format='metadata',
                metadataHeaders=['From', 'Subject', 'Date']).execute()
            
            headers = message['payload']['headers']
            details = {}
            
            for header in headers:
                if header['name'] == 'From':
                    details['from'] = header['value']
                elif header['name'] == 'Subject':
                    details['subject'] = header['value']
                elif header['name'] == 'Date':
                    # 이메일 날짜를 datetime 객체로 변환
                    date_obj = parsedate_to_datetime(header['value'])
                    # YYYY.MM.DD 형식으로 포맷팅
                    details['date'] = date_obj.strftime('%Y.%m.%d')
            
            return details
        except Exception as e:
            print(f"이메일 상세 정보 가져오기 중 오류 발생: {e}")
            return {}

    def get_recent_emails(self, max_results=10):
        """최근 이메일을 가져옵니다."""
        try:
            results = self.service.users().messages().list(
                userId='me',
                maxResults=max_results,
                q='in:inbox').execute()
            
            messages = results.get('messages', [])
            email_list = []
            
            for message in messages:
                details = self.get_email_details(message['id'])
                content = self.get_email_content(message['id'])
                
                email_info = {
                    'id': message['id'],
                    'from': details.get('from', ''),
                    'subject': details.get('subject', ''),
                    'content': content
                }
                email_list.append(email_info)
            
            return email_list
        except Exception as e:
            print(f"최근 이메일 가져오기 중 오류 발생: {e}")
            return [] 