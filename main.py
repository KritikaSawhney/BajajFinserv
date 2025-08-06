import logging
from fastapi import FastAPI, Depends, HTTPException, status, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from contextlib import asynccontextmanager

from utils.schemas import QueryRequest, QueryResponse, Answer
from utils.config import settings
from utils.parser import get_document_text
from utils.embedding import chunk_text, create_vector_store, perform_query

# Logging Setup
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# App State Management - In-memory cache
app_state = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 HackRx API starting up...")
    yield
    app_state.clear()
    logger.info("🛑 HackRx API shutting down...")

# FastAPI App
app = FastAPI(
    title="HackRx 6.0 Intelligent Query Retrieval System",
    description="LLM-powered API to query insurance, legal, and compliance documents using RAG",
    version="1.0.0",
    lifespan=lifespan
)

# Security
bearer_scheme = HTTPBearer()

def verify_api_key(credentials: HTTPAuthorizationCredentials = Security(bearer_scheme)):
    if credentials.scheme != "Bearer" or credentials.credentials != settings.API_KEY:
        logger.warning("❌ Invalid API key attempt")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return credentials.credentials

# Main API Endpoint
@app.post(
    "/api/v1/hackrx/run",
    response_model=QueryResponse,
    tags=["Query System"],
    summary="Process document and answer questions",
    dependencies=[Depends(verify_api_key)]
)
async def run_hackrx_query(request: QueryRequest) -> QueryResponse:
    doc_url = str(request.documents)
    logger.info(f"📄 Processing document: {doc_url}")

    try:
        # Check cache first
        if doc_url in app_state:
            logger.info("💾 Using cached vector store")
            vector_store, text_chunks = app_state[doc_url]
        else:
            # Download and parse document
            logger.info("⬇️ Downloading and parsing document...")
            document_text = get_document_text(doc_url)
            if not document_text:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, 
                    detail="Failed to parse document or document is empty"
                )

            # Chunk text
            logger.info("✂️ Chunking document text...")
            text_chunks = chunk_text(document_text)
            logger.info(f"📝 Created {len(text_chunks)} text chunks")

            # Create vector store
            logger.info("🧠 Creating FAISS vector store...")
            vector_store, _ = create_vector_store(text_chunks)
            
            # Cache it
            app_state[doc_url] = (vector_store, text_chunks)
            logger.info("💾 Vector store cached successfully")

        # Process questions
        final_answers = []
        logger.info(f"❓ Processing {len(request.questions)} questions...")
        
        for i, question in enumerate(request.questions, 1):
            logger.info(f"🔍 Question {i}: {question}")
            answer_data = perform_query(question, vector_store, text_chunks)
            final_answers.append(Answer(**answer_data))

        logger.info("✅ All questions processed successfully")
        return QueryResponse(answers=final_answers)

    except ValueError as e:
        logger.error(f"❌ Value Error: {e}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"💥 Unexpected error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail="Internal server error occurred"
        )

@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "healthy", 
        "message": "HackRx 6.0 API is running perfectly! 🚀",
        "version": "1.0.0"
    }

@app.get("/", tags=["System"])
def root():
    return {
        "message": "Welcome to HackRx 6.0 Intelligent Query Retrieval System! 🎯",
        "docs": "/docs",
        "health": "/health"
    }
