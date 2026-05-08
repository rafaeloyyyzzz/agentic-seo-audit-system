from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.models.request_models import AuditRequest
from app.models.response_models import FinalAuditResponse
from app.orchestrator.workflow import run_workflow

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/audit", response_model=FinalAuditResponse)
async def audit_site(req: AuditRequest):
    result = await run_workflow(req.model_dump())
    validated = FinalAuditResponse.model_validate(result)
    return validated.model_dump()
