# LEAP — B2B Lead Enrichment Agent Proxy

An event-driven, middle-layer semantic parsing proxy that transforms unstructured public corporate text into deterministic, highly specialised database records for enterprise CRMs.

## The Problem

Revenue Operations teams at mid-market B2B firms share a structural problem: their CRMs are full of stale, incomplete company records. Lead data decays at roughly 30% per year. The standard response is manual research — SDRs spending hours filling in fields that should already be there — or expensive horizontal enrichment platforms that return generic, pre-scraped data that doesn't match the specific intelligence each firm actually needs.

ZoomInfo and Apollo offer broad coverage from static databases. Clay aggregates multiple vendors with LLM summaries, but uses generalised prompts to keep costs predictable — meaning every client gets the same surface-level output. Neither answers the question a RevOps director actually needs answered: *does this company match our specific ICP, based on what they actually do?*

## The Approach

LEAP is designed as invisible middleware — an API proxy that sits between a trigger event (a new lead entering HubSpot) and the CRM record, enriching it in real time with custom firmographic intelligence extracted directly from the company's public web presence.

- **Invisible by design** — no new dashboard, no credits to manage, no behavior change required. LEAP executes inside the client's existing toolchain.
- **Vertical precision over horizontal coverage** — rather than matching a generic industry tag, LEAP parses unstructured text from company case studies and homepage copy to determine specific operational characteristics, customised per client vertical.
- **Solo-operator unit economics** — $0.003 variable cost per lead, $321/month contribution margin per account, 6 accounts to break-even, 43:1 target LTV:CAC.

## Architecture

| Component | Decision |
|---|---|
| Webhook ingestion | Async, returns 202 immediately, hands off to BackgroundTasks worker — keeps response times under 200ms regardless of enrichment complexity |
| Token guardrail | Programmatic pre-filter checks raw scrape length before any LLM call; sub-800-character pages return a null payload, protecting the variable cost margin |
| Idempotency | Database lookup caching prevents duplicate LLM spend on previously enriched domains |
| Accuracy gates | QA layer requires >95% categorical precision and >0.88 cosine similarity against a 250-record human-annotated ground truth before output reaches a client CRM |

## Stack

Python · FastAPI · Docker · Railway · Supabase · Jina AI / Firecrawl · gpt-4o-mini

## Status

**Phase 1 — Ingestion & Scraping Foundations (in progress)**

- [x] Project scaffold, dependency management, environment config
- [x] Base FastAPI application with `/healthz` health check
- [x] `POST /enrich` webhook — BackgroundTasks ingestion, 202 response confirmed under 200ms
- [ ] Scraper API connectors (Jina AI / Firecrawl)
- [ ] Pydantic extraction schemas
- [ ] Token guardrail logic
- [ ] LLM prompt engineering for structured extraction

Full critical path: 50 working days across 4 phases, targeting a 30-lead zero-click proof-of-value delivery.

## Program Management

LEAP was scoped as a formal program initiative before a line of code was written — a full project proposal established the competitive architecture, financial model, TAM/ICP definition, and quantitative validation methodology, followed by a project charter defining the critical path, risk matrix, and an agent-augmented RACI model.

## Setup

```bash
git clone https://github.com/ShawnMohrToronto/LEAP.git
cd LEAP
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.template .env  # populate with your own API keys
uvicorn app.main:app --reload
```
