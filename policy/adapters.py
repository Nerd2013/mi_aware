from core_types.certified_answer import CertifiedAnswer
from core_types.decision import DecisionStatus


def chatbot_policy(certified: CertifiedAnswer) -> str:
    """
    How a chatbot should present the answer.
    """
    if certified.decision == DecisionStatus.TRUST:
        return certified.answer

    if certified.decision == DecisionStatus.QUALIFY:
        return f"{certified.answer}\n\n⚠️ Note: This answer may be incomplete or uncertain."

    return "I'm not confident enough to answer that reliably."


def api_policy(certified: CertifiedAnswer) -> dict:
    """
    How an API should return the answer.
    """
    return {
        "decision": certified.decision.value,
        "answer": certified.answer,
        "explanation": certified.explanation,
        "evidence": certified.evidence,
    }


def strict_policy(certified: CertifiedAnswer) -> str:
    """
    For regulated systems (finance, medical, etc.)
    """
    if certified.decision != DecisionStatus.TRUST:
        raise ValueError("Answer not trusted")

    return certified.answer