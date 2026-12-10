import sys
import json
import numpy as np
from llm import client, CHAT_MODEL, EMBED_MODEL

# 讀取法條和向量（兩者的順序是一一對應的）
with open("data/articles.json", encoding="utf-8") as f:
    articles = json.load(f)
vectors = np.load("data/vectors.npy")


def search(question, k=5):
    """找出和問題最相關的 k 條法條"""
    resp = client.embeddings.create(model=EMBED_MODEL, input=[question])
    q = np.array(resp.data[0].embedding)

    # 餘弦相似度：數值越接近 1，代表意思越接近
    scores = vectors @ q / (np.linalg.norm(vectors, axis=1) * np.linalg.norm(q))

    top = np.argsort(scores)[::-1][:k]
    return [(articles[i], float(scores[i])) for i in top]


if len(sys.argv) < 2:
    print('請在指令後面加上問題，例如：uv run ask.py "加班費怎麼算"')
    sys.exit()
question = sys.argv[1]

# 1. 檢索
hits = search(question)
print("=== 檢索到的法條 ===")
for article, score in hits:
    preview = article['content'].replace("\n", " ")[:30]
    print(f"{score:.3f}  {article['article']}  {preview}…")

# 2. 只把這 5 條組成參考資料
context = "\n\n".join(f"{a['article']}\n{a['content']}" for a, _ in hits)

system_prompt = f"""你是台灣勞動基準法的問答助理。

規則：
1. 只能根據下方 <條文> 中的內容回答，不要使用你自己的知識。
2. 每個重點後面都要用括號標註依據的條號，例如（第24條）。
3. 如果條文中沒有直接規定，請先說明「勞動基準法沒有直接規定」，
   再列出可能相關的條文並簡要說明，最後提醒使用者實際情況
   應諮詢勞動主管機關或專業人士。不要自行推測條文沒有寫的內容。
4. 用繁體中文、清楚易懂的方式回答。

<條文>
{context}
</條文>"""

# 3. 生成回答
resp = client.chat.completions.create(
    model=CHAT_MODEL,
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": question},
    ],
)

print("\n=== 回答 ===")
print(resp.choices[0].message.content)
print("\n--- token 用量 ---")
print(f"輸入：{resp.usage.prompt_tokens}　輸出：{resp.usage.completion_tokens}")