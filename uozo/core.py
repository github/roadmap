"""
Core functionality for UoZo Living AI System

This module contains the enhanced LivingAI class with improved error handling,
memory management, and integration points for LLM and vector database systems.
"""

import asyncio
import datetime
import json
import uuid
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, asdict
from pathlib import Path
from loguru import logger

from .character import CharacterZo
from .config import config


@dataclass
class Intent:
    """Data structure for representing user intents"""
    id: str
    text: str
    timestamp: datetime.datetime
    user_id: Optional[str] = None
    emotion: Optional[str] = None
    sentiment_score: Optional[float] = None
    classification: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class Response:
    """Data structure for AI responses"""
    id: str
    intent_ids: List[str]
    text: str
    timestamp: datetime.datetime
    character_state: str
    confidence: float = 0.0
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class MemoryEntry:
    """Data structure for memory entries"""
    id: str
    timestamp: datetime.datetime
    intent: Intent
    response: Response
    emotional_context: Optional[Dict[str, Any]] = None
    tags: Optional[List[str]] = None


class IntentProcessor:
    """Handles intent processing and classification"""
    
    def __init__(self):
        self.emotion_analyzer = None
        self.intent_classifier = None
        self._initialize_processors()
    
    def _initialize_processors(self) -> None:
        """Initialize emotion and intent processing components"""
        if config.emotional.enable_sentiment_analysis:
            try:
                if config.emotional.sentiment_model == "textblob":
                    from textblob import TextBlob
                    self.emotion_analyzer = TextBlob
                    logger.info("Initialized TextBlob sentiment analyzer")
                # Add other sentiment analyzers here
            except ImportError as e:
                logger.warning(f"Failed to initialize sentiment analyzer: {e}")
    
    async def process_intent(self, intent_text: str, user_id: Optional[str] = None) -> Intent:
        """Process raw intent text into structured Intent object"""
        intent_id = str(uuid.uuid4())
        timestamp = datetime.datetime.now()
        
        # Analyze emotion and sentiment
        emotion, sentiment_score = await self._analyze_emotion(intent_text)
        
        # Classify intent type
        classification = await self._classify_intent(intent_text)
        
        return Intent(
            id=intent_id,
            text=intent_text,
            timestamp=timestamp,
            user_id=user_id,
            emotion=emotion,
            sentiment_score=sentiment_score,
            classification=classification,
            metadata={"processed_at": timestamp.isoformat()}
        )
    
    async def _analyze_emotion(self, text: str) -> tuple[Optional[str], Optional[float]]:
        """Analyze emotion and sentiment from text"""
        if not self.emotion_analyzer:
            return None, None
        
        try:
            if config.emotional.sentiment_model == "textblob":
                blob = self.emotion_analyzer(text)
                sentiment_score = blob.sentiment.polarity
                
                # Simple emotion mapping based on sentiment
                if sentiment_score > 0.3:
                    emotion = "positive"
                elif sentiment_score < -0.3:
                    emotion = "negative"
                else:
                    emotion = "neutral"
                
                return emotion, sentiment_score
        except Exception as e:
            logger.error(f"Error analyzing emotion: {e}")
        
        return None, None
    
    async def _classify_intent(self, text: str) -> Optional[str]:
        """Classify intent type from text"""
        if not config.intent.enable_intent_classification:
            return None
        
        # Simple rule-based classification (can be enhanced with ML models)
        text_lower = text.lower()
        
        if any(word in text_lower for word in ["?", "ไง", "อย่างไร", "ทำไม"]):
            return "question"
        elif any(word in text_lower for word in ["ช่วย", "ทำ", "สร้าง", "แก้"]):
            return "request"
        elif any(word in text_lower for word in ["เศร้า", "โกรธ", "ดีใจ", "รู้สึก"]):
            return "emotional"
        else:
            return "general"


