# Masar Lifecycle

**People, connected. Powered by Masar Chat.**

**[Try the interactive web demo](https://meshalqh6.github.io/masar-lifecycle/)**

Explore sample employees, onboard a fictional Latifa, try guided chat prompts and inspect the activity log. The web demo uses fictional data, scripted responses and simulated email. It does not connect to the local application's database, AI model or Gmail, and it does not send messages.

A local AI agent project developed by our team, led by **Meshal Alqahtani**, as part of **SDAIA Academy's Building AI Agents program**. Masar helps manage the employee lifecycle through a tool-using HR assistant, contract review, onboarding workflows, compliance reminders and auditable actions.

Built with React + TypeScript, FastAPI, PostgreSQL 17 in Docker, and local Qwen through Ollama. This is an independent educational project; the program acknowledgment does not imply official endorsement or production certification.

## Acknowledgments

Thank you to our instructor, **Latira Alabdulmuhsin**, for her instruction during SDAIA Academy's **Building AI Agents** program.

## Project team

| Team member | Role |
| --- | --- |
| Meshal Alqahtani | Project Lead |
| Mohammed Bafarat | AI Engineer |
| Ahmed Balamsh | AI Engineer |
| Nasser Alsheikh | Quality & Evaluation |
| Ammar Alahmadi | Quality & Evaluation |

## Agent design

Masar Chat uses **one primary AI agent with 19 registered tools**. Python workflow modules handle onboarding, policy checks, notifications and scheduling. These modules are not independent autonomous LLM agents. Tool inputs and user permissions are checked on the server, and results are persisted for review. See [architecture](docs/ARCHITECTURE.md) and [security](docs/SECURITY.md).

## Public repository scope

This repository contains application source, documentation and explicitly synthetic demonstration fixtures. Local `.env` files, credentials, uploads, database backups, runtime state and generated local reports are excluded. Setup generates fresh local secrets. Use fictional data for demonstrations, and keep email in the default local sandbox unless external sending is explicitly authorized.

The GitHub Pages demo is a separate browser-only preview. The full application is designed for local use; review the documented security limitations before any remote deployment of its backend.

## Quick start on Windows

Install Python 3.10+, Node.js 22+, Docker Desktop (WSL2 Linux containers), and Ollama. Docker Desktop must be running. See [Docker’s Windows installation guide](https://docs.docker.com/desktop/setup/install/windows-install/). Install `qwen3.5:4b` in host Ollama before using chat, or configure another compatible installed Qwen tag. Project setup never downloads a model automatically.

From this project directory:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/setup.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1
```

Open [the application](http://127.0.0.1:5273). Sign in as `admin` using `ADMIN_PASSWORD` from the generated, ignored `.env`. Do not share or commit that file. API documentation: [FastAPI OpenAPI](http://127.0.0.1:8100/docs). Local inbox: [Mailpit](http://127.0.0.1:8125).

Setup generates strong database/test/auth/admin secrets, starts PostgreSQL and Mailpit, installs dependencies, applies Alembic migrations, and seeds 12 synthetic employees. Repeating it preserves existing configuration and deduplicates seed records. `requirements.lock.txt` and `package-lock.json` capture the tested environment. Default ports: PostgreSQL 55532, isolated test PostgreSQL 55533, SMTP 1125, inbox 8125, API 8100, frontend 5273. Port conflicts produce an error; configure `.env` and matching DATABASE_URL if a database port changes.

## What works

* Database-backed employee creation, lookup, search, editing and soft archive APIs, with directory and profile UI. CSV/XLSX roster imports preview rows and validate dates before creating records.
* One-contract PDF/CSV/XLSX intake, source-byte persistence and SHA256 deduplication, structured extraction, missing/contradictory/date validation, review form, and source downloads.
* Onboarding creates a durable employee and contract, five HR/IT request tasks, an approved welcome email, verified workflow steps and audit records. IT requests are explicitly simulated; human HR tasks remain pending after automation completes.
* Contract, Iqama and work-permit deadline calculations include expired records and inclusive upcoming windows. Saudi nationality and profession ratios use tested workforce calculation rules.
* Masar Chat has a dedicated three-column chat workspace, English/Arabic message direction, Markdown, attachment upload, persistent conversations, streamed final text, tool trace, copy, retry and model status. Native Qwen tool calls pass strict schemas and database permissions.
* Approved templates, recipient allowlist, persistent notification jobs, SMTP receipts, failure handling and duplicate suppression. Sandbox mode restricts SMTP to loopback:1125 and `.test` recipients.
* Audited scheduler checks run while the backend runs; job state survives restarts. Interrupted sends require review. Analytics display actual database counts and latency, with unmeasured impact values left blank.

## Configuration

`.env.example` documents all keys. Setup creates `.env` only if absent; it never imports external application settings or employees. Change `OLLAMA_MODEL` to an installed local Qwen tag from `ollama list`. Health verifies the exact tag. Ollama runs on Windows, not in a GPU Docker container. Context is capped at 8192 tokens and one request loop is bounded. `OLLAMA_KEEP_ALIVE` defaults to `30m` to avoid reloading the model between nearby requests; set it to `5m` to release host GPU memory sooner. Credentials stay server-side.

Chat streams content directly from each model turn, including tool-capable turns, without generating a second copy of the answer. Tool calls are accumulated until the model stream completes successfully, then validated and executed through the existing permissions and audit flow. Interrupted or truncated streams fail without executing pending tools. Topic classification still runs for requests that need it, and contract PDF extraction remains a separate model operation.

External SMTP requires `SMTP_MODE=real`, explicit `REAL_EMAIL_AUTHORIZED=true`, a configured username/password, STARTTLS-compatible server, and an exact approved recipient list. Keep the default sandbox until independently authorized. Revoke template approval or recipients to block future sends. SMTP acceptance does not prove inbox delivery.

## Run components separately

```powershell
docker compose up -d --wait postgres mailpit
cd backend
..\.venv\Scripts\python.exe -m alembic upgrade head
..\.venv\Scripts\python.exe -m app.seed
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8100
# In another PowerShell, from frontend:
npm.cmd ci
npm.cmd run dev
```

No SQLite, Redis or Kubernetes is used. Development services bind to loopback. Production deployment, cloud identity, secret vaults and real HR integrations require a separate deployment review.

## Database operations

```powershell
docker compose ps                                      # health
docker compose stop postgres                           # preserve data
docker compose up -d --wait postgres                    # start
# From backend:
..\.venv\Scripts\python.exe -m alembic current          # migration version
..\.venv\Scripts\python.exe -m alembic upgrade head
..\.venv\Scripts\python.exe -m alembic check
# From project root:
powershell -File scripts/backup.ps1
.\.venv\Scripts\python.exe scripts/verify_persistence.py
# Optional explicit synthetic-only reset (deletes synthetic profiles):
.\.venv\Scripts\python.exe scripts/reset_synthetic.py --confirm RESET_SYNTHETIC
```

Never run `docker compose down -v`: it removes the persistent volume. Backups go under ignored `runtime/backups`. Reset preserves non-synthetic records, documents and audit events. An existing contract document whose synthetic profile was reset can be onboarded again; use a new conversation for a fresh agent request.

## Tests and demo

```powershell
powershell -File scripts/test.ps1 -Browser
# Real model + sandbox SMTP evaluation (creates synthetic demo records):
.\.venv\Scripts\python.exe scripts/live_smoke.py
```

Backend tests refuse to run unless the isolated URL names `masar_test`. The test container uses tmpfs; it never shares the development volume. Browser tests start a separate API on 8101 and frontend on 5280 against the test database. Edge must be installed. Deterministic backend tests mock Ollama and SMTP; live evaluation uses the installed Qwen and actual Mailpit. See [testing instructions](docs/TESTING.md) and the [demo walkthrough](docs/HACKATHON_DEMO.md). Local test reports and evaluation exports are excluded from the public repository.

## Stop

```powershell
powershell -File scripts/stop.ps1
# Also stop PostgreSQL/Mailpit, preserving volumes:
powershell -File scripts/stop.ps1 -StopDatabase
```

Managed processes are matched by PID and creation time. The local Python runner first receives a private shutdown marker and drains in-flight requests for a bounded period. Windows shutdown falls back to terminating the owned process tree if needed; durable job recovery protects interrupted operations. Do not stop during a model/tool run unless interruption is intended.

## Limits that matter

Text-based PDFs use Qwen; scanned PDFs need an external OCR step and are rejected clearly. Every PDF interpretation requires human review against its source. CSV/XLSX one-row contracts use deterministic field mapping rather than model inference. No private Qiwa API, legal Nitaqat certification, official contract approval, real IT provisioning or inbox-delivery guarantee is provided. SMTP cannot provide transactional exactly-once delivery: uncertain outcomes are held for review, never blindly resent. Multi-process deployment is not supported by the local startup recovery scheme. RBAC is implemented and tested; user/role provisioning currently requires administration through the database rather than a user-management UI. Human time savings and general extraction accuracy are not claimed without a measured baseline and representative labeled data.

See the [HR rules documentation](docs/HR_RULES.md) for deterministic date, deadline and workforce calculations.

## Email settings in the app

Open Settings → Email settings. Change Alert recipient email to route future contract, Iqama and work-permit reminders to one HR inbox. Leave it blank to use employee emails. Welcome emails still use the employee address. Save email settings commits the configuration to PostgreSQL and applies it immediately; it does not send mail or change existing job recipients.

The same form configures SMTP host, STARTTLS port (usually 587), sender email, username, password, alert window and additional approved addresses. Sandbox remains the default and accepts only .test recipients on localhost:1125. Real SMTP requires an explicit authorization checkbox, username and app password; provider credentials must be entered by you. Choosing Disabled stores configuration without enabling sends. Blank password retains the existing secret; Remove stored password clears it when delivery policy permits. Existing credentials and recipient lists are not imported.

SMTP passwords are encrypted in PostgreSQL with Fernet and a key derived from the generated AUTH_SECRET. Preserve that local secret with backups; after rotating it, re-enter the SMTP password in the form. The API never returns the saved password. UI settings override initial SMTP environment defaults after the first save. Database and Ollama configuration remain in .env.


## Journey workspace

Open http://127.0.0.1:5273/journeys. Upload one authorized contract, enter the objective and optionally select an activated company policy. The app executes the authorized onboarding preparation, shows its persisted plan/evidence and routes blockers to Exceptions. Review source facts to save and resume in one action. Tasks provides a paginated internal HR board; simulated IT requests are visibly separate and cannot be marked as real provisioning.

Company policies supports pasted or uploaded TXT source and checks with exact supporting quotations. Load fictional sample produces a draft only. Save a new version when policies change; an authorized administrator must activate each version before use. This is scoped company-field validation, not legal advice or comprehensive clause interpretation. Policy exceptions require a reason and remain auditable.

A verified journey can record an actual manual baseline using a stopwatch or measured seconds, action count and notes. The comparison clearly labels workflow-only timing; it excludes chat planning and remaining human work. The primary demo intentionally has no fabricated manual baseline.

Settings > Email settings > Test saved connection verifies the saved connection/authentication without sending. The real Qwen demo script `scripts/journey_smoke.py` requires `--real-email-to-approved-alert` before a real SMTP run. It sends one synthetic welcome to the configured approved alert address, persists its source in ignored runtime state for deduplicated reruns, and writes sanitized evidence to docs/JOURNEY_LIVE_EVALUATION.json. SMTP acceptance is not inbox confirmation.


## Typography verification

Inter Variable is self-hosted through the pinned @fontsource-variable/inter package; no external font service is needed. Its OFL license is distributed in frontend/public/fonts/Inter-OFL.txt. With the local app running, execute `node scripts/verify-typography.mjs` from frontend to inspect every route, Journey tab, login, employee dialog and mobile layout. The read-only check writes docs/TYPOGRAPHY_REPORT.json and screenshots; it does not submit business forms or send email. Gradient backgrounds receive an additional rendered-background contrast check where conservative full-gradient bounds are inconclusive.
