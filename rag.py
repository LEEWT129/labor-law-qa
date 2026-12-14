import json
import numpy as np
from llm import client, CHAT_MODEL, EMBED_MODEL

with open("data/articles.json", encoding="utf-8") as f:
    articles = json.load(f)
vectors = np.load("data/vectors.npy")

SYSTEM_PROMPT = """你是台灣勞動基準法的問答助理。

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


def search(question, k=5):
    """找出和問題最相關的 k 條法條，回傳 [(法條, 分數), ...]"""
    resp = client.embeddings.create(model=EMBED_MODEL, input=[question])
    q = np.array(resp.data[0].embedding)
    scores = vectors @ q / (np.linalg.norm(vectors, axis=1) * np.linalg.norm(q))
    top = np.argsort(scores)[::-1][:k]
    return [(articles[i], float(scores[i])) for i in top]


def answer(question, hits):
    """根據檢索到的法條產生回答，回傳 (回答文字, token 用量)"""
    context = "\n\n".join(f"{a['article']}\n{a['content']}" for a, _ in hits)
    resp = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT.format(context=context)},
            {"role": "user", "content": question},
        ],
    )
    return resp.choices[0].message.content, resp.usage