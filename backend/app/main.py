from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.models.request_models import AuditRequest
from app.orchestrator.workflow import run_workflow

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/audit")
async def audit_site(req: AuditRequest):

    result = await run_workflow(req.dict())

    return result