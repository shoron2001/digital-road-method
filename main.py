from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict
from llm_hallucination_auditor import DigitalRoadAuditor
from checksum_validator import dr9

app = FastAPI(
    title="SN-GCLA: The Digital Road API",
    description="Deterministic Modulo-9 Reduction, Checksum Validation & LLM Hallucination Auditor. Licensed under CC BY-NC 4.0 (Non-Commercial Use Only).",
    version="1.0.0"
)

auditor = DigitalRoadAuditor()

class IndexRequest(BaseModel):
    factual_blocks: List[str]

class AuditRequest(BaseModel):
    claimed_mn: int
    quoted_span: str

class ChecksumRequest(BaseModel):
    dataset: Dict[str, int]

@app.get("/")
def root():
    return {
        "status": "Active",
        "system": "Shamsun Nahar Global Computational Linguistics Architecture (SN-GCLA)",
        "method": "The Digital Road Method (Modulo-9 Reduction)",
        "license": "CC BY-NC 4.0 (Non-Commercial Use Only; Commercial license required for enterprise deployment)"
    }

@app.post("/index-knowledge-base")
def index_knowledge_base(payload: IndexRequest):
    try:
        auditor.index_knowledge_base(payload.factual_blocks)
        return {
            "status": "INDEXED",
            "total_blocks": len(payload.factual_blocks),
            "verified_coordinates": list(auditor.verified_index.keys())
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/audit-hallucination")
def audit_llm_claim(payload: AuditRequest):
    result = auditor.audit_llm_claim(
        claimed_mn=payload.claimed_mn,
        quoted_span=payload.quoted_span
    )
    return result

@app.post("/validate-checksum")
def validate_checksum(payload: ChecksumRequest):
    results = []
    success_hits = 0
    total_segments = len(payload.dataset)

    if total_segments == 0:
        raise HTTPException(status_code=400, detail="Dataset cannot be empty.")

    for segment, count in payload.dataset.items():
        is_multiple_of_19 = (count % 19 == 0)
        lock_config = dr9(count)
        if is_multiple_of_19:
            checksum_status = "PASS (19 x k)"
            success_hits += 1
        else:
            checksum_status = "FALSE (H0 Offset)"

        results.append({
            "segment": segment,
            "count": count,
            "checksum_status": checksum_status,
            "micro_lock_dr9": lock_config
        })

    hit_ratio = round((success_hits / total_segments) * 100, 2)

    return {
        "empirical_hit_ratio_percent": hit_ratio,
        "deviation_percent": round(100 - hit_ratio, 2),
        "total_segments": total_segments,
        "success_hits": success_hits,
        "details": results
  }
