# 勞基法問答助手

輸入勞動基準法相關問題，AI 會依據法條回答並標註條號，方便查證原文。

> ⚠️ 開發中。本專案僅供學習與參考，不構成法律意見。

## 目前進度

- [x] 階段 0：環境建置與 Gemini API 串接
- [x] 階段 1：取得勞基法條文（共 98 條，已排除刪除條文）
- [x] 階段 2：完成初版問答（整部勞基法直接放進 prompt）
- [x] 階段 3–4：Embedding 檢索（RAG），以「一條法條」為一塊
- [ ] 階段 5：建立測試集與評測（檢索評測已完成，回答品質評測待做）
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
| `data/articles.json` | 每條一筆，含條號、章節、條文內容 | RAG 檢索的法條來源 |
| `data/labor_law.txt` | 全部條文的純文字 | 初版問答直接放進 prompt |
| `data/vectors.npy` | 每條法條的 embedding 向量（98 × 3072），順序與 `articles.json` 相同 | RAG 檢索 |
| `data/eval.json` | 22 題測試問題，每題標註應該找到的條號 | 檢索評測 |

`explore.py` 是查看原始 XML 結構用的探索腳本。

## 目前作法

### 初版（`ask_simple.py`）

把整部勞基法（98 條）全部放進 system prompt，請模型只根據條文回答並標註條號。

限制：每次提問都會送出全部條文（實測輸入約 12,000 個 token），用量大，而且之後很難再加入其他法規。

### RAG 版（`ask.py`）

1. `build_index.py` 事先把每條法條（含章名、條號）轉成 embedding 向量，存到 `data/vectors.npy`
2. 提問時把問題也轉成向量，用餘弦相似度找出最相關的 5 條
3. 只把這 5 條放進 prompt 讓模型回答，並印出檢索到的條文和分數，方便檢查有沒有找對

同一個問題（「加班費怎麼算」）實測輸入約 900 個 token，初版約 12,000，減少超過 90%。

條文中沒有直接規定時，會列出可能相關的條文，並提醒使用者諮詢勞動主管機關或專業人士。

程式結構：

| 檔案 | 負責 |
|---|---|
| `llm.py` | API 設定（client、模型名稱），`rag.py` 和 `build_index.py` 共用 |
| `rag.py` | 核心邏輯：`search()` 檢索相關法條、`answer()` 根據法條產生回答 |
| `ask.py` | 命令列介面，呼叫 `rag.py` 並印出結果 |

檢索和回答的邏輯獨立成 `rag.py`，之後的評測（階段 5）和 FastAPI 後端（階段 6）都可以直接重用。

## 評測

### 檢索評測（`eval_retrieval.py`）

用 22 題常見問題（`data/eval.json`）檢查 `search()` 有沒有找到正確的法條：

- 20 題有明確對應條文：標註應該找到的條號，計算指標
- 2 題勞基法沒有直接規定（例如「公司規定尾牙一定要參加，合法嗎」）：不計分，只記錄最高相似度，觀察系統面對無解問題的表現

| 指標 | 說明 | 結果 |
|---|---|---|
| Recall@5 | 正確條文有出現在前 5 名的比例 | 20/20 = 100% |
| MRR | 正確條文排名的倒數平均，越接近 1 代表排得越前面 | 0.885 |

觀察：

- 16 題的正確條文排第 1，3 題排第 2；最弱的是「老闆可以叫我連上12天班嗎」，第 36 條只排第 5，可能是口語問法和條文用語（「例假」、「休息日」）差距較大
- 無解問題的最高分約 0.67，有解問題的最高分都在 0.72 以上，兩者差距不大，還不足以單靠分數門檻判斷「沒有相關規定」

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
   uv run ask.py "加班費怎麼算"
   ```
   會先列出檢索到的法條和相似度分數，再顯示 AI 的回答（標註條號，例如（第24條））。
   想比較初版，可以執行 `uv run ask_simple.py "加班費怎麼算"`。

### 重新產生條文資料（選用）

repo 裡已附處理好的資料，想更新到最新版本再做：

1. 從上面的連結下載 `FalV.xml`，放到 `data/`
2. 執行：
   ```bash
   uv run extract_labor_law.py
   ```
3. 條文更新後要重建向量：
   ```bash
   uv run build_index.py
   ```

### 執行評測

```bash
uv run eval_retrieval.py
```