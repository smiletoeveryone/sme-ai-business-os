# 架構 / ADR
```mermaid
flowchart TD
  LINE[LINE Bot] --> API[FastAPI]
  API --> AUTH[身份與租戶權限]
  AUTH --> AGENT[AI Agent / typed registry]
  AUTH --> REPORT[Reporting]
  AGENT --> REPORT
  REPORT --> I[進銷存]
  REPORT --> F[財務]
  REPORT --> S[業務績效]
  REPORT --> H[人資]
  REPORT --> P[專案]
  REPORT --> C[客服]
  I & F & S & H & P & C --> DB[(PostgreSQL)]
```
## ADR-001：模組化單體
接受：單一部署與交易資料庫，六個 bounded contexts 獨立，Reporting 單向依賴。Import Linter 驗證各領域不相互依賴。資料表採共用技術基礎層，租戶與領域欄位分割；後續可為成熟領域拆出專用 repository。
## ADR-002：API 與資料一致性
採 FastAPI + OpenAPI、SQLAlchemy + Alembic。庫存不可為負，資料庫列鎖與原子交易維護餘量；採購、銷售與調整為同一 aggregate。週報採半開區間，財務以整數表示最小貨幣單位，其他領域為指標紀錄之加總。
## ADR-003：AI Agent 與授權
模型不持有資料庫、token 或租戶選擇權。輸出通過工具名 allowlist、嚴格參數 schema；每次執行按可信身份驗證 scope，資料查詢必含租戶。拒絕與成功均記 audit；記錄不含模型提示或憑證。Ollama 與 vLLM 是可配置 HTTP adapter。
## ADR-004：LINE 身份
Webhook 使用原始 body 的 HMAC-SHA256 驗證；只允許私聊文字訊息。綁定碼具密碼學隨機性、雜湊、有效期限、單次使用，LINE ID 唯一。事件 ID 去重；目前先記去重再回覆，若回覆網路失敗不會自動重試，正式環境需 transactional outbox。
## ADR-005：TDD 與發行
pytest 驗證 API、租戶隔離與安全；Hypothesis 驗證庫存不變量；Import Linter 驗證架構；CI 啟動 PostgreSQL 並執行 migration。採 Apache-2.0，方便企業使用且含專利授權條款。
