import logging
from fastapi import APIRouter, HTTPException, status
from app.models import ClassificationMessage, ExtractionMessage
from app.extraction_service import extraction_service
from config.settings import settings

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": settings.service_name,
        "version": settings.service_version
    }


@router.post(
    "/extract",
    response_model=ExtractionMessage,
    status_code=status.HTTP_200_OK,
    summary="Extract fields from classified document",
    description="Manually trigger extraction for a classified document (bypasses Kafka consumer)"
)
async def extract_fields(classification_msg: ClassificationMessage):
    """
    Extract structured fields from a classified document
    
    This endpoint allows you to test extraction independently without Kafka.
    
    **Use Case:**
    - Testing extraction logic
    - Debugging specific documents
    - Manual processing
    
    **Input:**
    - `transaction_id`: Unique identifier for tracking
    - `input_text`: The document text
    - `classification`: Classification result (category, confidence, reasoning)
    - `status`: Processing status (usually "success")
    
    **Output:**
    - Extracted fields with confidence and reasoning for each field
    """
    try:
        logger.info(
            f"[{classification_msg.transaction_id}] Manual extraction request received - "
            f"Category: {classification_msg.classification.category}"
        )
        
        # Check if should extract
        if not extraction_service.should_extract(classification_msg):
            logger.warning(
                f"[{classification_msg.transaction_id}] Document does not qualify for extraction"
            )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "error": "Document does not qualify for extraction",
                    "reasons": [
                        f"Confidence: {classification_msg.classification.confidence}% "
                        f"(threshold: {settings.classification_confidence_threshold}%)",
                        f"Category: {classification_msg.classification.category}",
                        "Check if category has extraction schema defined"
                    ]
                }
            )
        
        # Perform extraction
        extraction_message = extraction_service.perform_extraction(classification_msg)
        
        logger.info(
            f"[{classification_msg.transaction_id}] Manual extraction completed successfully"
        )
        
        return extraction_message
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            f"[{classification_msg.transaction_id}] Manual extraction failed: {e}",
            exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Extraction failed: {str(e)}"
        )


@router.get("/categories", status_code=status.HTTP_200_OK)
async def get_extraction_categories():
    """Get list of categories with extraction schemas"""
    from app.extraction_schemas import EXTRACTION_SCHEMA_REGISTRY
    
    return {
        "available_categories": list(EXTRACTION_SCHEMA_REGISTRY.keys()),
        "confidence_threshold": settings.classification_confidence_threshold
    }