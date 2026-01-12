from typing import List
import logging

from api.certification import certify_answer
from core_types.certified_answer import CertifiedAnswer
from core_types.decision import Decision, DecisionStatus
from core_types.signals import InternalConfidence, Stability
from extraction.facts import extract_facts

from models.base import LanguageModel
from policy.decision import decide
from signals.internals import project_uncertainty_onto_facts
from signals.stability import determine_internal_confidence, determine_stability 
logger  = logging.getLogger(__name__)


def mi_aware_answer(
    *,
    question_text: str,
    question_type: str,
    model: LanguageModel,
    num_runs: int = 3,
) -> CertifiedAnswer:
    """
    Public MI-aware answer API.

    Orchestrates:
    - Phase 1: Contract enforcement
    - Phase 2: Cross-run stability
    - Phase 3: Internal signal capture
    - Phase 3C: Fact uncertainty projection
    - Phase 4: Decision rules
    """

    # -------------------------------------------------
    # Phase 1 — Contract enforcement
    # -------------------------------------------------
    if question_type != "FACT":
        decision = Decision(
        status=DecisionStatus.REJECT,
        answer_text=None,
        reason="MI-aware gate only applies to FACT questions",
        )

        return certify_answer(
            decision=decision,
            stability=Stability.UNSTABLE,
            confidence=InternalConfidence.UNKNOWN,
            facts=[],
        )
    if num_runs < 2:
        return Decision(
            status=DecisionStatus.REJECT,
            answer_text=None,
            reason="At least two independent runs are required",
        )

    # -------------------------------------------------
    # Phase 3 — Generate traces (observation only)
    # -------------------------------------------------
    traces = []
    raw_answers: List[str] = []

    for _ in range(num_runs):
        trace = model.generate_with_trace(question_text)
        traces.append(trace)

        # IMPORTANT:
        # Convert tokens back into human-readable text
        raw_answers.append(" ".join(trace.tokens))

    # -------------------------------------------------
    # Phase 2 — Fact extraction + stability
    # -------------------------------------------------
    fact_sets = [extract_facts(answer).facts for answer in raw_answers]

    stability = determine_stability(fact_sets)

    # -------------------------------------------------
    # Phase 3C — Project uncertainty onto facts
    # -------------------------------------------------
    fact_uncertainty_profiles = project_uncertainty_onto_facts(
        traces=traces,
        fact_sets=fact_sets,
    )

    confidence = determine_internal_confidence(fact_uncertainty_profiles)

    # -------------------------------------------------
    # Phase 4 — Final decision
    # -------------------------------------------------
    # return decide(
    #     stability=stability,
    #     confidence=confidence,
    #     answer_text=raw_answers[0],
    # )
    
    decision = decide(
    stability=stability,
    confidence=confidence,
    answer_text=raw_answers[0],
    )

    # Collect agreed facts for evidence
    agreed_facts = sorted(set.intersection(*fact_sets)) if fact_sets else []

    return certify_answer(
        decision=decision,
        stability=stability,
        confidence=confidence,
        facts=agreed_facts,
    )