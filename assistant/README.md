# AVI08 Enterprise AI Assistant Platform

Enterprise-grade modular cognitive assistant platform with multi-agent orchestration, secure skill execution, governance controls, observability, and deployment paths for API/CLI and Windows desktop shell.

## Enterprise Features Implemented

- Versioned REST API (`/api/v1/*`) with structured errors, request-id correlation, rate limits, and admin diagnostics.
- Real JWT/OIDC validation via JWKS (with opt-in insecure dev token mode for local smoke tests).
- RBAC + ABAC authorization and policy-as-code (`policies.json`).
- Immutable audit logging with hash chaining (`audit.log`).
- Hardened sandbox controls: policy checks, egress allowlist, CPU/memory limits, execution timeout.
- Skill package verification with semantic version enforcement and signature validation.
- Semantic skill discovery and economy-based selection.
- Strategic plan history persistence + telemetry snapshots.
- Persistent episodic/strategic memory backends (SQLite default, PostgreSQL support).
- Production-oriented vector memory (pgvector) and graph memory (Neo4j) with local fallbacks.
- Multi-tenant access context and quota/rate-limiting primitives.
- Secrets providers: Env, Hashicorp Vault, AWS KMS.
- Pytest suite with unit/integration/e2e/contract/load/chaos layers.
- CI pipeline for test execution and enforced coverage gate (>=80%).
- Windows desktop shell with signing-ready installer config and autoupdate hooks.

## Linux Quickstart (Ubuntu)

```bash
./scripts/install_ubuntu.sh
source .venv/bin/activate
python main.py --query "send an email update"
```

## Linux Production Readiness Check

```bash
./scripts/linux_doctor.sh
```

This verifies dependency health, test suite + coverage gate, bytecode compilation, and runtime query.

## Run Modes

```bash
python main.py                   # interactive CLI
python main.py --query "..."    # one-shot
python main.py --mode api        # REST API
```

## API Authentication Model

### Production
Use OIDC/JWT RS256 tokens validated against JWKS.

Environment:

- `OIDC_ISSUER=https://issuer.example.com`
- `OIDC_AUDIENCE=avi08-assistant`
- `OIDC_JWKS_URL=https://issuer.example.com/.well-known/jwks.json` (optional if derivable)

### Local development fallback
Set `ALLOW_INSECURE_DEV_AUTH=true` and pass bearer tokens as:

```text
Bearer <sub>|<tenant>|<role1,role2>
```


## Real skill backends

- `web_search`: performs live DuckDuckGo HTML search (`requests`) with ranked results.
- `email`: sends real SMTP email when `EMAIL_DRY_RUN=false`; defaults to safe dry-run.
- `pdf_reader`: extracts real text/metadata using `pypdf`.
- `voice`: integrates Deepgram STT and Google TTS APIs when keys are configured.

Environment for email skill:
- `EMAIL_DRY_RUN=true|false`
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM`, `SMTP_TLS`

## Memory and Data Backends

- Episodic/strategic memory: `MEMORY_DATABASE_URL` (`sqlite:///...` or `postgresql://...`)
- Vector memory: `VECTOR_DATABASE_URL` (`sqlite:///...` or `postgresql://...` with pgvector)
- Graph memory: set `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`

## Secrets Providers

Set `SECRETS_PROVIDER`:

- `env`
- `vault` (needs `VAULT_ADDR`, `VAULT_TOKEN`, `VAULT_MOUNT`)
- `aws_kms` (needs `AWS_REGION`, `AWS_KMS_KEY_ID`)

## Testing

```bash
pytest
```

Coverage gate is enforced at **80%** in CI.

## Linux systemd deployment

A production unit template is available at:

- `deploy/systemd/avi08-assistant.service`

Install with:

```bash
sudo cp deploy/systemd/avi08-assistant.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now avi08-assistant
```

## Enterprise Deployment Notes

- Use managed PostgreSQL + pgvector and Neo4j clusters with backups/replication.
- Export telemetry to enterprise monitoring stack through adapters.
- Follow runbook at `docs/runbooks/incident-response.md`.

## Windows Desktop

See `desktop/windows/README.md` for packaging/signing/update strategy.
