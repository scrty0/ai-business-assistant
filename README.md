# AI Business Assistant

> Production-ready Telegram bot with RAG, payments, CRM integration, and admin analytics — built on **aiogram 3**, **FastAPI**, and **LangChain**.

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![aiogram](https://img.shields.io/badge/aiogram-3.10-2CA5E0?logo=telegram&logoColor=white)](https://docs.aiogram.dev/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-336791?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Redis](https://img.shields.io/badge/Redis-7-DC382D?logo=redis&logoColor=white)](https://redis.io/)
[![Qdrant](https://img.shields.io/badge/Qdrant-latest-DC244C)](https://qdrant.tech/)
[![Docker](https://img.shields.io/badge/Docker-ready-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

A full-stack, containerized business assistant that answers questions from a private knowledge base, captures leads into CRM, accepts payments in Telegram Stars, generates PDF reports, and ships logs to Google Sheets — all orchestrated through clean async Python.

---

## Table of Contents

- [Highlights](#highlights)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Features](#features)
- [Project Structure](#project-structure)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Bot Commands](#bot-commands)
- [REST API](#rest-api)
- [A/B Testing Prompts](#ab-testing-prompts)
- [Roadmap](#roadmap)
- [Author](#author)

---

## Highlights

- **Asynchronous end-to-end** — SQLAlchemy 2.0 async, asyncpg, async Qdrant client, async Redis, httpx.
- **RAG pipeline** — sentence-transformers embeddings → Qdrant vector store → contextual LLM answers with caching.
- **A/B testing** of prompts and models, deterministic per-user, configurable in `config/ab_test.yaml`.
- **Role-based access control** — `user`, `manager`, `admin` roles bootstrapped from `ADMIN_IDS`.
- **Multi-service Docker Compose** — bot, FastAPI, ARQ worker, Postgres, Redis, Qdrant, Nginx, Certbot.
- **Production observability** — every dialog persisted with prompt version, model, latency, tokens, feedback (👍/👎).
- **Mock-friendly** — runs offline with `USE_MOCK_LLM=true` (no OpenRouter key required).

---

## Architecture

```
                          ┌────────────────────┐
                          │   Telegram Users   │
                          └─────────┬──────────┘
                                    │ HTTPS
                          ┌─────────▼──────────┐
                          │  Nginx + Certbot   │
                          └─────────┬──────────┘
                                    │
                          ┌─────────▼──────────┐
                          │   FastAPI (api)    │──── GET /metrics, POST /kb/import
                          └─────────┬──────────┘
                                    │
       ┌──────────────┐    ┌────────▼────────┐    ┌──────────────┐
       │  Postgres    │◄───┤  Bot (aiogram 3) ├───►│   Redis      │
       │   (data)     │    │   - handlers     │    │  (cache+arq) │
       └──────────────┘    │   - middlewares  │    └──────┬───────┘
                           │   - FSM          │           │
                           └────────┬─────────┘           │
                                    │                     │
                          ┌─────────▼──────────┐          │
                          │  ARQ Worker        │◄─────────┘
                          │  (cron: weekly)    │
                          └────────┬──────────┘
                                   │
                          ┌────────▼─────────┐    ┌─────────────────┐
                          │  Google Sheets   │    │  OpenRouter LLM │
                          │  (weekly report) │    │  (or Mock LLM)  │
                          └──────────────────┘    └─────────────────┘

   RAG layer:
   ┌──────────┐    ┌────────────────┐    ┌──────────┐
   │ Document │───►│ SentenceTrans- │───►│ Qdrant   │───► context
   │ Processor│    │ former embed   │    │ vector DB│
   └──────────┘    └────────────────┘    └──────────┘
```

---

## Tech Stack

| Layer            | Technology                                              |
|------------------|---------------------------------------------------------|
| Bot framework    | [aiogram 3.10](https://docs.aiogram.dev/) (async)       |
| HTTP API         | [FastAPI](https://fastapi.tiangolo.com/) + Uvicorn      |
| ORM              | [SQLAlchemy 2.0](https://www.sqlalchemy.org/) (async)   |
| Database         | PostgreSQL 15 via asyncpg                               |
| Cache / Queue    | Redis 7 — response cache + ARQ job queue                |
| Vector store     | [Qdrant](https://qdrant.tech/) (async client)           |
| Embeddings       | sentence-transformers (all-MiniLM-L6-v2)                |
| LLM              | OpenRouter (any chat model) — or built-in Mock LLM      |
| RAG              | LangChain text splitters + PyMuPDF                      |
| Background jobs  | [ARQ](https://arq-docs.helpmanual.io/) (cron + tasks)   |
| Payments         | Telegram Stars (XTR)                                    |
| Reports          | WeasyPrint (HTML → PDF) + Jinja2 templates              |
| Sheets export    | gspread                                                  |
| Reverse proxy    | Nginx + Let's Encrypt (Certbot)                         |
| Containers       | Docker + docker-compose                                 |

---

## Features

### For end users
- 💬 Ask questions in natural language — answered from a private knowledge base.
- 👍 / 👎 feedback on every answer — stored for analytics.
- 📝 Multi-step lead capture via FSM (`/create_lead`).
- ⭐ Upgrade to **Premium** with Telegram Stars.

### For managers / admins
- 📊 `/report` — instant PDF usage report (total dialogs, avg latency, feedback score).
- 📤 `/upload` — drop a `.txt` or `.pdf` to index it into the knowledge base.
- 🧪 A/B test different prompts and models per user (deterministic bucketing).

### For operators
- 📈 `/api/v1/metrics` — programmatic access to user/dialog stats.
- 📥 `POST /api/v1/kb/import` — programmatic document ingestion.
- 📑 Weekly cron job logs aggregated stats to a Google Sheet.
- 🔁 Redis-backed response cache for repeated questions.

---

## Project Structure

```
3project/
├── alembic.ini                  # Alembic config
├── docker-compose.yaml          # bot + api + worker + db + redis + qdrant + nginx
├── Dockerfile                   # python:3.12-slim with WeasyPrint system deps
├── nginx.conf                   # reverse proxy + TLS
├── pyproject.toml               # dependencies + setuptools packages
├── .env.example                 # configuration template
│
├── config/
│   └── ab_test.yaml             # prompt / model A/B variants
│
├── migrations/                  # Alembic
│   ├── env.py
│   └── versions/
│       └── 1a2b3c4d5e6f_initial_migration.py
│
├── src/
│   ├── api/                     # FastAPI service
│   │   └── main.py              # /health, /api/v1/metrics, /api/v1/kb/import
│   │
│   ├── bot/                     # Telegram bot
│   │   ├── main.py              # dispatcher + middlewares + router wiring
│   │   ├── middlewares.py       # DbSessionMiddleware, UserMiddleware
│   │   ├── utils.py             # @require_role decorator
│   │   └── handlers/
│   │       ├── base.py          # /start, /help
│   │       ├── rag.py           # text → RAG → LLM → feedback buttons
│   │       ├── crm.py           # FSM lead creation
│   │       ├── payments.py      # Telegram Stars invoice
│   │       ├── kb.py            # /upload, document indexing
│   │       └── admin.py         # /report (PDF)
│   │
│   ├── core/                    # cross-cutting
│   │   ├── config.py            # pydantic-settings Settings
│   │   ├── logger.py            # logging setup
│   │   └── ab_testing.py        # deterministic A/B bucketing
│   │
│   ├── infrastructure/
│   │   ├── database.py          # async engine, sessionmaker, Base
│   │   └── models.py            # User, Dialog, Lead
│   │
│   ├── rag/
│   │   ├── embeddings.py        # LocalEmbedder (sentence-transformers)
│   │   ├── vector_store.py      # Qdrant async wrapper
│   │   ├── processor.py         # text/PDF chunking
│   │   └── cache.py             # Redis response cache
│   │
│   ├── services/
│   │   ├── llm.py               # BaseLLM, OpenRouterLLM, MockLLM
│   │   ├── crm.py               # BaseCRM, MockCRM, AmoCRM
│   │   ├── payments.py          # BasePaymentProvider, TelegramStarsProvider
│   │   └── google_sheets.py     # GoogleSheetsService
│   │
│   └── workers/
│       ├── main.py              # ARQ WorkerSettings + cron
│       └── pdf_generator.py     # Jinja2 + WeasyPrint
│
└── tests/
    └── test_core.py             # pytest tests (mock LLM, embedder, cache)
```

---

## Quick Start

### 1. Clone & configure

```bash
git clone https://github.com/scrty0/ai-business-assistant.git
cd ai-business-assistant
cp .env.example .env
```

Edit `.env` and set at least:

```env
BOT_TOKEN=<from @BotFather>
# Leave OPENROUTER_API_KEY empty if USE_MOCK_LLM=true
USE_MOCK_LLM=true
ADMIN_IDS=<your_telegram_id>
```

### 2. Run with Docker Compose

```bash
docker compose up --build
```

This brings up **8 services**: `db`, `redis`, `qdrant`, `bot`, `api`, `worker`, `nginx`, `certbot`.

Migrations run automatically via `alembic upgrade head` (run once inside the `bot` container).

### 3. Talk to your bot

Open Telegram, find your bot, send `/start`.

### 4. (Optional) Local development without Docker

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .

# Start Postgres, Redis, Qdrant manually (or via docker compose up db redis qdrant)
alembic upgrade head
python -m src.bot.main
```

---

## Configuration

All settings are loaded by **pydantic-settings** from `.env` and validated at startup.

| Variable                       | Default                                                    | Description                                      |
|--------------------------------|------------------------------------------------------------|--------------------------------------------------|
| `BOT_TOKEN`                    | *(required)*                                               | Telegram bot token from `@BotFather`             |
| `BOT_MODE`                     | `polling`                                                  | `polling` or `webhook`                            |
| `ADMIN_IDS`                    | `[]`                                                       | Telegram user IDs granted `admin` role            |
| `DATABASE_URL`                 | `postgresql+asyncpg://...`                                 | Async SQLAlchemy DSN                              |
| `REDIS_URL`                    | `redis://localhost:6379/0`                                 | Redis connection string                           |
| `QDRANT_HOST` / `QDRANT_PORT`  | `localhost` / `6333`                                       | Qdrant vector store endpoint                      |
| `QDRANT_COLLECTION`            | `kb`                                                       | Collection name                                   |
| `OPENROUTER_API_KEY`           | `""`                                                       | OpenRouter API key (empty → use Mock LLM)         |
| `LLM_MODEL`                    | `openai/gpt-3.5-turbo`                                     | OpenRouter model identifier                       |
| `USE_MOCK_LLM`                 | `false`                                                    | Skip OpenRouter, return canned answers            |
| `EMBEDDING_MODEL`              | `sentence-transformers/all-MiniLM-L6-v2`                   | HuggingFace embedding model                       |
| `GOOGLE_SHEETS_CREDENTIALS_PATH` | `config/service_account.json`                            | Service-account JSON for Sheets export            |
| `AMO_CRM_WEBHOOK_URL`          | `""`                                                       | AmoCRM webhook (placeholder)                      |
| `PAYMENT_PROVIDER_TOKEN`       | `""`                                                       | Telegram payment provider token (empty for Stars) |

---

## Bot Commands

| Command         | Role           | Description                                              |
|-----------------|----------------|----------------------------------------------------------|
| `/start`        | any            | Greet the user                                            |
| `/help`         | any            | List commands                                             |
| `/create_lead`  | any            | Start multi-step lead form (FSM)                          |
| `/premium`      | any            | Buy Premium via Telegram Stars                            |
| `/report`       | admin, manager | Generate & send a PDF usage report                        |
| `/upload`       | admin, manager | Upload a `.txt` / `.pdf` to the knowledge base            |
| `<any text>`    | any            | Ask a question — answered via RAG + LLM, with feedback    |

---

## REST API

The FastAPI service (`src/api/main.py`) exposes:

| Method | Path                   | Description                                          |
|--------|------------------------|------------------------------------------------------|
| GET    | `/health`              | Liveness check                                       |
| GET    | `/api/v1/metrics`      | `total_users`, `total_dialogs`, `avg_latency`        |
| POST   | `/api/v1/kb/import`    | Multipart upload of a `.txt` or `.pdf` for indexing  |

Run docs at: <http://localhost:8000/docs>

---

## A/B Testing Prompts

Variants live in `config/ab_test.yaml`. Each entry has a `weight`; users are deterministically bucketed by `random.seed(user_id)`.

```yaml
tests:
  - name: "v1_gpt35"
    model: "openai/gpt-3.5-turbo"
    system_prompt: "You are a helpful business assistant."
    weight: 0.5
  - name: "v2_gpt4o"
    model: "openai/gpt-4o"
    system_prompt: "You are an expert business consultant with deep knowledge."
    weight: 0.5
```

Every dialog records `prompt_version` and `model_name` so you can compare variants offline.

---

## Roadmap

- [ ] Implement real `webhook` mode (currently a stub)
- [ ] Add AmoCRM provider (placeholder already in `services/crm.py`)
- [ ] Add more providers under `BaseLLM` (Anthropic, local llama.cpp)
- [ ] Per-tenant rate limiting
- [ ] CI pipeline (lint + pytest on push)
- [ ] Helm chart for k8s deployment

---

## License

MIT — see [LICENSE](LICENSE) for details.
