from assistant.learning.reward_engine import RewardBreakdown
from assistant.learning.task_generator import TaskGenerator as LearningTaskGenerator
from assistant.learning.trainer import Trainer as LearningTrainer
from assistant.training.task_generator import TaskGenerator as TrainingTaskGenerator
from assistant.training.trainer import Trainer as TrainingTrainer


def test_training_module_compatibility_wrappers_work():
    learning_generator = LearningTaskGenerator()
    training_generator = TrainingTaskGenerator()

    assert learning_generator.__class__.__name__ == "TaskGenerator"
    assert training_generator.__class__.__name__ == "TaskGenerator"

    learning_trainer = LearningTrainer()
    training_trainer = TrainingTrainer()

    rewards = [RewardBreakdown(1.0, 0, 0, 0, 1.0)]
    assert learning_trainer.summarize_rewards(rewards)["average_total_reward"] == 1.0
    assert training_trainer.summarize_rewards(rewards)["average_total_reward"] == 1.0
