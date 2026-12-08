import os
from dotenv import load_dotenv
from openai import OpenAI, APIStatusError

load_dotenv()
client = OpenAI(
    api_key=os.environ["GEMINI_API_KEY"],
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

try:
    resp = client.chat.completions.create(
        model=os.environ["CHAT_MODEL"],
        messages=[{"role": "user", "content": "你是顏控嗎"}],
    )
    print(resp.choices[0].message.content)
except APIStatusError as e:
    print("狀態碼：", e.status_code)
    print("伺服器回應：", e.response.text)