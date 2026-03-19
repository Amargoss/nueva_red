from __future__ import annotations

from dataclasses import dataclass

from assistant.genome.task_genome import TaskGenome
from assistant.learning.experiment_evaluator import ExperimentEvaluation
from assistant.learning.experiment_runner import ExperimentResult
from assistant.learning.hypothesis_models import Hypothesis
from assistant.learning.inquiry_engine import Inquiry, InquiryEngine
from assistant.learning.principle_library import Principle, PrincipleLibrary
from assistant.learning.theory_engine import Theory, TheoryEngine
from assistant.learning.theory_validator import TheoryValidationResult, TheoryValidator
from assistant.planning.meta_heuristics.meta_selector import MetaHeuristicSelector


@dataclass(slots=True)
class AbstractReasoningResult:
    theories: list[Theory]
    inquiries: list[Inquiry]
    principles: list[Principle]
    meta_strategy: object
    validations: list[TheoryValidationResult]


class AbstractReasoningLoop:
    def __init__(
        self,
        *,
        theory_engine: TheoryEngine | None = None,
        inquiry_engine: InquiryEngine | None = None,
        principle_library: PrincipleLibrary | None = None,
        theory_validator: TheoryValidator | None = None,
        meta_selector: MetaHeuristicSelector | None = None,
    ) -> None:
        self.theory_engine = theory_engine or TheoryEngine()
        self.inquiry_engine = inquiry_engine or InquiryEngine()
        self.principle_library = principle_library or PrincipleLibrary()
        self.theory_validator = theory_validator or TheoryValidator()
        self.meta_selector = meta_selector or MetaHeuristicSelector()

    def run(
        self,
        *,
        genome: TaskGenome,
        hypotheses: list[Hypothesis],
        experiment_results: list[ExperimentResult],
        evaluations: list[ExperimentEvaluation],
    ) -> AbstractReasoningResult:
        theories = self.theory_engine.build(
            hypotheses=hypotheses,
            experiment_results=experiment_results,
            evaluations=evaluations,
        )

        inquiries = self.inquiry_engine.generate_from_theories(theories)

        principles: list[Principle] = []
        validations: list[TheoryValidationResult] = []

        for theory in theories:
            extracted = self.principle_library.extract_from_theory(theory)
            for principle in extracted:
                self.principle_library.add(principle)
            principles.extend(extracted)

            validations.append(
                self.theory_validator.validate(
                    theory=theory,
                    evaluations=evaluations,
                )
            )

        meta_strategy = self.meta_selector.apply(
            genome=genome,
            theories=theories,
        )

        return AbstractReasoningResult(
            theories=theories,
            inquiries=inquiries,
            principles=principles,
            meta_strategy=meta_strategy,
            validations=validations,
        )
