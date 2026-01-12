from dataclasses import dataclass
from typing import Optional, Dict, Any

from core_types.decision import DecisionStatus


@dataclass
class CertifiedAnswer:
    """
    Public output of the MI-aware answer engine.

    This is the ONLY object downstream systems should consume.
    """
    decision: DecisionStatus
    answer: Optional[str]

    # Human-readable explanation (safe to show to users)
    explanation: str

    # Machine-readable evidence for logging / audit / UI logic
    evidence: Dict[str, Any]

    # Suggested downstream handling (non-binding)
    policy_hint: str