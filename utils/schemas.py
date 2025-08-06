from pydantic import BaseModel, HttpUrl, Field
from typing import List

class QueryRequest(BaseModel):
    """Request schema for document query"""
    documents: HttpUrl = Field(..., description="URL to PDF or DOCX document")
    questions: List[str] = Field(..., min_items=1, description="List of questions to ask")
    
    class Config:
        schema_extra = {
            "example": {
                "documents": "https://example.com/policy.pdf",
                "questions": [
                    "What is the coverage limit?",
                    "What are the exclusions?",
                    "How to file a claim?"
                ]
            }
        }

class Answer(BaseModel):
    """Individual answer schema"""
    response: str = Field(..., description="The answer to the question")
    clause_reference: str = Field(..., description="Exact clause from document")
    rationale: str = Field(..., description="Reasoning for the answer")

class QueryResponse(BaseModel):
    """Response schema containing all answers"""
    answers: List[Answer] = Field(..., description="List of answers for each question")
    
    class Config:
        schema_extra = {
            "example": {
                "answers": [
                    {
                        "response": "The coverage limit is $100,000 per incident",
                        "clause_reference": "Section 3.1: Maximum coverage shall not exceed $100,000",
                        "rationale": "This clause directly states the maximum coverage amount"
                    }
                ]
            }
        }
