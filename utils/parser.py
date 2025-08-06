import fitz  # PyMuPDF
import docx2txt
import requests
import tempfile
import os
import logging

logger = logging.getLogger(__name__)

def download_file_from_url(url: str) -> tuple[str, str]:
    """Download file from URL and return temp file path and extension"""
    try:
        # Get file extension
        file_extension = os.path.splitext(url)[1].lower()
        if file_extension not in ['.pdf', '.docx']:
            raise ValueError(f"Unsupported file type: {file_extension}. Only PDF and DOCX supported.")

        # Download file
        logger.info(f"⬇️ Downloading file: {url}")
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as temp_file:
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()
            
            total_size = 0
            for chunk in response.iter_content(chunk_size=8192):
                temp_file.write(chunk)
                total_size += len(chunk)
            
            logger.info(f"📁 Downloaded {total_size} bytes")
            return temp_file.name, file_extension
            
    except requests.exceptions.RequestException as e:
        raise ValueError(f"Failed to download file from {url}: {e}")

def parse_pdf(file_path: str) -> str:
    """Extract text from PDF file"""
    logger.info("📖 Parsing PDF file...")
    try:
        doc = fitz.open(file_path)
        text = ""
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            page_text = page.get_text()
            text += page_text + "\n"
            
        doc.close()
        logger.info(f"📄 Extracted text from {len(doc)} pages")
        return text.strip()
        
    except Exception as e:
        raise ValueError(f"Failed to parse PDF: {e}")

def parse_docx(file_path: str) -> str:
    """Extract text from DOCX file"""
    logger.info("📝 Parsing DOCX file...")
    try:
        text = docx2txt.process(file_path)
        logger.info("📄 Successfully extracted text from DOCX")
        return text.strip()
        
    except Exception as e:
        raise ValueError(f"Failed to parse DOCX: {e}")

def get_document_text(url: str) -> str:
    """Main function to download and parse document"""
    temp_file_path = None
    try:
        # Download file
        temp_file_path, extension = download_file_from_url(url)
        
        # Parse based on extension
        if extension == '.pdf':
            text = parse_pdf(temp_file_path)
        elif extension == '.docx':
            text = parse_docx(temp_file_path)
        else:
            raise ValueError(f"Unsupported file type: {extension}")
        
        if not text or len(text.strip()) < 100:
            raise ValueError("Document appears to be empty or too short")
            
        logger.info(f"✅ Successfully extracted {len(text)} characters")
        return text
        
    finally:
        # Clean up temp file
        if temp_file_path and os.path.exists(temp_file_path):
            os.remove(temp_file_path)
            logger.info("🗑️ Cleaned up temporary file")
