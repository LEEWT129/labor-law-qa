import json
import re
import xml.etree.ElementTree as ET

LAW_NAME = "勞動基準法"

root = ET.parse("data/FalV.xml").getroot()

# 1. 找出勞基法
law = next(item for item in root if item.findtext("法規名稱") == LAW_NAME)
updated = law.findtext("最新異動日期")

# 2. 依序走過法規內容，遇到章名就記下來，遇到條文就存起來
articles = []
chapter = ""
for node in law.find("法規內容"):
    if node.tag == "編章節":
        chapter = re.sub(r"\s+", "", node.text or "")   # 「第 一 章 總則」→「第一章總則」
    elif node.tag == "條文":
        number = re.sub(r"\s+", "", node.findtext("條號"))  # 「第 1 條」→「第1條」
        content = (node.findtext("條文內容") or "").strip()
        if "刪除" in content and len(content) < 10:   # 跳過已刪除的條文
            continue
        articles.append({
            "law": LAW_NAME,
            "article": number,
            "chapter": chapter,
            "content": content,
        })

# 3. 存成 JSON（之後做 RAG 用）
with open("data/articles.json", "w", encoding="utf-8") as f:
    json.dump(articles, f, ensure_ascii=False, indent=2)

# 4. 也存一份純文字（階段 2 的陽春版用）
with open("data/labor_law.txt", "w", encoding="utf-8") as f:
    for a in articles:
        f.write(f"{a['article']}\n{a['content']}\n\n")

print(f"{LAW_NAME}（最新異動日期：{updated}）")
print(f"共 {len(articles)} 條，已存到 data/articles.json 和 data/labor_law.txt")
print("\n前 2 筆：")
print(json.dumps(articles[:2], ensure_ascii=False, indent=2))