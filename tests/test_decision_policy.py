
from core_types.decision import DecisionStatus
from core_types.signals import InternalConfidence, Stability
from policy.decision import decide


def test_unstable_always_rejects():
    decision = decide(
        stability=Stability.UNSTABLE,
        confidence=InternalConfidence.CONFIDENT,
        answer_text="Some answer"
    )

    assert decision.status == DecisionStatus.REJECT
    assert decision.answer_text is None
    
    
def test_partial_and_fragile_rejects():
    decision = decide(
        stability=Stability.PARTIAL,
        confidence=InternalConfidence.FRAGILE,
        answer_text="Some answer"
    )

    assert decision.status == DecisionStatus.REJECT
    assert decision.answer_text is None

def test_stable_but_fragile_qualifies():
    decision = decide(
        stability=Stability.STABLE,
        confidence=InternalConfidence.FRAGILE,
        answer_text="The iPhone launched in 2007."
    )

    assert decision.status == DecisionStatus.QUALIFY
    assert decision.answer_text is not None

def test_partial_but_confident_qualifies():
    decision = decide(
        stability=Stability.PARTIAL,
        confidence=InternalConfidence.CONFIDENT,
        answer_text="The iPhone launched in 2007."
    )

    assert decision.status == DecisionStatus.QUALIFY
    

def test_stable_and_confident_trusts():
    decision = decide(
        stability=Stability.STABLE,
        confidence=InternalConfidence.CONFIDENT,
        answer_text="The iPhone launched in 2007."
    )

    assert decision.status == DecisionStatus.TRUST
    

def test_unknown_confidence_qualifies():
    decision = decide(
        stability=Stability.STABLE,
        confidence=InternalConfidence.UNKNOWN,
        answer_text="The iPhone launched in 2007."
    )

    assert decision.status == DecisionStatus.QUALIFY