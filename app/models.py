"""
Updated models.py for hierarchical extraction system
Python 3.8+ compatible version
"""
from typing import List, Optional, Dict, Any, Tuple  # ADDED: Tuple import
from pydantic import BaseModel, Field
from datetime import datetime


class ClassificationResult(BaseModel):
    """Model for incoming classification results from Kafka"""
    category: str
    confidence: float = Field(..., ge=0, le=100)
    reasoning: str


class ClassificationMessage(BaseModel):
    """Complete message structure from classification service"""
    transaction_id: str = Field(..., description="Unique transaction identifier")
    input_text: str
    classification: ClassificationResult
    status: str


class ExtractionResult(BaseModel):
    """
    Model for LLM extraction output - flexible structure
    
    UPDATED: extracted_data now contains hierarchical structure:
    {
        "parent_field_name": {
            "child_field_1": {
                "value": <extracted_value or null>,
                "confidence": <0-100>,
                "source": "where this was found"
            },
            "child_field_2": {...}
        }
    }
    """
    category: str
    extracted_data: Dict[str, Any]  # UPDATED: Now hierarchical parent-child structure
    
    # ADDED: Optional field to track extraction quality
    extraction_quality: Optional[str] = Field(None, description="Overall extraction quality indicator")


class ExtractionMessage(BaseModel):
    """Complete message structure for extraction results"""
    transaction_id: str = Field(..., description="Unique transaction identifier")
    input_text: str
    classification: ClassificationResult
    extraction: ExtractionResult
    status: str = "success"
    
    # ADDED: Optional processing metadata
    processing_time_ms: Optional[float] = Field(None, description="Processing time in milliseconds")
    error_message: Optional[str] = Field(None, description="Error message if status is not success")


class MessageMetadata(BaseModel):
    """Metadata wrapper for Kafka messages"""
    message_id: str
    transaction_id: str = Field(..., description="Business transaction ID")
    timestamp: str
    message_type: str
    service: str
    version: str


class EnrichedExtractionMessage(BaseModel):
    """Extraction message with metadata"""
    metadata: MessageMetadata
    data: ExtractionMessage


class EnrichedClassificationMessage(BaseModel):
    """Classification message with metadata (for HITL queue)"""
    metadata: MessageMetadata
    data: ClassificationMessage


# ========================================================================
# ADDED: Helper functions for hierarchical extraction validation
# ========================================================================

def validate_hierarchical_structure(
    extraction_data: Dict[str, Any],
    required_parents: List[str]
) -> Tuple[bool, Optional[str]]:  # FIXED: Changed tuple[...] to Tuple[...]
    """
    Validate that extraction data has proper hierarchical structure
    
    Args:
        extraction_data: The extracted data dictionary
        required_parents: List of required parent field names
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check all required parents exist
    for parent in required_parents:
        if parent not in extraction_data:
            return False, f"Missing required parent field: {parent}"
    
    # Check each parent has proper child structure
    for parent, children in extraction_data.items():
        if not isinstance(children, dict):
            return False, f"Parent field '{parent}' must contain child fields as a dictionary"
        
        # Check each child has value, confidence, source
        for child_name, child_data in children.items():
            if not isinstance(child_data, dict):
                return False, f"Child field '{parent}.{child_name}' must be a dictionary"
            
            required_keys = {"value", "confidence", "source"}
            missing_keys = required_keys - set(child_data.keys())
            if missing_keys:
                return False, f"Child field '{parent}.{child_name}' missing keys: {missing_keys}"
            
            # Validate confidence is an integer in range 0-100
            confidence = child_data.get("confidence")
            if not isinstance(confidence, (int, float)) or not (0 <= confidence <= 100):
                return False, f"Child field '{parent}.{child_name}' has invalid confidence: {confidence} (must be 0-100)"
    
    return True, None


def flatten_for_database(extraction_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Flatten hierarchical extraction data for database storage
    
    Converts:
    {
        "policy_information": {
            "policy_number": {"value": "123", "confidence": 95, "source": "..."}
        }
    }
    
    To:
    {
        "policy_information.policy_number": {"value": "123", "confidence": 95, "source": "..."}
    }
    
    Args:
        extraction_data: Hierarchical extraction data
        
    Returns:
        Flattened dictionary with dotted keys
    """
    flattened = {}
    
    for parent, children in extraction_data.items():
        if isinstance(children, dict):
            for child_name, child_data in children.items():
                key = f"{parent}.{child_name}"
                flattened[key] = child_data
        else:
            # Handle non-nested fields if any
            flattened[parent] = children
    
    return flattened


def unflatten_from_database(flattened_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Unflatten database data back to hierarchical structure
    
    Converts:
    {
        "policy_information.policy_number": {"value": "123", ...}
    }
    
    Back to:
    {
        "policy_information": {
            "policy_number": {"value": "123", ...}
        }
    }
    
    Args:
        flattened_data: Flattened data with dotted keys
        
    Returns:
        Hierarchical extraction data structure
    """
    hierarchical = {}
    
    for key, value in flattened_data.items():
        if "." in key:
            parent, child = key.split(".", 1)
            if parent not in hierarchical:
                hierarchical[parent] = {}
            hierarchical[parent][child] = value
        else:
            # Handle non-nested fields if any
            hierarchical[key] = value
    
    return hierarchical


def create_metadata(
    transaction_id: str,
    message_type: str,
    service: str = "extraction-service",
    version: str = "1.0.0"
) -> MessageMetadata:
    """
    Helper to create metadata for a message
    
    Args:
        transaction_id: Business transaction ID
        message_type: Type of message (classification, extraction, etc.)
        service: Service name
        version: Service version
        
    Returns:
        MessageMetadata instance
    """
    import uuid
    from datetime import datetime
    
    return MessageMetadata(
        message_id=f"msg_{uuid.uuid4().hex[:12]}",
        transaction_id=transaction_id,
        timestamp=datetime.utcnow().isoformat() + "Z",
        message_type=message_type,
        service=service,
        version=version
    )


def get_field_value(
    extraction_data: Dict[str, Any],
    parent: str,
    child: str,
    default: Any = None
) -> Any:
    """
    Safely get a field value from hierarchical extraction data
    
    Args:
        extraction_data: Hierarchical extraction data
        parent: Parent field name
        child: Child field name
        default: Default value if not found
        
    Returns:
        Field value or default
    """
    try:
        return extraction_data[parent][child]["value"]
    except (KeyError, TypeError):
        return default


def get_field_confidence(
    extraction_data: Dict[str, Any],
    parent: str,
    child: str
) -> Optional[int]:
    """
    Get confidence score for a specific field
    
    Args:
        extraction_data: Hierarchical extraction data
        parent: Parent field name
        child: Child field name
        
    Returns:
        Confidence score or None
    """
    try:
        return extraction_data[parent][child]["confidence"]
    except (KeyError, TypeError):
        return None


def get_high_confidence_fields(
    extraction_data: Dict[str, Any],
    min_confidence: int = 80
) -> Dict[str, Any]:
    """
    Get all fields with confidence above threshold
    
    Args:
        extraction_data: Hierarchical extraction data
        min_confidence: Minimum confidence threshold
        
    Returns:
        Dictionary of high-confidence fields
    """
    high_conf_fields = {}
    
    for parent, children in extraction_data.items():
        if isinstance(children, dict):
            for child_name, child_data in children.items():
                if isinstance(child_data, dict):
                    conf = child_data.get("confidence", 0)
                    if conf >= min_confidence:
                        key = f"{parent}.{child_name}"
                        high_conf_fields[key] = child_data
    
    return high_conf_fields