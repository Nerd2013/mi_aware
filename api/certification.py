from core_types.certified_answer import CertifiedAnswer
from core_types.decision import Decision, DecisionStatus
from core_types.signals import Stability, InternalConfidence


def certify_answer(
    *,
    decision: Decision,
    stability: Stability,
    confidence: InternalConfidence,
    facts: list[str],
) -> CertifiedAnswer:
    """
    Phase 5: Convert internal Decision into a reusable CertifiedAnswer.
    """

    # -----------------------------
    # Policy hint (non-binding)
    # -----------------------------
    if decision.status == DecisionStatus.TRUST:
        policy_hint = "allow"
    elif decision.status == DecisionStatus.QUALIFY:
        policy_hint = "allow_with_disclaimer"
    else:
        policy_hint = "block"

    # -----------------------------
    # Evidence payload
    # -----------------------------
    evidence = {
        "stability": stability.value,
        "confidence": confidence.value,
        "facts": facts,
    }

    return CertifiedAnswer(
        decision=decision.status,
        answer=decision.answer_text,
        explanation=decision.reason,
        evidence=evidence,
        policy_hint=policy_hint,
    )