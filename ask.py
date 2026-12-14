import sys
from rag import search, answer

if len(sys.argv) < 2:
    print('請在指令後面加上問題，例如：uv run ask.py "加班費怎麼算"')
    sys.exit()
question = sys.argv[1]

hits = search(question)
print("=== 檢索到的法條 ===")
for article, score in hits:
    preview = article["content"].replace("\n", " ")[:30]
    print(f"{score:.3f}  {article['article']}  {preview}…")

text, usage = answer(question, hits)
print("\n=== 回答 ===")
print(text)
print("\n--- token 用量 ---")
print(f"輸入：{usage.prompt_tokens}　輸出：{usage.completion_tokens}")