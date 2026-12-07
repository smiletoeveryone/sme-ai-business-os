# SME AI Business OS
以 DDD 為核心、API 為邊界、TDD 為品質保障、AI Agent 為協調層、LINE Bot 為自然語言入口。Apache-2.0 授權。

## 快速啟動（PostgreSQL）
需求：Docker Compose、Git。
```sh
cp .env.example .env
# 修改 .env 的 PostgreSQL 密碼與 DATABASE_URL，使兩者一致
docker compose up --build -d
docker compose exec api python -m sme.seed
```
示範會印出隨機 Bearer token，只需執行一次，請勿將 token 貼到公開場所。開啟 http://localhost:8000/docs，使用 Authorize 輸入 token。範例資料日期為執行 seed 當日；週報範圍為 start 起始日（含）至第七日結束（不含）。

## 不使用 Docker 的本機開發
需求 Python 3.11+、uv。
```sh
uv sync --locked
uv run alembic upgrade head
uv run python -m sme.seed
uv run uvicorn sme.api:app
uv run pytest
uv run lint-imports
```
預設 SQLite 僅供開發及測試；正式與多人環境使用 PostgreSQL。若選 Docker 模式的 .env，請勿直接混用本機模式。

## API
| API | 用途 |
|---|---|
| POST /v1/inventory/movements?day=YYYY-MM-DD | 採購、銷售與庫存調整（同一領域） |
| POST /v1/{finance,sales,hr,projects,support}/entries?day=YYYY-MM-DD | 紀錄日期及該領域資料 |
| GET /v1/reports/weekly/{domain}?start=YYYY-MM-DD | 領域週報 |
| GET /v1/reports/weekly?start=YYYY-MM-DD | 按權限聚合週報 |
| POST /v1/agent/ask | 自然語言查詢（需要模型） |
| POST /v1/line/link-code | 取得五分鐘一次性綁定碼 |
| POST /webhooks/line | LINE 簽章驗證與訊息處理 |

```sh
curl -H "Authorization: Bearer $TOKEN" 'http://localhost:8000/v1/reports/weekly?start=2026-12-07'
```
## AI 與 LINE
將 LLM_PROVIDER 設為 ollama 或 vllm，並設定 LLM_URL、LLM_MODEL（vLLM 使用支援 chat completions 的模型）。模型只選擇已註冊、經 Pydantic 驗證的唯讀工具，結果以 JSON 回傳，不會執行任意 SQL 或代碼。可詢問「12 月 7 日開始的財務週報」或「幫我整理本週企業週報」。模型回應不符合 schema 時查詢失敗，不放寬權限。

LINE Developers 建立 Messaging API channel，設定 LINE_CHANNEL_SECRET、LINE_CHANNEL_ACCESS_TOKEN，部署 HTTPS 反向代理後將 webhook URL 指到 /webhooks/line。透過已授權 API 取得綁定碼，在 Bot 私聊中傳送「綁定 <code>」。綁定後才能查詢；群組訊息一律忽略。勿在群組分享代碼。

## 設計與限制
參見 [架構及 ADR](docs/architecture.md)。目前是可執行的開源 MVP，而非完整 ERP：財務等五個領域記錄週報指標，非總帳、薪資、CRM 等完整業務流程。固定金額以最小貨幣單位整數儲存；每租戶應使用同一幣別。正式上線前須加入帳戶管理與撤銷、限流、外部備份、金鑰輪替、事件可靠投遞及資料保留政策。LINE 與實際模型需要使用者提供服務憑證；不隨專案提交。

## 貢獻與安全
請以功能分支、pytest、Hypothesis 與 import-linter 提交 PR。不要提交 .env、API token 或真實企業資料；安全問題請私下通知維護者。授權採 [Apache-2.0](LICENSE)。
