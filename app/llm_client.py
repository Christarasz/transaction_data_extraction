import json
import logging
from typing import Dict, Any
from openai import OpenAI
from config.settings import settings
from app.models import ExtractionResult
from app.extraction_schemas import get_extraction_model

logger = logging.getLogger(__name__)


class LLMClient:
    """Client for interacting with OpenAI API"""
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.llm_model
        self.max_tokens = settings.llm_max_tokens
        self.temperature = settings.llm_temperature
    
    def build_json_schema(self, category: str) -> str:
        """
        Build JSON schema from Pydantic model for the category
        
        Args:
            category: The document category
            
        Returns:
            JSON schema string
        """
        extraction_model = get_extraction_model(category)
        schema = extraction_model.model_json_schema()
        return json.dumps(schema, indent=2)
    
    def build_extraction_prompt(self, category: str, input_text: str) -> str:
        """
        Build user prompt with extraction schema
        
        Args:
            category: The document category
            input_text: The text to extract from
            
        Returns:
            Formatted user prompt
        """
        # Get JSON schema for this category
        json_schema = self.build_json_schema(category)
        
        # Fill in the template
        user_prompt = settings.user_prompt_template.format(
            category=category,
            input_text=input_text,
            json_schema=json_schema
        )
        
        return user_prompt
    
    def extract_fields(self, category: str, input_text: str) -> ExtractionResult:
        """
        Call LLM to extract structured fields from text
        
        Args:
            category: The document category
            input_text: The text to extract from
            
        Returns:
            ExtractionResult with extracted fields
        """
        try:
            logger.info(f"Starting extraction for category: {category}")
            
            # Get the Pydantic model for this category
            extraction_model = get_extraction_model(category)
            
            # Build prompts
            system_prompt = settings.system_prompt
            user_prompt = self.build_extraction_prompt(category, input_text)
            
            logger.debug(f"System Prompt: {system_prompt}")
            logger.debug(f"User Prompt: {user_prompt}")
            
            # Call OpenAI API with structured output
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                response_format={"type": "json_object"}  # Enforce JSON response
            )
            
            # Parse response
            response_text = response.choices[0].message.content
            logger.debug(f"LLM Response: {response_text}")
            
            # Parse JSON
            extraction_data = json.loads(response_text)
            
            # Validate with category-specific Pydantic model
            validated_extraction = extraction_model(**extraction_data)
            
            logger.info(f"Successfully extracted and validated fields for {category}")
            
            # Create ExtractionResult
            extraction_result = ExtractionResult(
                category=category,
                extracted_data=validated_extraction.model_dump()
            )
            
            return extraction_result
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            raise
        except Exception as e:
            logger.error(f"Error during field extraction: {e}", exc_info=True)
            raise


# Global LLM client instance
llm_client = LLMClient()