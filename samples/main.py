import os
import time
import io
import logging
from typing import Optional
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from google.cloud import vision

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Flexbone OCR API",
    description="OCR API for extracting text from JPG images using Google Cloud Vision",
    version="1.0.0"
)

# Initialize Vision API client
vision_client = vision.ImageAnnotatorClient()

# Configuration
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_FORMATS = {'image/jpeg', 'image/jpg'}

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

@app.get("/")
def root():
    """API root endpoint"""
    return {
        "message": "Flexbone OCR API is running",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "extract_text": "/extract-text (POST)",
            "extract_text_document": "/extract-text-document (POST)",
            "docs": "/docs"
        }
    }

@app.post("/extract-text")
async def extract_text(
    image: UploadFile = File(...),
    enable_confidence: bool = True
):
    """
    Extract text from uploaded JPG image using OCR

    Args:
        image: JPG image file (multipart/form-data)
        enable_confidence: Whether to enable confidence scores (default: True)

    Returns:
        JSON response containing extracted text
    """
    start_time = time.time()

    # Validate filename
    if not image.filename:
        raise HTTPException(status_code=400, detail="No file selected")

    # Validate content type
    if image.content_type not in ALLOWED_FORMATS:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file format. Supported: {ALLOWED_FORMATS}"
        )

    # Read file content
    try:
        contents = await image.read()
    except Exception as e:
        logger.error(f"Error reading file: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Error reading file: {str(e)}")

    # Check file size
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Max size: {MAX_FILE_SIZE / (1024*1024)}MB"
        )

    # Prepare image for Vision API
    try:
        vision_image = vision.Image(content=contents)
    except Exception as e:
        logger.error(f"Invalid image format: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Invalid image: {str(e)}")

    # Call Vision API for OCR
    try:
        # Image context for confidence scores
        image_context = None
        if enable_confidence:
            image_context = vision.ImageContext(
                text_detection_params=vision.TextDetectionParams(
                    enable_text_detection_confidence_score=True
                )
            )

        response = vision_client.text_detection(
            image=vision_image,
            image_context=image_context
        )

        texts = response.text_annotations

        if not texts or not texts[0].description.strip():
            processing_time = int((time.time() - start_time) * 1000)
            return JSONResponse(
                status_code=200,
                content={
                    "success": True,
                    "text": "",
                    "confidence": 0.0,
                    "processing_time_ms": processing_time,
                    "message": "No text found in image"
                }
            )

        # Extract full text (first annotation)
        full_text = texts[0].description

        # Calculate average confidence from individual words
        confidences = [text.confidence for text in texts[1:] if hasattr(text, 'confidence') and text.confidence is not None]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.95

        processing_time = int((time.time() - start_time) * 1000)

        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "text": full_text,
                "confidence": round(avg_confidence, 4),
                "processing_time_ms": processing_time,
                "text_annotations_count": len(texts) - 1,
                "detection_type": "TEXT_DETECTION"
            }
        )
    except Exception as e:
        logger.error(f"Vision API error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"OCR processing failed: {str(e)}"
        )

@app.post("/extract-text-document")
async def extract_text_document(image: UploadFile = File(...)):
    """
    Extract text using DOCUMENT_TEXT_DETECTION (better for scanned documents)
    """
    start_time = time.time()

    # Same validation as extract-text (DRY principle)
    if not image.filename:
        raise HTTPException(status_code=400, detail="No file selected")

    if image.content_type not in ALLOWED_FORMATS:
        raise HTTPException(status_code=415, detail="Only JPG/JPEG supported")

    try:
        contents = await image.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading file: {str(e)}")

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large")

    try:
        vision_image = vision.Image(content=contents)
        response = vision_client.document_text_detection(image=vision_image)

        full_text_annotation = response.full_text_annotation
        full_text = full_text_annotation.text if full_text_annotation else ""

        # Calculate confidence from blocks/pages
        confidences = []
        if full_text_annotation:
            for page in full_text_annotation.pages:
                for block in page.blocks:
                    if hasattr(block, 'confidence') and block.confidence > 0:
                        confidences.append(block.confidence)

        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.95

        processing_time = int((time.time() - start_time) * 1000)

        if not full_text.strip():
            return JSONResponse(
                status_code=200,
                content={
                    "success": True,
                    "text": "",
                    "confidence": 0.0,
                    "processing_time_ms": processing_time,
                    "message": "No text found in image"
                }
            )

        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "text": full_text,
                "confidence": round(avg_confidence, 4),
                "processing_time_ms": processing_time,
                "detection_type": "DOCUMENT_TEXT_DETECTION"
            }
        )
    except Exception as e:
        logger.error(f"Document OCR error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"OCR processing failed: {str(e)}")

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom error handler for consistent JSON responses"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail
        }
    )

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
