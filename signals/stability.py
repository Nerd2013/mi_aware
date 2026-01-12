
from core_types.signals import InternalConfidence, Stability


def determine_stability(fact_sets):
    """
    fact_sets: List[Set[str]]
    """

    unique_fact_sets = set(frozenset(fs) for fs in fact_sets)

    if len(unique_fact_sets) == 1:
        return Stability.STABLE

    intersection = set.intersection(*fact_sets)
    if intersection:
        return Stability.PARTIAL

    return Stability.UNSTABLE



def determine_internal_confidence(fact_profiles):
    """
    fact_profiles: List[FactUncertaintyProfile]
    """

    if not fact_profiles:
        return InternalConfidence.UNKNOWN

    for profile in fact_profiles:
        if profile["avg_entropy"] == "HIGH" or profile["min_margin"] == "LOW":
            return InternalConfidence.FRAGILE

    return InternalConfidence.CONFIDENT
