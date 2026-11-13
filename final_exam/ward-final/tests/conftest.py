"""Shared fixtures. Outputs (database, reports, outbox) go to a temporary folder, never into the project.
The optional photo/voice models are off, so the tests are fast and deterministic."""
import os
import tempfile

os.environ.setdefault("WARD_OUTPUT_DIR", tempfile.mkdtemp(prefix="ward-tests-"))

import pytest  # noqa: E402

from ward import WardSystem, load_scenarios, raw_from_scenario  # noqa: E402
from ward import config  # noqa: E402


@pytest.fixture(scope="session")
def demo():
    """E1–E5 run in order with their feedback, as in the live demo."""
    system = WardSystem(db_path=config.OUTPUT_DIR / "tests.db")
    system.reset()
    cycles, feedback = {}, {}
    for sc in load_scenarios():
        cycles[sc["id"]] = system.run(raw_from_scenario(sc))
        if sc.get("feedback"):
            feedback[sc["id"]] = system.feedback(cycles[sc["id"]].action, **sc["feedback"])
    return system, cycles, feedback
