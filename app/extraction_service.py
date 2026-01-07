import logging
from app.models import ClassificationMessage, ExtractionMessage
from app.llm_client import llm_client
from app.extraction_schemas import has_extraction_model
from config.settings import settings

logger = logging.getLogger(__name__)


class ExtractionService:
    """Service for handling document extraction logic"""
    
    def __init__(self):
        self.settings = settings
    
    def should_extract(self, classification_msg: ClassificationMessage) -> bool:
        """
        Determine if document should go through extraction
        
        Args:
            classification_msg: The classification result message
            
        Returns:
            True if should extract, False if should go to HITL
        """
        classification = classification_msg.classification
        transaction_id = classification_msg.transaction_id  # ADD THIS
        
        logger.info(f"[{transaction_id}] Checking if should extract:")
        logger.info(f"[{transaction_id}]   - Category: {classification.category}")
        logger.info(f"[{transaction_id}]   - Confidence: {classification.confidence}%")
        logger.info(f"[{transaction_id}]   - Threshold: {self.settings.classification_confidence_threshold}%")
        
        # Check confidence threshold
        if classification.confidence < self.settings.classification_confidence_threshold:
            logger.info(
                f"[{transaction_id}] Low confidence ({classification.confidence}%) - routing to HITL"
            )
            return False
        
        # Check if category is "Other"
        if classification.category == "Other":
            logger.info(f"[{transaction_id}] Category is 'Other' - routing to HITL")
            return False
        
        # Check if extraction schema exists for this category
        schema_exists = has_extraction_model(classification.category)
        logger.info(f"[{transaction_id}]   - Schema exists for '{classification.category}': {schema_exists}")
        
        if not schema_exists:
            logger.warning(
                f"[{transaction_id}] No extraction schema for category '{classification.category}' - routing to HITL"
            )
            return False
        
        logger.info(f"[{transaction_id}] ✓ All checks passed - proceeding with extraction")
        return True
    
    def perform_extraction(self, classification_msg: ClassificationMessage) -> ExtractionMessage:
        """
        Perform field extraction using LLM
        
        Args:
            classification_msg: The classification result message
            
        Returns:
            ExtractionMessage with extracted fields
        """
        transaction_id = classification_msg.transaction_id  # ADD THIS
        
        try:
            logger.info(f"[{transaction_id}] Performing extraction for category: {classification_msg.classification.category}")
            
            # Call LLM to extract fields
            extraction_result = llm_client.extract_fields(
                category=classification_msg.classification.category,
                input_text=classification_msg.input_text
            )
            
            # Build extraction message
            extraction_message = ExtractionMessage(
                transaction_id=transaction_id,  # ADD THIS - PASS IT THROUGH
                input_text=classification_msg.input_text,
                classification=classification_msg.classification,
                extraction=extraction_result,
                status="success"
            )
            
            logger.info(f"[{transaction_id}] Extraction completed successfully")
            return extraction_message
            
        except Exception as e:
            logger.error(f"[{transaction_id}] Extraction failed: {e}", exc_info=True)
            raise


# Global extraction service instance
extraction_service = ExtractionService()