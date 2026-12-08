# Production V2 gap analysis
Baseline: a95e69bc22b4ecc6179226f1218d5626c2c0c996. Static review; tests not executed.

| Capability | Observed baseline | Target / acceptance |
|---|---|---|
| DDD | inventory movement rule; Pydantic domain model; application imports ORM | Pure domain objects, repository ports, aggregate tests |
| Trade | inventory movements, purchase/sale types | Single trade context with orders, procurement, reservations, shipment and idempotency |
| Other domains | finance, sales, HR, projects, support entry endpoints | Independent ownership and application contracts |
| Reporting | tenant-filtered weekly aggregation loads all matching JSON rows | SQL aggregates, indexed queries, KPI definitions, provenance and freshness |
| API | FastAPI routes and OpenAPI | Versioned contracts, schema and contract tests |
| Identity | hashed bearer token and scopes | OIDC, lifecycle, RBAC/ABAC, tenant isolation |
| Gateway | agent ask endpoint and static registry | Unified governed entry and authorized dynamic registry |
| AI | two typed report tools, Ollama/vLLM | Bounded orchestration, evidence validation, abstention, model policy |
| Governance | basic audit and scope checks | DLP, egress policy, approval, retention, tamper-resistant audit |
| FinOps | no visible metering or budgets | Atomic reservation, reconciliation, limits and usage ledger |
| Knowledge | no knowledge modules in tree | Department spaces, ingestion, ACL-first hybrid retrieval, versioning |
| Data governance | shared Entry table and JSON payloads | Ownership, catalog, quality checks, lineage and metric registry |
| LINE | signed webhook, linking and event ID deduplication | Durable inbox, safe external response, retry, unlink |
| Tests | pytest/Hypothesis; most system tests use SQLite; DB smoke test | PostgreSQL concurrency/RLS, contract, adversarial and load tests |
| Deployment | Compose, Dockerfile, CI | Readiness, secrets, backup/restore, SBOM and observability |

No claim of billion-row capacity; benchmark representative data and define SLA before selecting OLAP. Preserve existing API contracts or version breaking changes.
