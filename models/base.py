from typing import List, Tuple
from dataclasses import dataclass


@dataclass
class GenerationTrace:
    """
    Represents ONE model generation with internal signals.
    """
    tokens: List[str]
    log_probs: List[List[Tuple[str, float]]]
    # Each entry:
    #   log_probs[i] = [(token, logprob), ...] alternatives
    #   considered when producing tokens[i]


class LanguageModel:
    """
    Phase 3 interface.

    Any model (real or mock) must implement this.
    """

    def generate_with_trace(self, prompt: str) -> GenerationTrace:
        """
        Generate a response AND expose token-level uncertainty.

        This is the only required method from Phase 3 onward.
        """
        raise NotImplementedError