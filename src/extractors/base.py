from abc import ABC, abstractmethod
from typing import List, Dict, Any
from src.schema import RawProfile

class BaseExtractor(ABC):
    """Base class for all source extractors."""
    
    @abstractmethod
    def extract(self, source_path: str) -> List[RawProfile]:
        """Reads a file and returns a list of RawProfiles extracted from it."""
        pass
