from client.telegram_client import TelegramClient
from datetime import datetime
import asyncio

async def test_telegram_message():
    # 텔레그램 클라이언트 초기화
    telegram_client = TelegramClient()
    
    # 테스트 메시지 전송
    test_message = """
    🔔 <b>테스트 메시지</b>
    
    이것은 텔레그램 메시지 전송 테스트입니다.
    현재 시간: {time}
    """.format(time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    
    try:
        # 테스트 모드로 메시지 전송 (test=True)
        result = await telegram_client.send_message(test_message, test=True)
        if result:
            print("메시지가 성공적으로 전송되었습니다.")
        else:
            print("메시지 전송에 실패했습니다.")
    except Exception as e:
        print(f"오류 발생: {e}")
    # finally:
        # 애플리케이션 종료
        # await telegram_client.application.shutdown()

if __name__ == "__main__":
    asyncio.run(test_telegram_message()) 