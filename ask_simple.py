import os
import sys
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    api_key=os.environ["GEMINI_API_KEY"],
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

# 1. 讀取整部勞基法
with open("data/labor_law.txt", encoding="utf-8") as law_file:
    law_text = law_file.read()

# 2. 取得指令後面帶的問題
if len(sys.argv) < 2:
    print('請在指令後面加上問題，例如：uv run ask_simple.py "加班費怎麼算"')
    sys.exit()
question = sys.argv[1]

# 3. 給 AI 的規則和法條
system_prompt = f"""你是台灣勞動基準法的問答助理。

規則：
1. 只能根據下方 <條文> 中的內容回答，不要使用你自己的知識。
2. 每個重點後面都要用括號標註依據的條號，例如（第24條）。
3. 如果條文中沒有相關規定，就回答「勞動基準法中沒有相關規定」，不要自行推測。
4. 用繁體中文、清楚易懂的方式回答。

<條文>
{law_text}
</條文>"""


# 4. 送出問題
resp = client.chat.completions.create(
    model=os.environ["CHAT_MODEL"],
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": question},
    ],
)

# 5. 印出回答和 token 用量
print(resp.choices[0].message.content)
print("\n--- token 用量 ---")
print(f"輸入：{resp.usage.prompt_tokens}")
print(f"輸出：{resp.usage.completion_tokens}")
print(f"總計：{resp.usage.total_tokens}")