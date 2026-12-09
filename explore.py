import xml.etree.ElementTree as ET

root = ET.parse("data/FalV.xml").getroot()

# 找出法規名稱是「勞動基準法」的那一筆
law = None
for item in root:
    if item.findtext("法規名稱") == "勞動基準法":
        law = item
        break

print("找到：", law.findtext("法規名稱"))
print("最新異動日期：", law.findtext("最新異動日期"))

# 列出這部法規底下有哪些節點
print("\n第一層節點：")
for child in law:
    print(" ", child.tag)

# 印出條文區塊的前 5 個節點，看結構長什麼樣子
content = law.find("法規內容")
if content is not None:
    print("\n法規內容的前 5 個節點：")
    for node in list(content)[:5]:
        print(f"  <{node.tag}> {node.attrib}")
        for sub in node:
            print(f"      {sub.tag}: {(sub.text or '').strip()[:40]}")
        if len(node) == 0:
            print(f"      文字: {(node.text or '').strip()[:40]}")