import openai
from openai import AsyncOpenAI
from config.config import OPENAI_API_KEY, GPT_MODEL, MAX_TOKENS, TEMPERATURE

class GPTClient:
    def __init__(self):
        self.model = GPT_MODEL
        self.max_tokens = int(MAX_TOKENS)
        self.temperature = float(TEMPERATURE)
        self.client = self.get_client(OPENAI_API_KEY)
        
    def get_client(self, api_key: str):
        client = AsyncOpenAI(api_key=api_key)
        return client

    async def summarize_text(self, text):
        """텍스트를 요약합니다."""
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": """
                     당신은 이메일 내용을 간단명료하게 요약하는 금융 전문가입니다. 핵심 내용만 추출하여 요약하고 한글로 번역해서 전달해주세요.
                     증권사의 세일즈 안내 내용(세미나, 컨퍼런스 등)은 과감하게 생략하고, 펀드 운용역에 입장에서 도움이 되는 정보만 추출해해줘.
                     <요약> 같은 구분자없이 바로 내용만 출력해
                     """},
                    {"role": "user", "content": f"다음 이메일 내용을 요약/번역해:  \n\n{text}"}
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"텍스트 요약 중 오류 발생: {e}")
            return None 