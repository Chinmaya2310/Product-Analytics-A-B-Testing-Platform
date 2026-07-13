from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.database import init_db
from backend.api import events, analytics, experiments, ml

app = FastAPI(
    title="Product Analytics & A/B Testing Platform",
    description="End-to-end analytics with event tracking, funnels, retention, and A/B experiments.",
    version="1.0.0",
)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

app.include_router(events.router)
app.include_router(analytics.router)
app.include_router(experiments.router)
app.include_router(ml.router)

@app.on_event("startup")
def startup_event():
    init_db()

@app.get("/", tags=["Health"])
def root():
    return {"name": "Product Analytics & A/B Testing Platform", "version": "1.0.0", "status": "running", "docs": "/docs"}

@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}
