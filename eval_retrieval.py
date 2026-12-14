import json
from rag import search

K = 5

with open("data/eval.json", encoding="utf-8") as f:
    cases = json.load(f)

hit_count = 0
reciprocal_rank_sum = 0
answerable = 0

for case in cases:
    question = case["question"]
    expected = case["expected"]
    hits = search(question, k=K)
    found = [article["article"] for article, _ in hits]
    top_score = hits[0][1]

    # 沒有直接規定的題目：只記錄最高分，不計分
    if not expected:
        print(f"⚪ {question}｜最高分 {top_score:.3f}（{found[0]}）")
        continue

    answerable += 1
    ranks = [found.index(e) + 1 for e in expected if e in found]
    success = len(ranks) == len(expected)

    if success:
        hit_count += 1
    if ranks:
        reciprocal_rank_sum += 1 / min(ranks)

    mark = "✅" if success else "❌"
    rank_text = ranks if ranks else "未找到"
    print(f"{mark} {question}｜預期 {expected}｜排名 {rank_text}｜最高分 {top_score:.3f}")
    if not success:
        print(f"     實際找到：{found}")

print("\n=== 結果 ===")
print(f"Recall@{K}：{hit_count}/{answerable} = {hit_count / answerable:.0%}")
print(f"MRR：{reciprocal_rank_sum / answerable:.3f}")