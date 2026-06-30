from abc import ABC, abstractmethod
from typing import List
from src.schema import RawProfile

class BaseExtractor(ABC):
    @abstractmethod
    def extract(self, source_path: str) -> List[RawProfile]:
        pass
