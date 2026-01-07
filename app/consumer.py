import logging
from app.models import ClassificationMessage
from app.kafka_service import kafka_service
from app.extraction_service import extraction_service
from config.settings import settings

logger = logging.getLogger(__name__)


def process_message(message_data: dict):
    """
    Main message processing logic for Kafka consumer
    
    Args:
        message_data: Raw message from Kafka (expects metadata wrapper)
    """
    transaction_id = None  # Initialize for error logging
    
    try:
        # Expect new format with metadata wrapper
        if "metadata" not in message_data or "data" not in message_data:
            logger.error("Invalid message format: missing 'metadata' or 'data' fields")
            logger.error(f"Received message: {message_data}")
            raise ValueError("Message must have 'metadata' and 'data' fields")
        
        # Extract metadata and data
        metadata = message_data["metadata"]
        actual_data = message_data["data"]
        
        # Extract transaction_id for logging
        transaction_id = metadata.get("transaction_id", "unknown")
        
        logger.info(f"[{transaction_id}] Received message with metadata:")
        logger.info(f"[{transaction_id}]   - Message ID: {metadata['message_id']}")
        logger.info(f"[{transaction_id}]   - Timestamp: {metadata['timestamp']}")
        logger.info(f"[{transaction_id}]   - Service: {metadata['service']} v{metadata['version']}")
        
        # Parse and validate incoming message
        classification_msg = ClassificationMessage(**actual_data)
        logger.info(
            f"[{transaction_id}] Processing message - Category: {classification_msg.classification.category}, "
            f"Confidence: {classification_msg.classification.confidence}%"
        )
        
        # Decide: Extract or route to HITL?
        if extraction_service.should_extract(classification_msg):
            logger.info(f"[{transaction_id}] Message qualifies for extraction - calling LLM...")
            
            # Perform extraction
            extraction_message = extraction_service.perform_extraction(classification_msg)
            
            # Send to extraction_results topic
            kafka_service.produce_extraction_result(extraction_message.model_dump())
            logger.info(f"[{transaction_id}] ✓ Message processed and sent to extraction_results")
            
        else:
            # Route to HITL queue
            logger.info(f"[{transaction_id}] Message does NOT qualify for extraction - routing to HITL...")
            kafka_service.produce_hitl_message(classification_msg.model_dump())
            logger.info(f"[{transaction_id}] ✓ Message routed to HITL queue")
            
    except ValueError as e:
        logger.error(f"[{transaction_id or 'unknown'}] Message validation error: {e}")
        # Could send to dead letter queue here
    except Exception as e:
        logger.error(f"[{transaction_id or 'unknown'}] Failed to process message: {e}", exc_info=True)
        # Optionally: send to dead letter queue
        # For now, we just log the error


def start_kafka_consumer():
    """Start Kafka consumer in a separate thread/process"""
    logger.info("=" * 60)
    logger.info(f"Starting Kafka Consumer for {settings.service_name} v{settings.service_version}")
    logger.info("=" * 60)
    logger.info(f"Consuming from topic: {settings.topic_classification_results}")
    logger.info(f"Confidence threshold: {settings.classification_confidence_threshold}%")
    logger.info(f"Pretty print: {settings.kafka_pretty_print}")
    logger.info(f"Include metadata: {settings.kafka_include_metadata}")
    logger.info(f"Expected message format: WITH metadata wrapper")
    logger.info("=" * 60)
    
    try:
        # Start consuming messages
        kafka_service.consume_messages(callback=process_message)
    except KeyboardInterrupt:
        logger.info("Consumer interrupted by user")
    except Exception as e:
        logger.error(f"Consumer crashed: {e}", exc_info=True)
    finally:
        kafka_service.close()
        logger.info("Consumer shutdown complete")