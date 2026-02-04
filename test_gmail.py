from client.gmail_client import GmailClient
import time

def test_email_content():
    print("Gmail 클라이언트 테스트 시작...")
    
    # Gmail 클라이언트 초기화
    gmail_client = GmailClient()
    
    # 최근 이메일 검색
    print("\n최근 이메일 검색 중...")
    messages = gmail_client.search_emails('in:inbox')
    
    if not messages:
        print("검색된 이메일이 없습니다.")
        return
    
    print(f"\n검색된 이메일 수: {len(messages)}")
    
    # 처음 3개의 이메일만 테스트
    for i, message in enumerate(messages[:3], 1):
        print(f"\n=== 이메일 {i} 테스트 ===")
        
        # 이메일 상세 정보 가져오기
        details = gmail_client.get_email_details(message['id'])
        print(f"제목: {details.get('subject', '제목 없음')}")
        print(f"발신자: {details.get('from', '발신자 없음')}")
        
        # 이메일 본문 가져오기
        content = gmail_client.get_email_content(message['id'])
        if content:
            print("\n이메일 본문:")
            print("-" * 50)
            print(content[:500] + "..." if len(content) > 500 else content)
            print("-" * 50)
            print(f"본문 길이: {len(content)} 문자")
        else:
            print("이메일 본문을 가져오지 못했습니다.")
        
        # API 호출 제한을 피하기 위한 대기
        time.sleep(1)

if __name__ == "__main__":
    test_email_content() 