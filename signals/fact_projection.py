from typing import List


def find_fact_token_indices(tokens: List[str], fact: str) -> List[int]:
    """
    Locate token indices that correspond to a fact span.

    This is a simple, conservative implementation suitable for Phase 3.
    """
    fact_tokens = fact.split()
    indices = []

    for i in range(len(tokens)):
        if tokens[i:i + len(fact_tokens)] == fact_tokens:
            indices.extend(range(i, i + len(fact_tokens)))

    return indices

