from dataclasses import dataclass
    
import math
from typing import List, Tuple

from core_types.signals import FactUncertaintyProfile
from models.base import GenerationTrace


def entropy_from_logprobs(logprobs: List[float]) -> float:
    """
    logprobs: log(P(token)) values
    """
    probs = [math.exp(lp) for lp in logprobs]
    total = sum(probs)
    probs = [p / total for p in probs]

    return -sum(p * math.log(p + 1e-12) for p in probs)


def margin_from_logprobs(logprobs: List[float]) -> float:
    """
    Difference between top-1 and top-2 log-probabilities.
    """
    if len(logprobs) < 2:
        return float("inf")

    sorted_lp = sorted(logprobs, reverse=True)
    return sorted_lp[0] - sorted_lp[1]


def project_uncertainty_onto_facts(
    *,
    traces: List[GenerationTrace],
    fact_sets: List[set[str]],
) -> List[FactUncertaintyProfile]:
    """
    Phase 3C

    For each fact extracted from each run:
    - locate token indices that produced it
    - compute entropy and margin for those tokens
    - aggregate into a FactUncertaintyProfile
    """

    profiles: List[FactUncertaintyProfile] = []

    for trace, facts in zip(traces, fact_sets):
        tokens = trace.tokens
        log_probs = trace.log_probs

        for fact in facts:
            fact = fact.strip()

            # -----------------------------
            # Find token indices for this fact
            # -----------------------------
            joined = " ".join(tokens)

            # If fact text doesn't appear, skip safely
            if fact not in joined:
                continue

            # Very simple span-to-token mapping (safe for Phase 3)
            fact_tokens = fact.split()

            indices = []
            for i in range(len(tokens)):
                if tokens[i:i + len(fact_tokens)] == fact_tokens:
                    indices.extend(range(i, i + len(fact_tokens)))

            if not indices:
                continue

            # -----------------------------
            # Compute MI signals over token indices
            # -----------------------------
            entropies = []
            margins = []

            for idx in indices:
                alternatives = trace.log_probs[idx]

                # alternatives = [(token, logprob), ...]
                logprob_values = [lp for _, lp in alternatives]

                entropies.append(entropy_from_logprobs(logprob_values))
                margins.append(margin_from_logprobs(logprob_values))

            # -----------------------------
            # Aggregate into fact-level profile
            # -----------------------------
            profiles.append(
                FactUncertaintyProfile(
                    fact=fact,
                    avg_entropy=sum(entropies) / len(entropies),
                    min_margin=min(margins),
                )
            )

    return profiles