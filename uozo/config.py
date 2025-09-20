"""
Configuration management for UoZo Living AI System

This module handles all configuration settings, environment variables,
and system parameters for the UoZo AI system.
"""

import os
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from pathlib import Path
import yaml
from loguru import logger


@dataclass
class IntentConfig:
    """Configuration for intent processing"""
    stabilization_threshold: int = 3
    max_buffer_size: int = 10
    intent_timeout_seconds: int = 300
    enable_intent_classification: bool = True
    enable_emotional_analysis: bool = True


@dataclass
class LLMConfig:
    """Configuration for Large Language Model integration"""
    provider: str = "openai"  # openai, anthropic, local
    model_name: str = "gpt-4"
    api_key: Optional[str] = None
    api_base_url: Optional[str] = None
    max_tokens: int = 2000
    temperature: float = 0.7
    timeout_seconds: int = 30
    retry_attempts: int = 3


@dataclass
class VectorDBConfig:
    """Configuration for Vector Database"""
    provider: str = "chromadb"  # chromadb, pinecone, weaviate
    connection_string: Optional[str] = None
    api_key: Optional[str] = None
    collection_name: str = "uozo_memory"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    dimension: int = 384
    similarity_threshold: float = 0.7


@dataclass
class MemoryConfig:
    """Configuration for memory management"""
    storage_type: str = "file"  # file, database, vector_db
    memory_file_path: str = "data/ai-room-memory.jsonl"
    max_memory_entries: int = 10000
    memory_rotation_enabled: bool = True
    backup_enabled: bool = True
    backup_interval_hours: int = 24


@dataclass
class EmotionalConfig:
    """Configuration for emotional analysis and logging"""
    enable_sentiment_analysis: bool = True
    sentiment_model: str = "textblob"  # textblob, vader, transformers
    emotion_detection_model: Optional[str] = None
    emotional_memory_weight: float = 1.2
    empathy_response_threshold: float = 0.6


@dataclass
class APIConfig:
    """Configuration for REST API"""
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    cors_enabled: bool = True
    cors_origins: List[str] = field(default_factory=lambda: ["*"])
    rate_limit_enabled: bool = True
    rate_limit_requests: int = 100
    rate_limit_window_minutes: int = 15


@dataclass
class AWSConfig:
    """Configuration for AWS deployment"""
    region: str = "us-east-1"
    access_key_id: Optional[str] = None
    secret_access_key: Optional[str] = None
    s3_bucket: Optional[str] = None
    lambda_function_name: Optional[str] = None
    cloudwatch_log_group: Optional[str] = None


