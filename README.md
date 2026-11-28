
# Threadco-ai

## Scope

- **My copilot helps:** customers of a fictional clothing store called _Thread & Co._  
- **With questions about:** returns, shipping, payment, sizing, and order status  
- **It answers using:** 5 policy documents I wrote myself  
- **It will NOT:** process payments, recommend outfits, or answer questions outside store policies

## Repo structure

/
├── ingestion/        # loaders, chunkers, indexers
├── retrieval/        # hybrid search, reranker, query rewrite
├── agents/           # supervisor, policy, data, action agents
├── mcp_servers/      # ticketing/, database/, calendar/
├── hitl/             # risk policy, approval queue, resume logic
├── guardrails/       # injection defense, PII, RBAC
├── evals/            # datasets, metrics, judges, CI runner
├── observability/    # tracing, cost tracking
├── api/              # FastAPI app
├── web/              # chat + approval UI
├── infra/            # Docker, Terraform, GitHub Actions
└── docs/             # architecture diagram, ADRs, eval report
