"""
UoZo Living AI System

An AI framework based on intent stabilization and character-driven responses.
Built around the character 'โซ' (Zo) - "ผู้เปล่งแสงแห่งการขยายขอบเขตอันไร้สิ้นสุด"
"""

__version__ = "0.1.0"
__author__ = "Inspirafirma"
__email__ = "contact@inspirafirma.com"

from .character import CharacterZo
from .core import LivingAI
from .config import UoZoConfig

__all__ = [
    "CharacterZo",
    "LivingAI", 
    "UoZoConfig",
    "__version__",
]
