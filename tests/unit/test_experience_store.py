from assistant.learning.experience_models import ExperienceRecord
from assistant.learning.experience_store import ExperienceStore


def test_experience_store_adds_structured_record():
    store = ExperienceStore()

    record = ExperienceRecord(
        record_id="exp-1",
        input_text="enciende la luz",
        intent="conversation",
        entities={},
        plan_steps=["respond"],
        action_result={"success": True},
        response_text="Acción completada",
        success=True,
        target_device_id="light-kitchen-01",
    )

    store.add_record(record)

    saved = store.latest_record()

    assert saved is not None
    assert saved.record_id == "exp-1"
    assert saved.success is True
    assert saved.target_device_id == "light-kitchen-01"
