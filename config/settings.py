import os
import yaml
import logging
from pathlib import Path
from typing import Dict, List, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Settings:
    """Centralized configuration management"""
    
    def __init__(self):
        self.config_dir = Path(__file__).parent
        self.project_root = self.config_dir.parent
        
        # Load all configuration files
        self.config = self._load_yaml("config.yaml")
        self.prompts = self._load_yaml("prompts.yaml")
        
        # Environment variables
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        if not self.openai_api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        
        # Setup logging
        self._setup_logging()
    
    def _load_yaml(self, filename: str) -> Dict[str, Any]:
        """Load a YAML configuration file"""
        filepath = self.config_dir / filename
        with open(filepath, 'r') as f:
            return yaml.safe_load(f)
    
    def _setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('extraction_service.log'),
                logging.StreamHandler()
            ]
        )
    
    # Service Configuration
    @property
    def service_name(self) -> str:
        return self.config['service']['name']
    
    @property
    def service_version(self) -> str:
        return self.config['service']['version']
    
    # FastAPI Configuration (NEW)
    @property
    def fastapi_host(self) -> str:
        return self.config['fastapi']['host']
    
    @property
    def fastapi_port(self) -> int:
        return self.config['fastapi']['port']
    
    @property
    def fastapi_debug(self) -> bool:
        return self.config['fastapi']['debug']
    
    @property
    def fastapi_title(self) -> str:
        return self.config['fastapi']['title']
    
    @property
    def fastapi_description(self) -> str:
        return self.config['fastapi']['description']
    
    # Kafka Configuration
    @property
    def kafka_bootstrap_servers(self) -> List[str]:
        return self.config['kafka']['bootstrap_servers']
    
    @property
    def kafka_consumer_group_id(self) -> str:
        return self.config['kafka']['consumer']['group_id']
    
    @property
    def kafka_auto_offset_reset(self) -> str:
        return self.config['kafka']['consumer']['auto_offset_reset']
    
    @property
    def kafka_enable_auto_commit(self) -> bool:
        return self.config['kafka']['consumer']['enable_auto_commit']
    
    @property
    def kafka_producer_acks(self) -> str:
        return self.config['kafka']['producer']['acks']
    
    @property
    def kafka_producer_retries(self) -> int:
        return self.config['kafka']['producer']['retries']
    
    @property
    def topic_classification_results(self) -> str:
        return self.config['kafka']['topics']['classification_results']
    
    @property
    def topic_extraction_results(self) -> str:
        return self.config['kafka']['topics']['extraction_results']
    
    @property
    def topic_hitl_queue(self) -> str:
        return self.config['kafka']['topics']['hitl_queue']
    
    @property
    def kafka_pretty_print(self) -> bool:
        return self.config['kafka']['message_format'].get('pretty_print', False)
    
    @property
    def kafka_include_metadata(self) -> bool:
        return self.config['kafka']['message_format'].get('include_metadata', True)
    
    # Processing Configuration
    @property
    def classification_confidence_threshold(self) -> float:
        return self.config['processing']['classification_confidence_threshold']
    
    # LLM Configuration
    @property
    def llm_model(self) -> str:
        return self.config['llm']['model']
    
    @property
    def llm_max_tokens(self) -> int:
        return self.config['llm']['max_tokens']
    
    @property
    def llm_temperature(self) -> float:
        return self.config['llm']['temperature']
    
    # Prompts
    @property
    def system_prompt(self) -> str:
        return self.prompts['system_prompt']
    
    @property
    def user_prompt_template(self) -> str:
        return self.prompts['user_prompt_template']


# Global settings instance
settings = Settings()