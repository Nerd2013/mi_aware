from api.certification import certify_answer
from core_types.decision import Decision, DecisionStatus
from core_types.signals import Stability, InternalConfidence
from core_types.certified_answer import CertifiedAnswer


def test_trust_certification():
    decision = Decision(
        status=DecisionStatus.TRUST,
        answer_text="The iPhone was released in 2007.",
        reason="Stable and internally confident",
    )

    certified = certify_answer(
        decision=decision,
        stability=Stability.STABLE,
        confidence=InternalConfidence.CONFIDENT,
        facts=["2007"],
    )

    assert isinstance(certified, CertifiedAnswer)
    assert certified.decision == DecisionStatus.TRUST
    assert certified.answer == "The iPhone was released in 2007."
    assert certified.policy_hint == "allow"
    assert certified.evidence["stability"] == "stable"
    assert certified.evidence["confidence"] == "confident"
    
    
def test_qualify_certification():
    decision = Decision(
        status=DecisionStatus.QUALIFY,
        answer_text="The iPhone was released in 2007.",
        reason="Internal confidence unavailable",
    )

    certified = certify_answer(
        decision=decision,
        stability=Stability.STABLE,
        confidence=InternalConfidence.UNKNOWN,
        facts=["2007"],
    )

    assert certified.decision == DecisionStatus.QUALIFY
    assert certified.policy_hint == "allow_with_disclaimer"
    assert certified.answer is not None
    assert "confidence unavailable" in certified.explanation.lower()
    
    
def test_reject_certification():
    decision = Decision(
        status=DecisionStatus.REJECT,
        answer_text=None,
        reason="Unstable facts across runs",
    )

    certified = certify_answer(
        decision=decision,
        stability=Stability.UNSTABLE,
        confidence=InternalConfidence.FRAGILE,
        facts=[],
    )

    assert certified.decision == DecisionStatus.REJECT
    assert certified.answer is None
    assert certified.policy_hint == "block"


def test_evidence_structure():
    decision = Decision(
        status=DecisionStatus.QUALIFY,
        answer_text="Some answer",
        reason="Partial agreement",
    )

    certified = certify_answer(
        decision=decision,
        stability=Stability.PARTIAL,
        confidence=InternalConfidence.CONFIDENT,
        facts=["2007", "September"],
    )

    evidence = certified.evidence

    assert isinstance(evidence, dict)
    assert evidence["stability"] == "partial"
    assert evidence["confidence"] == "confident"
    assert evidence["facts"] == ["2007", "September"]
    