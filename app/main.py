import traceback
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

# Import services
from app.services.agent import AgentService

app = FastAPI(
    title="NusantaraCare RAG Backend",
    version="2.0",
    description="Backend API untuk Sistem RAG NusantaraCare menggunakan FastAPI dan Gemini SDK"
)

# Konfigurasi CORS agar Streamlit Frontend dapat mengakses API ini
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inisialisasi AgentService
agent_service = AgentService()

# Pydantic Model untuk skema request data masuk
class QueryRequest(BaseModel):
    query: str

# 1. GLOBAL EXCEPTION HANDLER
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    print("\n" + "="*50)
    print("🚨 GLOBAL BACKEND CRASH DETECTED 🚨")
    traceback.print_exc()
    print("="*50 + "\n")
    return JSONResponse(
        status_code=500,
        content={
            "answer": f"Terjadi kesalahan internal pada server backend: {str(exc)}",
            "confidence_label": "low",
            "reason_code": "internal_server_error"
        }
    )

# 2. ENDPOINT UTAMA UNTUK PENCARIAN
@app.post("/api/v1/query")
async def query_endpoint(payload: QueryRequest):
    try:
        # 1. Ambil dokumen relevan menggunakan fungsi retrieve_context dari RAGService
        docs = agent_service.rag_service.retrieve_context(payload.query)
        
        # 2. Rumuskan jawaban menggunakan fungsi answer_question dari AgentService
        response = agent_service.answer_question(question=payload.query, retrieved_docs=docs)
        
        return response
    except Exception as e:
        print("\n" + "="*50)
        print("💥 CRASH TERDETEKSI DI ENDPOINT /api/v1/query 💥")
        traceback.print_exc()
        print("="*50 + "\n")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "NusantaraCare Backend is running smoothly."}