# 🚀 HackRx 6.0 - Intelligent Query Retrieval System

## 📋 Overview
Advanced RAG-powered API that processes legal, insurance, and policy documents to provide accurate, explainable answers with clause references.

## ✨ Features
- 🔐 **Secure API** with Bearer token authentication
- 📄 **Multi-format Support** - PDF and DOCX documents
- 🧠 **Advanced RAG Pipeline** - OpenAI embeddings + FAISS vector search
- 🎯 **Explainable AI** - Answers with exact clause references and rationale
- ⚡ **High Performance** - In-memory caching for repeated queries
- 🚀 **Production Ready** - Comprehensive logging and error handling

## 🛠️ Tech Stack
- **Backend**: FastAPI + Uvicorn
- **AI/ML**: OpenAI GPT-4 + Embeddings, FAISS, Tiktoken
- **Document Processing**: PyMuPDF (PDF), docx2txt (DOCX)
- **Deployment**: Railway/Heroku ready with Procfile

## 🚀 Quick Start

### 1. Setup Environment
\`\`\`bash
# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env
# Edit .env with your OpenAI API key
\`\`\`

### 2. Run Locally
\`\`\`bash
uvicorn main:app --reload
\`\`\`

### 3. Test API
Visit: `http://127.0.0.1:8000/docs` for interactive API documentation

## 🌐 API Usage

### Endpoint
\`\`\`
POST /api/v1/hackrx/run
\`\`\`

### Headers
\`\`\`
Authorization: Bearer hackrx_secret_token_2024
Content-Type: application/json
\`\`\`

### Request Body
\`\`\`json
{
  "documents": "https://example.com/policy.pdf",
  "questions": [
    "What is the coverage limit?",
    "What are the exclusions?",
    "How to file a claim?"
  ]
}
\`\`\`

### Response
\`\`\`json
{
  "answers": [
    {
      "response": "The coverage limit is $100,000 per incident",
      "clause_reference": "Section 3.1: Maximum coverage shall not exceed $100,000",
      "rationale": "This clause directly states the maximum coverage amount"
    }
  ]
}
\`\`\`

## 🧪 Testing

### Using cURL
\`\`\`bash
curl -X POST "http://127.0.0.1:8000/api/v1/hackrx/run" \\
  -H "Authorization: Bearer hackrx_secret_token_2024" \\
  -H "Content-Type: application/json" \\
  -d '{
    "documents": "https://www.bajajallianz.com/content/dam/bagic/health-insurance/sales-brochure-global-health-care.pdf",
    "questions": ["What is covered under this policy?"]
  }'
\`\`\`

### Using Postman
Import `postman_collection.json` and set:
- `baseUrl`: `http://127.0.0.1:8000`
- `API_KEY`: `hackrx_secret_token_2024`

## 🚀 Deployment

### Railway Deployment
1. Push code to GitHub
2. Connect Railway to your repository
3. Set environment variables:
   - `API_KEY`: `hackrx_secret_token_2024`
   - `OPENAI_API_KEY`: Your OpenAI API key
4. Deploy automatically with Procfile

### Environment Variables
- `API_KEY`: Authentication token for API access
- `OPENAI_API_KEY`: OpenAI API key for GPT-4 and embeddings

## 📊 Performance
- ⚡ **Fast Response**: ~2-5 seconds per query
- 💾 **Smart Caching**: Vector stores cached in memory
- 🔍 **Accurate Retrieval**: Top-3 semantic search with FAISS
- 🎯 **High Precision**: GPT-4 powered answers with citations

## 🔧 Architecture
1. **Document Processing**: Download → Parse (PDF/DOCX) → Clean
2. **Text Chunking**: Token-aware segmentation (500 tokens max)
3. **Vector Store**: OpenAI embeddings → FAISS index
4. **Query Processing**: Embed question → Semantic search → GPT-4 answer
5. **Response**: Structured JSON with answer, clause, and rationale

## 📝 License
Built for HackRx 6.0 Competition

---
**Made with ❤️ for HackRx 6.0** 🏆
\`\`\`
# BajajFinserv
