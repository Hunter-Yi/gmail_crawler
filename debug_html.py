"""HTML 디버그 스크립트"""
from client.gmail_client import GmailClient
from config.config import FUND_MAIL_FILTERS

gmail_client = GmailClient()

# 검색
query = f"(from:juyeong.lee1@kbfg.com) newer_than:1d"
messages = gmail_client.search_emails(query)

print(f"검색된 메일: {len(messages)}")

for i, msg in enumerate(messages[:2]):
    details = gmail_client.get_email_details(msg['id'])
    html = gmail_client.get_email_html(msg['id'])

    print(f"\n=== 메일 {i+1}: {details.get('subject')} ===")

    # HTML 저장
    filename = f"debug_email_{i+1}.html"
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(html or "No HTML")
    print(f"저장됨: {filename}")
