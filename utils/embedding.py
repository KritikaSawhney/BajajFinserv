# utils/embedding.py
import numpy as np
import faiss
import tiktoken
import re
import logging
from openai import OpenAI
from typing import List, Tuple
from .config import settings

logger = logging.getLogger(__name__)

# Initialize OpenAI client
client = OpenAI(api_key=settings.OPENAI_API_KEY)

# Configuration
EMBEDDING_MODEL = "text-embedding-3-small"
GPT_MODEL = "gpt-4-turbo-preview"
MAX_CHUNK_TOKENS = 500

def chunk_text(text: str) -> List[str]:
    """Chunk text into smaller segments based on token count"""
    logger.info("✂️ Starting text chunking...")
    
    tokenizer = tiktoken.get_encoding("cl100k_base")
    
    # Split by paragraphs first
    paragraphs = text.split('\n\n')
    chunks = []
    current_chunk = ""
    current_token_count = 0

    for paragraph in paragraphs:
        paragraph_tokens = len(tokenizer.encode(paragraph))
        
        # If paragraph is too long, split by sentences
        if paragraph_tokens > MAX_CHUNK_TOKENS:
            sentences = re.split(r'(?<=[.!?])\s+', paragraph)
            for sentence in sentences:
                sentence_tokens = len(tokenizer.encode(sentence))
                
                if current_token_count + sentence_tokens > MAX_CHUNK_TOKENS and current_chunk:
                    chunks.append(current_chunk.strip())
                    current_chunk = sentence
                    current_token_count = sentence_tokens
                else:
                    current_chunk += " " + sentence if current_chunk else sentence
                    current_token_count += sentence_tokens
        
        # Normal paragraph processing
        elif current_token_count + paragraph_tokens > MAX_CHUNK_TOKENS and current_chunk:
            chunks.append(current_chunk.strip())
            current_chunk = paragraph
            current_token_count = paragraph_tokens
        else:
            current_chunk += "\n\n" + paragraph if current_chunk else paragraph
            current_token_count += paragraph_tokens

    # Add final chunk
    if current_chunk:
        chunks.append(current_chunk.strip())

    # Filter out very small chunks
    chunks = [chunk for chunk in chunks if len(chunk.strip()) > 50]
    
    logger.info(f"📝 Created {len(chunks)} text chunks")
    return chunks

def get_embeddings(texts: List[str]) -> np.ndarray:
    """Generate embeddings using OpenAI API"""
    logger.info(f"🧠 Generating embeddings for {len(texts)} texts...")
    
    try:
        response = client.embeddings.create(
            input=texts,
            model=EMBEDDING_MODEL
        )
        embeddings = np.array([item.embedding for item in response.data])
        logger.info(f"✅ Generated embeddings shape: {embeddings.shape}")
        return embeddings
        
    except Exception as e:
        logger.error(f"❌ Failed to generate embeddings: {e}")
        raise ValueError(f"OpenAI embedding error: {e}")

def create_vector_store(text_chunks: List[str]) -> Tuple[faiss.Index, List[str]]:
    """Create FAISS vector store from text chunks"""
    logger.info("🏗️ Building FAISS vector store...")
    
    # Generate embeddings
    embeddings = get_embeddings(text_chunks)
    embedding_dim = embeddings.shape[1]
    
    # Create FAISS index
    index = faiss.IndexFlatL2(embedding_dim)
    index.add(embeddings.astype('float32'))
    
    logger.info(f"✅ Vector store created with {index.ntotal} vectors")
    return index, text_chunks

def answer_question_with_context(question: str, context_chunks: List[str]) -> str:
    """Use GPT-4 to answer question based on context"""
    logger.info(f"🤖 Generating answer for: {question[:50]}...")
    
    context = "\n---\n".join(context_chunks)
    
    system_prompt = f"""You are an expert insurance policy assistant.

Given the following policy clauses, answer the user's question with:
1. A concise and accurate response
2. The exact clause or sentence from the document that supports this
3. A brief rationale explaining why this clause answers the question

If the answer is not found, return "Not explicitly mentioned in the policy."

Policy Clauses:
{context}

Question: {question}

Format your response EXACTLY as:
Answer: <your final answer>
Clause Reference: <exact clause from document>
Rationale: <brief explanation>
"""

    try:
        response = client.chat.completions.create(
            model=GPT_MODEL,
            messages=[
                {"role": "system", "content": "You are a helpful and precise AI assistant specializing in document analysis."},
                {"role": "user", "content": system_prompt}
            ],
            temperature=0.0,
            max_tokens=500
        )
        
        answer = response.choices[0].message.content
        logger.info("✅ Generated answer successfully")
        return answer
        
    except Exception as e:
        logger.error(f"❌ OpenAI API error: {e}")
        return f"Error generating answer: {e}"

def parse_gpt_response(gpt_text: str) -> dict:
    """Parse structured GPT response into dictionary"""
    
    if "Not explicitly mentioned in the policy." in gpt_text:
        return {
            "response": "Not explicitly mentioned in the policy.",
            "clause_reference": "N/A",
            "rationale": "The document was searched but no relevant information was found."
        }

    # Extract structured parts using regex
    answer_match = re.search(r"Answer:\s*(.*?)(?=Clause Reference:|$)", gpt_text, re.DOTALL)
    clause_match = re.search(r"Clause Reference:\s*(.*?)(?=Rationale:|$)", gpt_text, re.DOTALL)
    rationale_match = re.search(r"Rationale:\s*(.*?)$", gpt_text, re.DOTALL)

    return {
        "response": answer_match.group(1).strip() if answer_match else "Could not parse answer",
        "clause_reference": clause_match.group(1).strip() if clause_match else "Could not parse clause",
        "rationale": rationale_match.group(1).strip() if rationale_match else "Could not parse rationale"
    }

def perform_query(question: str, index: faiss.Index, chunks: List[str], top_k: int = 3) -> dict:
    """Perform complete RAG query"""
    logger.info(f"🔍 Performing RAG query: {question[:50]}...")
    
    # Generate question embedding
    question_embedding = get_embeddings([question])
    
    # Search similar chunks
    distances, indices = index.search(question_embedding.astype('float32'), top_k)
    retrieved_chunks = [chunks[i] for i in indices[0]]
    
    logger.info(f"📋 Retrieved {len(retrieved_chunks)} relevant chunks")
    
    # Generate answer
    gpt_response = answer_question_with_context(question, retrieved_chunks)
    
    # Parse and return
    parsed_answer = parse_gpt_response(gpt_response)
    logger.info("✅ Query completed successfully")
    
    return parsed_answer
