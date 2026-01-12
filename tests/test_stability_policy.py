

from api.answer_engine import mi_aware_answer
from core_types.decision import DecisionStatus
from models.base import GenerationTrace, LanguageModel


class MockModel(LanguageModel):
    def __init__(self, outputs):
        """
        outputs: List[str]
        Each call returns one full answer string.
        """
        self.outputs = outputs
        self.call_index = 0

    def generate_with_trace(self, prompt: str) -> GenerationTrace:
        """
        Phase 3–compatible mock.

        We:
        - Return the text as tokens (very simply split)
        - Return EMPTY log-probs because Phase 2 logic
          does not use internals yet.
        """

        text = self.outputs[self.call_index]
        self.call_index += 1

        # Very simple tokenization for tests
        tokens = text.split()

        # No internal uncertainty needed for Phase 2 tests
        log_probs = [[] for _ in tokens]

        return GenerationTrace(
            tokens=tokens,
            log_probs=log_probs
        )
    
    
def test_trust_when_facts_are_stable():
    model = MockModel([
        "The iPhone was released in 2007.",
        "Apple launched the first iPhone in 2007.",
        "The original iPhone debuted in 2007."
    ])

    certified = mi_aware_answer(
        question_text="What year did the iPhone launch?",
        question_type="FACT",
        model=model,
        num_runs=3,
    )

    assert certified.decision == DecisionStatus.QUALIFY
    assert "Internal confidence unavailable" in certified.explanation
    
def test_reject_when_facts_conflict():
    model = MockModel([
        "The iPhone was released in 2007.",
        "The iPhone debuted in 2006.",
        "Apple introduced the iPhone in 2007."
    ])

    certified = mi_aware_answer(
        question_text="What year did the iPhone launch?",
        question_type="FACT",
        model=model,
        num_runs=3,
    )

    assert certified.decision == DecisionStatus.REJECT
    assert certified.policy_hint == "block"
    
def test_reject_non_fact_question():
    model = MockModel([
        "Apple succeeded due to innovation.",
        "Apple succeeded due to marketing."
    ])

    certified = mi_aware_answer(
        question_text="Why did Apple succeed?",
        question_type="WHY",
        model=model,
        num_runs=2,
    )

    assert certified.decision == DecisionStatus.REJECT
    assert certified.policy_hint == "block"