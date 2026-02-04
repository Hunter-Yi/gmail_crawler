"""
자금내역 메일 알람 스크립트
- 삼성생명 K-Index 자금 내역 메일을 파싱하여 텔레그램으로 알람 전송
- 스케줄링: 매일 오후 2:30, 3:00, 3:30 실행
"""

from client.gmail_client import GmailClient
from client.telegram_client import TelegramClient
from client.fund_parser import FundParser
from config.config import FUND_MAIL_FILTERS
import asyncio
import json
import os
from datetime import datetime

PROCESSED_FUND_EMAILS_FILE = 'processed_fund_emails.json'

# 최종 확인 시간 (이 시간 이후에 없으면 "금일 자금내역 없음")
FINAL_CHECK_HOUR = 15
FINAL_CHECK_MINUTE = 15


def is_final_check_time() -> bool:
    """최종 확인 시간(오후 3:30 이후)인지 확인"""
    now = datetime.now()
    return (now.hour > FINAL_CHECK_HOUR or
            (now.hour == FINAL_CHECK_HOUR and now.minute >= FINAL_CHECK_MINUTE))


def load_processed_emails():
    """처리된 자금내역 이메일 ID 목록을 로드합니다."""
    if os.path.exists(PROCESSED_FUND_EMAILS_FILE):
        with open(PROCESSED_FUND_EMAILS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {'processed_ids': [], 'last_updated': datetime.now().isoformat()}


def save_processed_email(email_id):
    """처리된 이메일 ID를 저장합니다."""
    data = load_processed_emails()
    if email_id not in data['processed_ids']:
        data['processed_ids'].append(email_id)
        data['last_updated'] = datetime.now().isoformat()
        with open(PROCESSED_FUND_EMAILS_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


def build_search_query() -> str:
    """자금내역 메일 검색 쿼리를 생성합니다."""
    query_parts = []

    # 발신자 필터
    if FUND_MAIL_FILTERS['senders']:
        sender_query = ' OR '.join([f'from:{sender}' for sender in FUND_MAIL_FILTERS['senders']])
        query_parts.append(f'({sender_query})')

    # 제목 키워드 필터
    if FUND_MAIL_FILTERS['subject_keywords']:
        subject_query = ' OR '.join([f'subject:"{kw}"' for kw in FUND_MAIL_FILTERS['subject_keywords']])
        query_parts.append(f'({subject_query})')

    # 날짜 필터
    query_parts.append(f'newer_than:{FUND_MAIL_FILTERS["recent_days"]}d')

    final_query = ' '.join(query_parts)
    return final_query


async def main(test: bool = True) -> None:
    """메인 실행 함수"""
    print("=" * 50)
    print("자금내역 알람 프로그램 시작")
    print(f"실행 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)

    # 처리된 이메일 로드
    processed_emails = load_processed_emails()
    print(f"이전에 처리된 이메일 수: {len(processed_emails['processed_ids'])}")

    # 클라이언트 초기화
    print("\n클라이언트 초기화 중...")
    gmail_client = GmailClient()
    telegram_client = TelegramClient()
    fund_parser = FundParser()
    print("클라이언트 초기화 완료")

    # 검색 쿼리 생성
    query = build_search_query()
    print(f"\n검색 쿼리: {query}")

    # 이메일 검색
    print("\n이메일 검색 중...")
    try:
        messages = gmail_client.search_emails(query)
        print(f"검색된 이메일 수: {len(messages)}")

        if not messages:
            print("검색 결과가 없습니다.")
            today = datetime.now().strftime('%Y-%m-%d')
            if is_final_check_time():
                no_fund_message = f"[최종] 금일 자금내역 없음 ({today})"
                print(f"[최종확인] 알람 전송")
                await telegram_client.send_fund_alert(no_fund_message, test=test)
            else:
                waiting_message = f"[대기] 아직 자금내역이 도착하지 않았습니다 ({today})"
                print(f"알람 전송: 대기 메시지")
                await telegram_client.send_fund_alert(waiting_message, test=test)
            return

        # 이미 처리된 메시지 필터링
        new_messages = [
            msg for msg in messages
            if msg['id'] not in processed_emails['processed_ids']
        ]
        print(f"새로운 이메일 수: {len(new_messages)}")

        if not new_messages:
            print("새로운 자금내역 메일이 없습니다. (이미 처리됨)")
            # 테스트 모드: 실행 로그 전송
            if test:
                today = datetime.now().strftime('%Y-%m-%d')
                now_time = datetime.now().strftime('%H:%M:%S')
                log_message = f"[실행로그] {today} {now_time}\n검색: {len(messages)}건, 신규: 0건 (이미 처리됨)"
                await telegram_client.send_fund_alert(log_message, test=test)
            return

        # 모든 자금내역 수집
        all_fund_data = []
        today = datetime.now().strftime('%Y-%m-%d')
        today_dot = datetime.now().strftime('%Y.%m.%d')  # 메일 날짜 형식

        for idx, message in enumerate(new_messages, 1):
            print(f"\n[{idx}/{len(new_messages)}] 이메일 처리 중...")

            # 이메일 상세 정보
            email_details = gmail_client.get_email_details(message['id'])
            email_date = email_details.get('date', '')
            print(f"  제목: {email_details.get('subject', 'N/A')}")
            print(f"  날짜: {email_date}")

            # 당일 메일만 처리 (날짜 비교)
            if email_date != today_dot:
                print(f"  -> 오늘({today_dot}) 메일이 아님, 건너뜀")
                continue

            # HTML 본문 가져오기
            html_content = gmail_client.get_email_html(message['id'])
            if not html_content:
                print("  HTML 본문을 가져오지 못했습니다.")
                continue

            # 테이블 파싱
            fund_data = fund_parser.parse_email_html(html_content)
            print(f"  파싱된 펀드 수: {len(fund_data)}")

            # 0이 아닌 항목만 필터링
            non_zero_funds = fund_parser.filter_non_zero(fund_data)
            print(f"  금액 변동 펀드 수: {len(non_zero_funds)}")

            if non_zero_funds:
                all_fund_data.extend(non_zero_funds)

            # 처리 완료 표시
            save_processed_email(message['id'])

        # 텔레그램 알람 전송
        print("\n" + "=" * 50)
        if all_fund_data:
            formatted_message = fund_parser.format_summary(all_fund_data, today)
            print("알람 메시지:")
            print(formatted_message)
            print("=" * 50)

            await telegram_client.send_fund_alert(formatted_message, test=test)
            print("\n텔레그램 알람 전송 완료!")
        else:
            # 메일은 있지만 금액 변동이 없는 경우
            if is_final_check_time():
                no_fund_message = f"[최종] 금일 자금내역 없음 ({today})"
                print(f"[최종확인] 알람 전송")
            else:
                no_fund_message = f"[대기] 금일 자금 변동 없음 ({today})"
                print(f"알람 전송: 변동 없음")
            await telegram_client.send_fund_alert(no_fund_message, test=test)

    except Exception as e:
        print(f"오류 발생: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # test=True: 테스트 채널로 전송
    # test=False: 실제 채널로 전송
    asyncio.run(main(test=True))
