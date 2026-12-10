import json
import numpy as np
from llm import client, EMBED_MODEL

with open("data/articles.json", encoding="utf-8") as f:
    articles = json.load(f)

# 把章名、條號、內容組在一起，讓向量帶有更多上下文
texts = [f"{a['chapter']} {a['article']}\n{a['content']}" for a in articles]

vectors = []
BATCH_SIZE = 50
for i in range(0, len(texts), BATCH_SIZE):
    batch = texts[i : i + BATCH_SIZE]
    resp = client.embeddings.create(model=EMBED_MODEL, input=batch)
    vectors.extend(item.embedding for item in resp.data)
    print(f"已處理 {min(i + BATCH_SIZE, len(texts))} / {len(texts)} 條")

vectors = np.array(vectors)
np.save("data/vectors.npy", vectors)
print("完成！向量形狀：", vectors.shape)