from __future__ import annotations

from dataclasses import dataclass, field

from assistant.learning.theory_engine import Theory


@dataclass(slots=True)
class Inquiry:
    inquiry_id: str
    inquiry_type: str
    question: str
    priority: float
    source_theory_id: str | None = None
    metadata: dict[str, str | float | int] = field(default_factory=dict)


class InquiryEngine:
    """
    Generates next-step scientific questions from theories and uncertainty.
    """

    def generate_from_theories(self, theories: list[Theory]) -> list[Inquiry]:
        inquiries: list[Inquiry] = []

        for index, theory in enumerate(theories, start=1):
            if theory.confidence < 0.65:
                inquiries.append(
                    Inquiry(
                        inquiry_id=f"inq-{index}",
                        inquiry_type="confidence_gap",
                        question=f"¿Qué evidencia adicional necesita la teoría '{theory.title}' para fortalecerse?",
                        priority=0.9,
                        source_theory_id=theory.theory_id,
                    )
                )
            else:
                inquiries.append(
                    Inquiry(
                        inquiry_id=f"inq-{index}",
                        inquiry_type="generalization_test",
                        question=f"¿La teoría '{theory.title}' se sostiene en otros contextos del mismo tipo?",
                        priority=0.75,
                        source_theory_id=theory.theory_id,
                    )
                )

            if theory.scope == "tool_chain_optimization":
                inquiries.append(
                    Inquiry(
                        inquiry_id=f"inq-{index}-tools",
                        inquiry_type="transferability",
                        question="¿La optimización observada en esta cadena de tools se transfiere a otras cadenas parecidas?",
                        priority=0.82,
                        source_theory_id=theory.theory_id,
                    )
                )

            if theory.scope == "plan_optimization":
                inquiries.append(
                    Inquiry(
                        inquiry_id=f"inq-{index}-plans",
                        inquiry_type="boundary_condition",
                        question="¿A partir de qué complejidad la compactación de planes deja de ayudar?",
                        priority=0.8,
                        source_theory_id=theory.theory_id,
                    )
                )

        inquiries.sort(key=lambda item: item.priority, reverse=True)
        return inquiries
