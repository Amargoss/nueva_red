from __future__ import annotations

from dataclasses import dataclass

from assistant.curiosity.pattern_detector import DetectedPattern, PatternDetector
from assistant.curiosity.question_generator import CuriosityQuestion, QuestionGenerator
from assistant.learning.experiment_evaluator import ExperimentEvaluation, ExperimentEvaluator
from assistant.learning.experiment_runner import ExperimentResult, ExperimentRunner
from assistant.learning.experience_models import ExperienceRecord
from assistant.learning.hypothesis_engine import HypothesisEngine
from assistant.learning.hypothesis_models import Hypothesis
from assistant.learning.hypothesis_store import HypothesisStore
from assistant.learning.reflection_engine import ReflectionEngine, ReflectionInsight
from assistant.memory.experiment_memory import ExperimentMemory
from assistant.memory.hypothesis_memory import HypothesisMemory


@dataclass(slots=True)
class CuriosityCycleResult:
    patterns: list[DetectedPattern]
    questions: list[CuriosityQuestion]
    hypotheses: list[Hypothesis]
    experiments: list[ExperimentResult]
    evaluations: list[ExperimentEvaluation]
    insights: list[ReflectionInsight]


class CuriosityEngine:
    def __init__(
        self,
        *,
        pattern_detector: PatternDetector | None = None,
        question_generator: QuestionGenerator | None = None,
        hypothesis_engine: HypothesisEngine | None = None,
        hypothesis_store: HypothesisStore | None = None,
        experiment_runner: ExperimentRunner | None = None,
        experiment_evaluator: ExperimentEvaluator | None = None,
        experiment_memory: ExperimentMemory | None = None,
        hypothesis_memory: HypothesisMemory | None = None,
        reflection_engine: ReflectionEngine | None = None,
    ) -> None:
        self.pattern_detector = pattern_detector or PatternDetector()
        self.question_generator = question_generator or QuestionGenerator()
        self.hypothesis_engine = hypothesis_engine or HypothesisEngine()
        self.hypothesis_store = hypothesis_store or HypothesisStore()
        self.experiment_runner = experiment_runner or ExperimentRunner()
        self.experiment_evaluator = experiment_evaluator or ExperimentEvaluator()
        self.experiment_memory = experiment_memory or ExperimentMemory()
        self.hypothesis_memory = hypothesis_memory or HypothesisMemory()
        self.reflection_engine = reflection_engine or ReflectionEngine()

    def investigate(self, records: list[ExperienceRecord]) -> CuriosityCycleResult:
        patterns = self.pattern_detector.detect(records)
        questions = self.question_generator.generate(patterns)
        hypotheses = self.hypothesis_engine.generate(questions)

        for hypothesis in hypotheses:
            self.hypothesis_store.add(hypothesis)
            self.hypothesis_memory.add(hypothesis)

        experiments: list[ExperimentResult] = []
        evaluations: list[ExperimentEvaluation] = []
        insights: list[ReflectionInsight] = []

        for hypothesis in hypotheses:
            result = self.experiment_runner.run(
                hypothesis=hypothesis,
                records=records,
            )
            evaluation = self.experiment_evaluator.evaluate(result)

            if evaluation.verdict == "confirmed":
                self.hypothesis_store.update_status(hypothesis.hypothesis_id, "confirmed")
                hypothesis.status = "confirmed"
            elif evaluation.verdict == "rejected":
                self.hypothesis_store.update_status(hypothesis.hypothesis_id, "rejected")
                hypothesis.status = "rejected"
            else:
                self.hypothesis_store.update_status(hypothesis.hypothesis_id, "inconclusive")
                hypothesis.status = "inconclusive"

            self.experiment_memory.add(result)

            reflective_insights = self.reflection_engine.reflect_on_experiment(
                hypothesis=hypothesis,
                result=result,
                evaluation=evaluation,
            )

            experiments.append(result)
            evaluations.append(evaluation)
            insights.extend(reflective_insights)

        return CuriosityCycleResult(
            patterns=patterns,
            questions=questions,
            hypotheses=hypotheses,
            experiments=experiments,
            evaluations=evaluations,
            insights=insights,
        )
