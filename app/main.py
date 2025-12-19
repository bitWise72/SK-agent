from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.orchestrator import Orchestrator

app = FastAPI()
orchestrator = Orchestrator()

class QueryRequest(BaseModel):
    query: str
    propertyId: Optional[str] = None

@app.post("/query")
async def handle_query(request: QueryRequest):
    if not request.query:
        raise HTTPException(status_code=400, detail="Query is required")
    return await orchestrator.route_and_execute(request.query, request.propertyId)
