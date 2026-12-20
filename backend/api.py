import os
import tempfile

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware

from backend.llm.chat_answer import generate_report_answer, is_report_lookup_question, is_diagnostic_advice_request
from backend.observability.langfuse_tracing import trace_request, mark_safety_refusal

from backend.main import analyze_report as run_analysis

app = FastAPI(title="LabWise CBC Report API")

@app.middleware("http")
async def langfuse_request_tracing(request, call_next):
    session_id = request.headers.get("x-session-id") or "labwise-anonymous-session"
    endpoint = request.url.path.strip("/").replace("/", "_") or "root"
    with trace_request(
        name=f"labwise_{endpoint}",
        session_id=session_id,
        tags=["labwise", endpoint],
        metadata={"http_method": request.method, "endpoint": endpoint},
    ) as trace:
        request.state.langfuse_trace = trace
        response = await call_next(request)
        return response


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_FILE_SIZE = 10 * 1024 * 1024


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=1000)
    report_context: list[dict] = Field(min_length=1, max_length=40)
    conversation_history: list[dict] = Field(default_factory=list, max_length=12)


@app.post("/api/chat")
def chat_about_report(request: ChatRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Enter a question.")

    allowed_fields = {
        "Parameter", "Standard_Name", "Value", "Unit", "Lower_Limit",
        "Upper_Limit", "Classification", "Selection_Status",
        "Reference_Source", "Reference_ID"
    }
    report_context = [
        {key: value for key, value in item.items() if key in allowed_fields}
        for item in request.report_context
    ]
    report_context = [item for item in report_context if item]
    history = [
        {"role": m.get("role"), "content": str(m.get("content", ""))[:2000]}
        for m in request.conversation_history[-12:]
        if isinstance(m, dict) and m.get("role") in ["user", "assistant"]
    ]
    if not report_context:
        raise HTTPException(status_code=400, detail="No usable report information was supplied.")

    try:
        if is_diagnostic_advice_request(question):
            mark_safety_refusal(getattr(request.state, "langfuse_trace", None))
            return {
                "answer": (
                    "I can explain CBC terms and compare values with the selected reference "
                    "range, but I cannot diagnose a condition or recommend medicines or "
                    "treatment. Please discuss personal medical concerns with a qualified "
                    "healthcare professional."
                ),
                "intent": "safety_refusal",
                "sources": [],
                "retrieval_status": "not_applicable"
            }

        result = generate_report_answer(
            question, report_context, conversation_history=history
        )
        sources, seen = [], set()
        for chunk in result.get("sources", []):
            source = chunk.get("source", "Unknown source")
            if source not in seen:
                seen.add(source)
                sources.append({"source": source, "content": chunk.get("content", "")})
        return {
            "answer": result["answer"],
            "intent": result["intent"],
            "sources": sources,
            "retrieval_status": "retrieved" if result.get("sources") else "not_used_or_unavailable"
        }
    except Exception as error:
        raise HTTPException(status_code=503, detail=(
            "The question could not be answered right now. Check that the RAG knowledge base "
            "and Ollama model are available. Technical detail: " + str(error)
        ))

@app.get("/health")
def health_check():
    return {"status": "ok", "message": "LabWise API is running"}


@app.post("/api/analyze")
async def analyze_report(
    file: UploadFile = File(...),
    patient_age: int = Form(...),
    sex: str = Form(...),
    lab_name: str = Form("")
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file.")
    if patient_age < 0 or patient_age > 120:
        raise HTTPException(status_code=400, detail="Enter a valid patient age.")
    if sex not in ["Male", "Female"]:
        raise HTTPException(
            status_code=400,
            detail="Select Male or Female so applicable reference ranges can be checked."
        )

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="PDF must be 10 MB or smaller.")
    if not content.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="The uploaded file is not a valid PDF.")

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            temp_file.write(content)
            temp_path = temp_file.name

        return run_analysis(temp_path, patient_age, sex, lab_name, file.filename)

    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not process this report: {str(error)}"
        )
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
