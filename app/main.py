import os
import httpx
from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl
from dotenv import load_dotenv
from app.services.text_processor import clean_markdown, evaluate_scrape_signal
from app.models.company_profile import CompanyProfile, EnrichmentStatus

load_dotenv()

app = FastAPI(
    title="LEAP",
    description="B2B Lead Enrichment Agent Proxy",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY")
JINA_API_KEY = os.getenv("JINA_API_KEY")


class EnrichRequest(BaseModel):
    company_url: HttpUrl


async def scrape_with_firecrawl(url: str) -> str | None:
    async with httpx.AsyncClient(timeout=30) as client:
        try:
            response = await client.post(
                "https://api.firecrawl.dev/v1/scrape",
                headers={"Authorization": f"Bearer {FIRECRAWL_API_KEY}"},
                json={"url": url, "formats": ["markdown"]},
            )
            data = response.json()
            if data.get("success") and data.get("data", {}).get("markdown"):
                return data["data"]["markdown"]
        except Exception as e:
            print(f"[LEAP] Firecrawl failed: {e}")
    return None


async def scrape_with_jina(url: str) -> str | None:
    async with httpx.AsyncClient(timeout=30) as client:
        try:
            response = await client.get(
                f"https://r.jina.ai/{url}",
                headers={"Authorization": f"Bearer {JINA_API_KEY}"},
            )
            if response.status_code == 200:
                return response.text
        except Exception as e:
            print(f"[LEAP] Jina failed: {e}")
    return None


async def process_url(url: str) -> CompanyProfile:
    print(f"[LEAP] Processing: {url}")

    # ── Scrape ──────────────────────────────────────────────────────
    raw_text = await scrape_with_firecrawl(url)

    if not raw_text:
        print(f"[LEAP] Firecrawl returned nothing, trying Jina...")
        raw_text = await scrape_with_jina(url)

    if not raw_text:
        print(f"[LEAP] Both scrapers failed for: {url}")
        return CompanyProfile(
            website_url=url,
            enrichment_status=EnrichmentStatus.FAILED,
            extraction_confidence=0.0,
            extraction_notes="Both Firecrawl and Jina failed to return content."
        )

    print(f"[LEAP] Scraped {len(raw_text)} characters from {url}")

    # ── Token guardrail ─────────────────────────────────────────────
    signal = evaluate_scrape_signal(raw_text)

    if not signal["proceed"]:
        print(f"[LEAP] Low signal scrape for {url} — {signal['character_count']} chars, skipping LLM")
        return CompanyProfile(
            website_url=url,
            enrichment_status=EnrichmentStatus.LOW_SIGNAL_SCRAPE,
            extraction_confidence=0.0,
            extraction_notes=f"Page returned only {signal['character_count']} characters — below 800 character threshold. Flagged for manual review."
        )

    # ── Clean ───────────────────────────────────────────────────────
    cleaned = clean_markdown(raw_text)
    print(f"[LEAP] Cleaned to {len(cleaned)} characters — ready for LLM extraction")

    # ── LLM extraction placeholder ──────────────────────────────────
    # 1.3.4 — prompt engineering and structured extraction goes here
    return CompanyProfile(
        website_url=url,
        enrichment_status=EnrichmentStatus.OK,
        extraction_confidence=0.0,
        extraction_notes="Cleaned text ready. LLM extraction not yet implemented."
    )


@app.get("/healthz")
async def health_check():
    return {"status": "ok", "service": "LEAP"}


@app.post("/enrich", status_code=202)
async def enrich(request: EnrichRequest, background_tasks: BackgroundTasks):
    background_tasks.add_task(process_url, str(request.company_url))
    return {"status": "accepted", "url": str(request.company_url)}