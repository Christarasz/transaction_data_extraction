import json
import logging
from typing import Callable, Dict, Any
from datetime import datetime
import uuid
from kafka import KafkaConsumer, KafkaProducer
from kafka.errors import KafkaError
from config.settings import settings
from app.models import MessageMetadata

logger = logging.getLogger(__name__)


class KafkaService:
    """Handles Kafka consumer and producer operations"""
    
    def __init__(self):
        self.consumer = None
        self.producer = None
        self._setup_consumer()
        self._setup_producer()
    
    def _setup_consumer(self):
        """Initialize Kafka consumer"""
        try:
            self.consumer = KafkaConsumer(
                settings.topic_classification_results,
                bootstrap_servers=settings.kafka_bootstrap_servers,
                group_id=settings.kafka_consumer_group_id,
                auto_offset_reset=settings.kafka_auto_offset_reset,
                enable_auto_commit=settings.kafka_enable_auto_commit,
                value_deserializer=lambda m: json.loads(m.decode('utf-8'))
            )
            logger.info(f"Kafka consumer initialized for topic: {settings.topic_classification_results}")
        except KafkaError as e:
            logger.error(f"Failed to initialize Kafka consumer: {e}")
            raise
    
    def _setup_producer(self):
        """Initialize Kafka producer"""
        try:
            # Use indent only if pretty_print is enabled
            indent = 2 if settings.kafka_pretty_print else None
            
            self.producer = KafkaProducer(
                bootstrap_servers=settings.kafka_bootstrap_servers,
                acks=settings.kafka_producer_acks,
                retries=settings.kafka_producer_retries,
                value_serializer=lambda m: json.dumps(m, indent=indent).encode('utf-8')
            )
            logger.info("Kafka producer initialized")
        except KafkaError as e:
            logger.error(f"Failed to initialize Kafka producer: {e}")
            raise
    
    def _create_metadata(self, message_type: str, transaction_id: str) -> MessageMetadata:
        """
        Create metadata for message
        
        Args:
            message_type: Type of message (extraction_result, hitl_queue)
            transaction_id: Business transaction ID to track
        """
        return MessageMetadata(
            message_id=str(uuid.uuid4()),
            transaction_id=transaction_id,  # ADD THIS
            timestamp=datetime.utcnow().isoformat(),
            message_type=message_type,
            service=settings.service_name,
            version=settings.service_version
        )

    def _enrich_message(self, message: Dict[str, Any], message_type: str) -> Dict[str, Any]:
        """
        Add metadata to message for production tracking
        
        Args:
            message: Original message data (must contain transaction_id)
            message_type: Type of message (extraction_result, hitl_queue)
            
        Returns:
            Enriched message with metadata
        """
        if not settings.kafka_include_metadata:
            return message
        
        # Extract transaction_id from message
        transaction_id = message.get("transaction_id", "unknown")
        
        metadata = self._create_metadata(message_type, transaction_id)
        
        return {
            "metadata": metadata.model_dump(),
            "data": message
        }
    
    def consume_messages(self, callback: Callable[[Dict[Any, Any]], None]):
        """
        Consume messages from classification_results topic
        
        Args:
            callback: Function to process each message
        """
        logger.info("Starting to consume messages...")
        try:
            for message in self.consumer:
                try:
                    logger.info(f"Received message from partition {message.partition}, offset {message.offset}")
                    callback(message.value)
                except Exception as e:
                    logger.error(f"Error processing message: {e}", exc_info=True)
                    # Continue processing other messages
        except KeyboardInterrupt:
            logger.info("Consumer interrupted by user")
        except Exception as e:
            logger.error(f"Fatal error in consumer loop: {e}", exc_info=True)
            raise
        finally:
            self.close()
    
    def produce_extraction_result(self, message: Dict[str, Any]):
        """Send extraction result to extraction_results topic"""
        try:
            # Enrich message with metadata
            enriched_message = self._enrich_message(message, "extraction_result")
            
            future = self.producer.send(settings.topic_extraction_results, enriched_message)
            future.get(timeout=10)  # Wait for confirmation
            
            if settings.kafka_include_metadata:
                logger.info(f"Sent extraction result to {settings.topic_extraction_results}")
                logger.info(f"Message ID: {enriched_message['metadata']['message_id']}")
            else:
                logger.info(f"Sent extraction result to {settings.topic_extraction_results}")
                
        except KafkaError as e:
            logger.error(f"Failed to send extraction result: {e}")
            raise
    
    def produce_hitl_message(self, message: Dict[str, Any]):
        """Send message to HITL queue"""
        try:
            # Enrich message with metadata
            enriched_message = self._enrich_message(message, "hitl_queue")
            
            future = self.producer.send(settings.topic_hitl_queue, enriched_message)
            future.get(timeout=10)  # Wait for confirmation
            
            if settings.kafka_include_metadata:
                logger.info(f"Sent message to HITL queue: {settings.topic_hitl_queue}")
                logger.info(f"Message ID: {enriched_message['metadata']['message_id']}")
            else:
                logger.info(f"Sent message to HITL queue: {settings.topic_hitl_queue}")
                
        except KafkaError as e:
            logger.error(f"Failed to send HITL message: {e}")
            raise
    
    def close(self):
        """Close consumer and producer connections"""
        if self.consumer:
            self.consumer.close()
            logger.info("Kafka consumer closed")
        if self.producer:
            self.producer.close()
            logger.info("Kafka producer closed")


# Global Kafka service instance
kafka_service = KafkaService()