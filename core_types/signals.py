from enum import Enum
from dataclasses import dataclass
from typing import Optional


class Stability(Enum):
    STABLE = "stable"
    PARTIAL = "partial"
    UNSTABLE = "unstable"
    
class InternalConfidence(Enum):
    CONFIDENT = "confident"
    FRAGILE = "fragile"
    UNKNOWN = "unknown"


@dataclass
class FactUncertaintyProfile:
    fact: str
    avg_entropy: float
    min_margin: float
    