class UoZoConfig:
    """Main configuration class for UoZo Living AI System"""
    
    def __init__(self, config_file: Optional[str] = None):
        """
        Initialize configuration from environment variables and config file
        
        Args:
            config_file: Path to YAML configuration file
        """
        self.config_file = config_file
        self._load_config()
    
    def _load_config(self) -> None:
        """Load configuration from environment variables and config file"""
        # Load from config file if provided
        file_config = {}
        if self.config_file and Path(self.config_file).exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    file_config = yaml.safe_load(f) or {}
                logger.info(f"Loaded configuration from {self.config_file}")
            except Exception as e:
                logger.warning(f"Failed to load config file {self.config_file}: {e}")
        
        # Initialize configurations with environment variables and file config
        self.intent = IntentConfig(
            stabilization_threshold=int(os.getenv(
                'UOZO_INTENT_THRESHOLD', 
                file_config.get('intent', {}).get('stabilization_threshold', 3)
            )),
            max_buffer_size=int(os.getenv(
                'UOZO_MAX_BUFFER_SIZE',
                file_config.get('intent', {}).get('max_buffer_size', 10)
            )),
            intent_timeout_seconds=int(os.getenv(
                'UOZO_INTENT_TIMEOUT',
                file_config.get('intent', {}).get('intent_timeout_seconds', 300)
            )),
            enable_intent_classification=os.getenv(
                'UOZO_ENABLE_INTENT_CLASSIFICATION', 
                str(file_config.get('intent', {}).get('enable_intent_classification', True))
            ).lower() == 'true',
            enable_emotional_analysis=os.getenv(
                'UOZO_ENABLE_EMOTIONAL_ANALYSIS',
                str(file_config.get('intent', {}).get('enable_emotional_analysis', True))
            ).lower() == 'true'
        )
        
        self.llm = LLMConfig(
            provider=os.getenv(
                'UOZO_LLM_PROVIDER',
                file_config.get('llm', {}).get('provider', 'openai')
            ),
            model_name=os.getenv(
                'UOZO_LLM_MODEL',
                file_config.get('llm', {}).get('model_name', 'gpt-4')
            ),
            api_key=os.getenv(
                'UOZO_LLM_API_KEY',
                file_config.get('llm', {}).get('api_key')
            ),
            api_base_url=os.getenv(
                'UOZO_LLM_BASE_URL',
                file_config.get('llm', {}).get('api_base_url')
            ),
            max_tokens=int(os.getenv(
                'UOZO_LLM_MAX_TOKENS',
                file_config.get('llm', {}).get('max_tokens', 2000)
            )),
            temperature=float(os.getenv(
                'UOZO_LLM_TEMPERATURE',
                file_config.get('llm', {}).get('temperature', 0.7)
            ))
        )
        
        self.vector_db = VectorDBConfig(
            provider=os.getenv(
                'UOZO_VECTOR_DB_PROVIDER',
                file_config.get('vector_db', {}).get('provider', 'chromadb')
            ),
            connection_string=os.getenv(
                'UOZO_VECTOR_DB_CONNECTION',
                file_config.get('vector_db', {}).get('connection_string')
            ),
            api_key=os.getenv(
                'UOZO_VECTOR_DB_API_KEY',
                file_config.get('vector_db', {}).get('api_key')
            ),
            collection_name=os.getenv(
                'UOZO_VECTOR_DB_COLLECTION',
                file_config.get('vector_db', {}).get('collection_name', 'uozo_memory')
            )
        )
        
        self.memory = MemoryConfig(
            storage_type=os.getenv(
                'UOZO_MEMORY_STORAGE_TYPE',
                file_config.get('memory', {}).get('storage_type', 'file')
            ),
            memory_file_path=os.getenv(
                'UOZO_MEMORY_FILE_PATH',
                file_config.get('memory', {}).get('memory_file_path', 'data/ai-room-memory.jsonl')
            ),
            max_memory_entries=int(os.getenv(
                'UOZO_MAX_MEMORY_ENTRIES',
                file_config.get('memory', {}).get('max_memory_entries', 10000)
            ))
        )
        
        self.emotional = EmotionalConfig(
            enable_sentiment_analysis=os.getenv(
                'UOZO_ENABLE_SENTIMENT_ANALYSIS',
                str(file_config.get('emotional', {}).get('enable_sentiment_analysis', True))
            ).lower() == 'true',
            sentiment_model=os.getenv(
                'UOZO_SENTIMENT_MODEL',
                file_config.get('emotional', {}).get('sentiment_model', 'textblob')
            )
        )
        
        self.api = APIConfig(
            host=os.getenv(
                'UOZO_API_HOST',
                file_config.get('api', {}).get('host', '0.0.0.0')
            ),
            port=int(os.getenv(
                'UOZO_API_PORT',
                file_config.get('api', {}).get('port', 8000)
            )),
            debug=os.getenv(
                'UOZO_DEBUG',
                str(file_config.get('api', {}).get('debug', False))
            ).lower() == 'true'
        )
        
        self.aws = AWSConfig(
            region=os.getenv(
                'AWS_REGION',
                file_config.get('aws', {}).get('region', 'us-east-1')
            ),
            access_key_id=os.getenv(
                'AWS_ACCESS_KEY_ID',
                file_config.get('aws', {}).get('access_key_id')
            ),
            secret_access_key=os.getenv(
                'AWS_SECRET_ACCESS_KEY',
                file_config.get('aws', {}).get('secret_access_key')
            )
        )
    
    def save_config(self, output_file: str) -> None:
        """Save current configuration to YAML file"""
        config_dict = {
            'intent': {
                'stabilization_threshold': self.intent.stabilization_threshold,
                'max_buffer_size': self.intent.max_buffer_size,
                'intent_timeout_seconds': self.intent.intent_timeout_seconds,
                'enable_intent_classification': self.intent.enable_intent_classification,
                'enable_emotional_analysis': self.intent.enable_emotional_analysis
            },
            'llm': {
                'provider': self.llm.provider,
                'model_name': self.llm.model_name,
                'max_tokens': self.llm.max_tokens,
                'temperature': self.llm.temperature
            },
            'vector_db': {
                'provider': self.vector_db.provider,
                'collection_name': self.vector_db.collection_name,
                'embedding_model': self.vector_db.embedding_model,
                'dimension': self.vector_db.dimension,
                'similarity_threshold': self.vector_db.similarity_threshold
            },
            'memory': {
                'storage_type': self.memory.storage_type,
                'memory_file_path': self.memory.memory_file_path,
                'max_memory_entries': self.memory.max_memory_entries,
                'memory_rotation_enabled': self.memory.memory_rotation_enabled
            },
            'emotional': {
                'enable_sentiment_analysis': self.emotional.enable_sentiment_analysis,
                'sentiment_model': self.emotional.sentiment_model,
                'emotional_memory_weight': self.emotional.emotional_memory_weight
            },
            'api': {
                'host': self.api.host,
                'port': self.api.port,
                'debug': self.api.debug,
                'cors_enabled': self.api.cors_enabled
            }
        }
        
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                yaml.dump(config_dict, f, default_flow_style=False, allow_unicode=True)
            logger.info(f"Configuration saved to {output_file}")
        except Exception as e:
            logger.error(f"Failed to save configuration to {output_file}: {e}")
    
    def validate(self) -> bool:
        """Validate configuration settings"""
        errors = []
        
        # Validate intent configuration
        if self.intent.stabilization_threshold < 1:
            errors.append("Intent stabilization threshold must be >= 1")
        
        if self.intent.max_buffer_size < self.intent.stabilization_threshold:
            errors.append("Max buffer size must be >= stabilization threshold")
        
        # Validate LLM configuration
        if self.llm.provider not in ['openai', 'anthropic', 'local']:
            errors.append(f"Unsupported LLM provider: {self.llm.provider}")
        
        if self.llm.provider in ['openai', 'anthropic'] and not self.llm.api_key:
            errors.append(f"API key required for {self.llm.provider}")
        
        # Validate vector DB configuration
        if self.vector_db.provider not in ['chromadb', 'pinecone', 'weaviate']:
            errors.append(f"Unsupported vector DB provider: {self.vector_db.provider}")
        
        # Log validation errors
        if errors:
            for error in errors:
                logger.error(f"Configuration validation error: {error}")
            return False
        
        logger.info("Configuration validation passed")
        return True
    
    def get_data_directory(self) -> Path:
        """Get or create data directory for storing files"""
        data_dir = Path("data")
        data_dir.mkdir(exist_ok=True)
        return data_dir
    
    def __str__(self) -> str:
        """String representation of configuration"""
        return (f"UoZoConfig(llm={self.llm.provider}, "
                f"vector_db={self.vector_db.provider}, "
                f"threshold={self.intent.stabilization_threshold})")


# Global configuration instance
config = UoZoConfig()
