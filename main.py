from email import message
from client.gmail_client import GmailClient
from client.gpt_client import GPTClient
from client.telegram_client import TelegramClient
from config.config import MAIL_FILTERS
import asyncio
import json
import os
from datetime import datetime

PROCESSED_EMAILS_FILE = 'processed_emails.json'

def load_processed_emails():
    """처리된 이메일 ID 목록을 로드합니다."""
    if os.path.exists(PROCESSED_EMAILS_FILE):
        with open(PROCESSED_EMAILS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {'processed_ids': [], 'last_updated': datetime.now().isoformat()}

def save_processed_email(email_id):
    """처리된 이메일 ID를 저장합니다."""
    data = load_processed_emails()
    if email_id not in data['processed_ids']:
        data['processed_ids'].append(email_id)
        data['last_updated'] = datetime.now().isoformat()
        with open(PROCESSED_EMAILS_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

def build_search_query()->list[str]:
    """검색 쿼리를 생성합니다."""
    query_parts = []
    
    # 발신자 필터
    if MAIL_FILTERS['senders']:
        sender_query = ' OR '.join([f'{sender}' for sender in MAIL_FILTERS['senders']])
        sender_query = f'from: ({sender_query}) newer_than:{MAIL_FILTERS['recent_days']}d'
        query_parts.append(sender_query)
        print(f"발신자 쿼리: {sender_query}")
    
    # 제목 키워드 필터
    if MAIL_FILTERS['subject_keywords']:
        subject_query = ' OR '.join([f'subject:"{keyword}"' for keyword in MAIL_FILTERS['subject_keywords']])
        subject_query = f'{subject_query}'
        
        exclude_query = ' '.join([f'-subject:{keyword}' for keyword in MAIL_FILTERS['exclude_subject_keywords']])
        f_subject_query = f'{subject_query} {exclude_query} newer_than:{MAIL_FILTERS['recent_days']}d'
        query_parts.append(f_subject_query)
        print(f"제목 쿼리: {f_subject_query}")
    
    #final_query = ' '.join(query_parts)
    #print(f"최종 검색 쿼리: {final_query}")
    return query_parts

async def main(max_length: int = 2000, test: bool = True):
    print("프로그램 시작...")
    
    # 처리된 이메일 로드
    processed_emails = load_processed_emails()
    print(f"이전에 처리된 이메일 수: {len(processed_emails['processed_ids'])}")
    
    # 클라이언트 초기화
    print("Gmail 클라이언트 초기화 중...")
    gmail_client = GmailClient()
    print("Gmail 클라이언트 초기화 완료")
    
    print("GPT 클라이언트 초기화 중...")
    gpt_client = GPTClient()
    print("GPT 클라이언트 초기화 완료")
    
    print("텔레그램 클라이언트 초기화 중...")
    telegram_client = TelegramClient()
    print("텔레그램 클라이언트 초기화 완료")
    
    # 검색 쿼리 생성
    query_list = build_search_query()
    
    # 이메일 검색
    print("이메일 검색 시작")
    for i, query in enumerate(query_list, 1):
        print(f"쿼리 {i}: {query}")
    
    try:
        messages = []
        for query in query_list:
            ind_messages = gmail_client.search_emails(query)
            print(f"검색된 이메일 수: {len(ind_messages)}")
            messages.extend(ind_messages)
        
        if not messages:
            print("검색 결과가 없습니다. 다음을 확인해주세요:")
            print("1. 검색 쿼리가 올바른지")
            print("2. 해당 발신자나 키워드로 된 이메일이 있는지")
            print("3. Gmail API 권한이 올바르게 설정되어 있는지")
            return
        
        # 중복된 메시지 제거 및 이미 처리된 메시지 필터링
        unique_messages = []
        seen_ids = set()
        for message in messages:
            if message['id'] not in seen_ids and message['id'] not in processed_emails['processed_ids']:
                seen_ids.add(message['id'])
                unique_messages.append(message)
        messages = unique_messages
        print(f"중복 및 처리된 메시지 제거 후 총 이메일 수: {len(messages)}")
        
        # 비동기로 이메일 처리
        for idx, message in enumerate(messages, 1):
            print(f"\n이메일 {idx} 처리 중...")
            print(f"메시지 ID: {message['id']}")
            
            # 이메일 상세 정보 가져오기
            email_details = gmail_client.get_email_details(message['id'])
            print(f"이메일 상세 정보: {email_details}")
            
            # 이메일 본문 가져오기
            content = gmail_client.get_email_content(message['id'])
            print(f"이메일 본문 길이: {len(content) if content else 0} 문자")
            if len(content) > max_length:
                gpt_content = content[:max_length]
            else:
                gpt_content = content
            
            if gpt_content:
                # GPT로 요약
                print("GPT 요약 시작...")
                summary = await gpt_client.summarize_text(gpt_content)
                print(f"GPT 요약 결과: {summary[:100]}...")
                
                if summary:
                    # 텔레그램으로 전송
                    print("텔레그램 전송 시작...")
                    try:
                        await telegram_client.send_email_summary(email_details, summary, test=test)
                        save_processed_email(message['id'])
                        # 다음 요청 전에 딜레이 추가
                        await asyncio.sleep(1)  # 1초 대기
                    except Exception as e:
                        print(f"텔레그램 전송 중 오류 발생: {e}")
            else:
                print("이메일 본문을 가져오지 못했습니다.")

    except Exception as e:
        print(f"이메일 검색 중 오류 발생: {e}")
        return

if __name__ == "__main__":
    asyncio.run(main(test=True, max_length=2000))