import telegram
from telegram.ext import Application
from config.config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, TELEGRAM_CHAT_ID_TEST


class TelegramClient:
    def __init__(self) -> None:
        if not TELEGRAM_BOT_TOKEN:
            raise ValueError("TELEGRAM_BOT_TOKEN이 설정되지 않았습니다.")
        if not TELEGRAM_CHAT_ID_TEST:
            raise ValueError("TELEGRAM_CHAT_ID_TEST가 설정되지 않았습니다.")

        self.token: str = TELEGRAM_BOT_TOKEN
        self.chat_id = TELEGRAM_CHAT_ID
        self.test_chat_id: int = int(TELEGRAM_CHAT_ID_TEST)
        self.bot = telegram.Bot(self.token)
        
    async def send_message(self, message: str, test: bool = True) -> bool:
        """텔레그램으로 대화방에 메시지를 전송합니다."""
        try:
            target_chat_id = self.test_chat_id if test else self.chat_id
            await self.bot.send_message(
                chat_id=target_chat_id,
                text=message,
                parse_mode='HTML'
            )
            return True
        except Exception as e:
            print(f"텔레그램 메시지 전송 중 오류 발생: {e}")
            return False

    async def get_updates(self):
        """봇의 최근 업데이트를 가져옵니다."""
        try:
            updates = await self.bot.get_updates()
            print("\n=== 봇 업데이트 정보 ===")
            for update in updates:
                if update.message:
                    print(f"메시지 ID: {update.message.message_id}")
                    print(f"채팅 ID: {update.message.chat.id}")
                    print(f"채팅 타입: {update.message.chat.type}")
                    print(f"메시지 내용: {update.message.text}")
                    print("-------------------")
            return updates
        except Exception as e:
            print(f"업데이트 정보 가져오기 실패: {e}")
            return None

    async def send_email_summary(self, email_details: dict, summary: str, test: bool = True) -> bool:
        # <b>발신자:</b> {email_details.get('from', 'N/A')}
        """이메일 요약본을 텔레그램으로 전송합니다."""
        message = f"""
        📧 <b>새로운 이메일 요약</b>

        <b>제목:</b> {email_details.get('subject', 'N/A')}
        <b>수신일:</b> {email_details.get('date', 'N/A')}
        <b>내용:</b>
        {summary}
        """
        return await self.send_message(message, test=test)

    async def send_fund_alert(self, formatted_message: str, test: bool = True) -> bool:
        """자금내역 알람을 텔레그램으로 전송합니다."""
        return await self.send_message(formatted_message, test=test) 