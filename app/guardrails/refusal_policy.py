from dataclasses import dataclass
from app.config import get_settings
from app.guardrails.output_schema import AnswerResponse


@dataclass
class RefusalDecision:
    refused: bool
    reason: str


def check_confidence(answer: AnswerResponse) -> RefusalDecision:
    settings = get_settings()

    if answer.refused:
        return RefusalDecision(refused=True, reason=answer.reason or "Answer refused by generator.")

    if answer.answer is None:
        return RefusalDecision(refused=True, reason="No answer generated.")

    if answer.confidence < settings.confidence_threshold:
        return RefusalDecision(
            refused=True,
            reason=f"Confidence score {answer.confidence:.2f} below threshold {settings.confidence_threshold}.",
        )

    if not answer.sources:
        return RefusalDecision(refused=True, reason="No sources cited in the answer.")

    return RefusalDecision(refused=False, reason="")
