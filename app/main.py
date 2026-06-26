from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl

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

class EnrichRequest(BaseModel):
    company_url: HttpUrl

def process_url(url: str):
    print(f"[LEAP] Processing: {url}")

@app.get("/healthz")
async def health_check():
    return {"status": "ok", "service": "LEAP"}

@app.post("/enrich", status_code=202)
async def enrich(request: EnrichRequest, background_tasks: BackgroundTasks):
    background_tasks.add_task(process_url, str(request.company_url))
    return {"status": "accepted", "url": str(request.company_url)}