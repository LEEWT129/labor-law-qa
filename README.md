# 勞基法問答助手

輸入勞動基準法相關問題，AI 會依據法條回答並標註條號，方便查證原文。

> ⚠️ 開發中。本專案僅供學習與參考，不構成法律意見。

## 目前進度

- [x] 階段 0：環境建置與 Gemini API 串接
- [x] 階段 1：取得勞基法條文（共 98 條，已排除刪除條文）
- [x] 階段 2：完成初版問答（整部勞基法直接放進 prompt）
- [ ] 階段 3–4：法條切塊、Embedding 檢索（RAG）
- [ ] 階段 5：建立測試集與評測
- [ ] 階段 6–7：FastAPI 後端與 Vue 前端
- [ ] 階段 8–9：PostgreSQL + pgvector、部署上線

## 技術

- Python 3.13、uv
- Gemini API（透過 OpenAI 相容介面）

## 資料來源

條文取自[全國法規資料庫開放資料](https://data.gov.tw/dataset/18289)（`FalV.xml`）。
原始檔太大，不放進 repo；處理後的結果放在 `data/`：

| 檔案 | 內容 | 用途 |
|---|---|---|
| `data/articles.json` | 每條一筆，含條號、章節、條文內容 | 之後做 RAG 檢索 |
| `data/labor_law.txt` | 全部條文的純文字 | 初版問答直接放進 prompt |

`explore.py` 是查看原始 XML 結構用的探索腳本。

## 目前作法

初版（`ask_simple.py`）把整部勞基法（98 條）全部放進 system prompt，請模型只根據條文回答並標註條號；條文中沒有規定時，會回答「勞動基準法中沒有相關規定」。

限制：每次提問都會送出全部條文（實測輸入約 12,000 個 token），用量大，而且之後很難再加入其他法規。階段 3–4 會改成先檢索相關條文、只送出需要的部分（RAG）。

## 本機執行

1. 安裝 [uv](https://docs.astral.sh/uv/)
2. 複製專案並安裝套件：
   ```bash
   git clone https://github.com/你的帳號/labor-law-qa.git
   cd labor-law-qa
   uv sync
   ```
3. 到 [Google AI Studio](https://aistudio.google.com) 申請 API key
4. 複製設定範本並填入 key：
   ```bash
   cp .env.example .env
   ```
5. 執行（在指令後面直接加上問題）：
   ```bash
   uv run ask_simple.py "加班費怎麼算"
   ```
   AI 只會根據勞基法條文回答，並標註條號，例如（第24條）。

### 重新產生條文資料（選用）

repo 裡已附處理好的資料，想更新到最新版本再做：

1. 從上面的連結下載 `FalV.xml`，放到 `data/`
2. 執行：
   ```bash
   uv run extract_labor_law.py
   ```