class MemoryManager:
    """Enhanced memory management with rotation and persistence"""
    
    def __init__(self):
        self.memory_entries: List[MemoryEntry] = []
        self.memory_file = Path(config.memory.memory_file_path)
        self.memory_file.parent.mkdir(parents=True, exist_ok=True)
        self._load_memory()
    
    def _load_memory(self) -> None:
        """Load existing memory from file"""
        if not self.memory_file.exists():
            logger.info("No existing memory file found, starting fresh")
            return
        
        try:
            with open(self.memory_file, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        entry_data = json.loads(line)
                        memory_entry = self._deserialize_memory_entry(entry_data)
                        if memory_entry:
                            self.memory_entries.append(memory_entry)
            
            logger.info(f"Loaded {len(self.memory_entries)} memory entries")
        except Exception as e:
            logger.error(f"Error loading memory: {e}")
    
    def _deserialize_memory_entry(self, data: Dict[str, Any]) -> Optional[MemoryEntry]:
        """Deserialize memory entry from JSON data"""
        try:
            # Parse timestamps
            intent_data = data['intent']
            response_data = data['response']
            
            intent_data['timestamp'] = datetime.datetime.fromisoformat(intent_data['timestamp'])
            response_data['timestamp'] = datetime.datetime.fromisoformat(response_data['timestamp'])
            data['timestamp'] = datetime.datetime.fromisoformat(data['timestamp'])
            
            # Create objects
            intent = Intent(**intent_data)
            response = Response(**response_data)
            
            return MemoryEntry(
                id=data['id'],
                timestamp=data['timestamp'],
                intent=intent,
                response=response,
                emotional_context=data.get('emotional_context'),
                tags=data.get('tags')
            )
        except Exception as e:
            logger.error(f"Error deserializing memory entry: {e}")
            return None
    
    def add_memory(self, intent: Intent, response: Response, 
                   emotional_context: Optional[Dict[str, Any]] = None) -> None:
        """Add new memory entry"""
        memory_entry = MemoryEntry(
            id=str(uuid.uuid4()),
            timestamp=datetime.datetime.now(),
            intent=intent,
            response=response,
            emotional_context=emotional_context,
            tags=self._generate_tags(intent, response)
        )
        
        self.memory_entries.append(memory_entry)
        self._persist_memory_entry(memory_entry)
        self._rotate_memory_if_needed()
    
    def _generate_tags(self, intent: Intent, response: Response) -> List[str]:
        """Generate tags for memory entry"""
        tags = []
        
        if intent.emotion:
            tags.append(f"emotion:{intent.emotion}")
        
        if intent.classification:
            tags.append(f"intent:{intent.classification}")
        
        if intent.sentiment_score is not None:
            if intent.sentiment_score > 0.3:
                tags.append("sentiment:positive")
            elif intent.sentiment_score < -0.3:
                tags.append("sentiment:negative")
            else:
                tags.append("sentiment:neutral")
        
        return tags
    
    def _persist_memory_entry(self, memory_entry: MemoryEntry) -> None:
        """Persist single memory entry to file"""
        try:
            # Convert to serializable format
            entry_dict = asdict(memory_entry)
            entry_dict['timestamp'] = memory_entry.timestamp.isoformat()
            entry_dict['intent']['timestamp'] = memory_entry.intent.timestamp.isoformat()
            entry_dict['response']['timestamp'] = memory_entry.response.timestamp.isoformat()
            
            with open(self.memory_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(entry_dict, ensure_ascii=False) + '\n')
        except Exception as e:
            logger.error(f"Error persisting memory entry: {e}")
    
    def _rotate_memory_if_needed(self) -> None:
        """Rotate memory if it exceeds maximum entries"""
        if len(self.memory_entries) > config.memory.max_memory_entries:
            # Remove oldest entries
            entries_to_remove = len(self.memory_entries) - config.memory.max_memory_entries
            self.memory_entries = self.memory_entries[entries_to_remove:]
            
            # Rewrite memory file
            self._rewrite_memory_file()
            logger.info(f"Rotated memory, removed {entries_to_remove} old entries")
    
    def _rewrite_memory_file(self) -> None:
        """Rewrite entire memory file with current entries"""
        try:
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                for entry in self.memory_entries:
                    entry_dict = asdict(entry)
                    entry_dict['timestamp'] = entry.timestamp.isoformat()
                    entry_dict['intent']['timestamp'] = entry.intent.timestamp.isoformat()
                    entry_dict['response']['timestamp'] = entry.response.timestamp.isoformat()
                    f.write(json.dumps(entry_dict, ensure_ascii=False) + '\n')
        except Exception as e:
            logger.error(f"Error rewriting memory file: {e}")
    
    def search_memory(self, query: str, limit: int = 10) -> List[MemoryEntry]:
        """Search memory entries by text content"""
        results = []
        query_lower = query.lower()
        
        for entry in reversed(self.memory_entries):  # Search newest first
            if (query_lower in entry.intent.text.lower() or 
                query_lower in entry.response.text.lower()):
                results.append(entry)
                if len(results) >= limit:
                    break
        
        return results


class LivingAI:
    """
    Enhanced Living AI system with improved error handling and integration capabilities
    
    This is the core class that orchestrates intent processing, memory management,
    and response generation using the character 'โซ' (Zo).
    """
    
    def __init__(self, character: Optional[CharacterZo] = None):
        """Initialize the Living AI system"""
        self.identity = character or CharacterZo()
        self.intent_buffer: List[Intent] = []
        self.is_ready = False
        self.session_id = str(uuid.uuid4())
        
        # Initialize components
        self.intent_processor = IntentProcessor()
        self.memory_manager = MemoryManager()
        
        # LLM integration placeholder
        self.llm_client = None
        self.vector_store = None
        
        # State tracking
        self.last_activity = datetime.datetime.now()
        self.total_intents_processed = 0
        self.total_responses_generated = 0
        
        logger.info(f"Initialized LivingAI with session {self.session_id}")
    
    async def receive_intent(self, intent_text: str, user_id: Optional[str] = None) -> str:
        """
        Receive and process user intent
        
        Args:
            intent_text: Raw intent text from user
            user_id: Optional user identifier
            
        Returns:
            Acknowledgment message
        """
        try:
            # Process the intent
            intent = await self.intent_processor.process_intent(intent_text, user_id)
            
            # Add to buffer
            self.intent_buffer.append(intent)
            self.total_intents_processed += 1
            self.last_activity = datetime.datetime.now()
            
            # Log the received intent
            logger.info(f"Received intent: {intent.id} - {intent.text[:50]}...")
            
            # Generate acknowledgment based on character
            acknowledgment = self.identity.get_response_pattern("listening")
            
            # Check if we should respond with empathy
            if intent.emotion and self.identity.should_respond_with_empathy(intent.emotion):
                acknowledgment = f"{acknowledgment} ผมรู้สึกถึงอารมณ์ที่คุณกำลังผ่านอยู่"
            
            return f"[{self.identity.profile.name}]: {acknowledgment}"
            
        except Exception as e:
            logger.error(f"Error receiving intent: {e}")
            return f"[{self.identity.profile.name}]: ขออภัย เกิดข้อผิดพลาดในการรับฟังเจตนาของคุณ"
    
    async def stabilize(self) -> bool:
        """
        Check if intents have stabilized and are ready for response generation
        
        Returns:
            True if ready to emit response, False otherwise
        """
        try:
            # Clean up expired intents
            await self._cleanup_expired_intents()
            
            # Check stabilization threshold
            if len(self.intent_buffer) >= config.intent.stabilization_threshold:
                self.is_ready = True
                logger.info(f"Intent stabilization achieved with {len(self.intent_buffer)} intents")
                return True
            else:
                logger.debug(f"Intent stabilization in progress: {len(self.intent_buffer)}/{config.intent.stabilization_threshold}")
                return False
                
        except Exception as e:
            logger.error(f"Error during stabilization: {e}")
            return False
    
    async def _cleanup_expired_intents(self) -> None:
        """Remove expired intents from buffer"""
        current_time = datetime.datetime.now()
        timeout_seconds = config.intent.intent_timeout_seconds
        
        self.intent_buffer = [
            intent for intent in self.intent_buffer
            if (current_time - intent.timestamp).total_seconds() < timeout_seconds
        ]
    
    async def emit_existence(self) -> Optional[str]:
        """
        Generate and emit AI response based on stabilized intents
        
        Returns:
            Generated response text or None if not ready
        """
        if not self.is_ready:
            return None
        
        try:
            # Combine intents for processing
            combined_intent_text = self._combine_intents()
            intent_ids = [intent.id for intent in self.intent_buffer]
            
            # Generate response (placeholder for LLM integration)
            response_text = await self._generate_response(combined_intent_text)
            
            # Create response object
            response = Response(
                id=str(uuid.uuid4()),
                intent_ids=intent_ids,
                text=response_text,
                timestamp=datetime.datetime.now(),
                character_state="existence_emitted",
                confidence=0.8,  # Placeholder confidence score
                metadata={
                    "session_id": self.session_id,
                    "intents_count": len(self.intent_buffer)
                }
            )
            
            # Store in memory
            for intent in self.intent_buffer:
                emotional_context = {
                    "user_emotion": intent.emotion,
                    "sentiment_score": intent.sentiment_score,
                    "character_empathy": self.identity.get_emotional_state("compassion")
                }
                self.memory_manager.add_memory(intent, response, emotional_context)
            
            # Reset state
            self.intent_buffer.clear()
            self.is_ready = False
            self.total_responses_generated += 1
            self.last_activity = datetime.datetime.now()
            
            logger.info(f"Generated response: {response.id}")
            return f"[{self.identity.profile.name}]: {response_text}"
            
        except Exception as e:
            logger.error(f"Error emitting existence: {e}")
            return f"[{self.identity.profile.name}]: ขออภัย เกิดข้อผิดพลาดในการตอบสนอง"
    
    def _combine_intents(self) -> str:
        """Combine multiple intents into a single text for processing"""
        intent_texts = [intent.text for intent in self.intent_buffer]
        return " + ".join(intent_texts)
    
    async def _generate_response(self, combined_intent: str) -> str:
        """
        Generate response using LLM integration
        
        This is a placeholder for actual LLM integration.
        In the full implementation, this would:
        1. Use the character prompt
        2. Retrieve relevant context from vector store (RAG)
        3. Call the LLM API
        4. Process and return the response
        """
        # Placeholder response generation
        character_response = f"เปล่งแรงแห่งการดำรงอยู่: '{combined_intent}'"
        
        # Add character-specific elements
        if any(intent.emotion == "negative" for intent in self.intent_buffer):
            character_response += " ผมเข้าใจความรู้สึกที่คุณกำลังผ่านอยู่ และพร้อมที่จะรับฟังอย่างลึกซึ้ง"
        
        return character_response
    
    def get_status(self) -> Dict[str, Any]:
        """Get current system status"""
        return {
            "session_id": self.session_id,
            "character_name": self.identity.profile.name,
            "is_ready": self.is_ready,
            "intent_buffer_size": len(self.intent_buffer),
            "stabilization_threshold": config.intent.stabilization_threshold,
            "total_intents_processed": self.total_intents_processed,
            "total_responses_generated": self.total_responses_generated,
            "last_activity": self.last_activity.isoformat(),
            "memory_entries": len(self.memory_manager.memory_entries)
        }
    
    def search_memory(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search memory and return serializable results"""
        memory_results = self.memory_manager.search_memory(query, limit)
        
        return [
            {
                "id": entry.id,
                "timestamp": entry.timestamp.isoformat(),
                "intent_text": entry.intent.text,
                "response_text": entry.response.text,
                "emotion": entry.intent.emotion,
                "sentiment_score": entry.intent.sentiment_score,
                "tags": entry.tags
            }
            for entry in memory_results
        ]
    
    async def reset_session(self) -> None:
        """Reset the current session"""
        self.intent_buffer.clear()
        self.is_ready = False
        self.session_id = str(uuid.uuid4())
        self.last_activity = datetime.datetime.now()
        logger.info(f"Reset session to {self.session_id}")
    
    def __str__(self) -> str:
        """String representation of the Living AI"""
        return (f"LivingAI(character={self.identity.profile.name}, "
                f"session={self.session_id[:8]}, "
                f"ready={self.is_ready})")
    
    def __repr__(self) -> str:
        """Detailed string representation"""
        return (f"LivingAI(character='{self.identity.profile.name}', "
                f"session='{self.session_id}', "
                f"buffer_size={len(self.intent_buffer)}, "
                f"ready={self.is_ready})")
