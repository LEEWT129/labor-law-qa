# 勞基法問答助手

輸入勞動基準法相關問題，AI 會依據法條回答並標註條號，方便查證原文。

> ⚠️ 開發中。本專案僅供學習與參考，不構成法律意見。

## 目前進度

- [x] 階段 0：環境建置與 Gemini API 串接
- [ ] 階段 1–2：取得勞基法條文，完成最陽春版問答
- [ ] 階段 3–4：法條切塊、Embedding 檢索（RAG）
- [ ] 階段 5：建立測試集與評測
- [ ] 階段 6–7：FastAPI 後端與 Vue 前端
- [ ] 階段 8–9：PostgreSQL + pgvector、部署上線

## 技術

- Python 3.13、uv
- Gemini API（透過 OpenAI 相容介面）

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
5. 執行：
   ```bash
   uv run hello.py
   ```