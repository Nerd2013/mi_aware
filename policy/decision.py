from typing import Optional

from core_types.decision import Decision, DecisionStatus
from core_types.signals import InternalConfidence, Stability


def decide(
    *,
    stability: Stability,
    confidence: InternalConfidence,
    answer_text: Optional[str]=None,
) -> Decision:

    # -------------------------
    # Rule 1 — Hard Reject
    # -------------------------
    if stability == Stability.UNSTABLE:
        return Decision(
            status=DecisionStatus.REJECT,
            answer_text=None,
            reason="Unstable facts across independent runs",
        )

    # -------------------------
    # Rule 2 — Soft Reject
    # -------------------------
    if stability == Stability.PARTIAL and confidence == InternalConfidence.FRAGILE:
        return Decision(
            status=DecisionStatus.REJECT,
            answer_text=None,
            reason="Partial agreement with high internal uncertainty",
        )

    # -------------------------
    # Rule 3 — Illusion of Stability
    # -------------------------
    if stability == Stability.STABLE and confidence == InternalConfidence.FRAGILE:
        return Decision(
            status=DecisionStatus.QUALIFY,
            answer_text=answer_text,
            reason="Stable facts but internally fragile confidence",
        )

    # -------------------------
    # Rule 4 — Partial but Confident
    # -------------------------
    if stability == Stability.PARTIAL and confidence == InternalConfidence.CONFIDENT:
        return Decision(
            status=DecisionStatus.QUALIFY,
            answer_text=answer_text,
            reason="Partial factual agreement with strong internal confidence",
        )

    # -------------------------
    # Rule 5 — Strong Trust
    # -------------------------
    if stability == Stability.STABLE and confidence == InternalConfidence.CONFIDENT:
        return Decision(
            status=DecisionStatus.TRUST,
            answer_text=answer_text,
            reason="Stable and internally confident across runs",
        )

    # -------------------------
    # Rule 6 — Conservative Default
    # -------------------------
    return Decision(
        status=DecisionStatus.QUALIFY,
        answer_text=answer_text,
        reason="Internal confidence unavailable; conservative qualification applied",
    )