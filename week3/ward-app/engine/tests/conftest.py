import pytest

from ward.mcdm import load_demo_data, validate_inputs


@pytest.fixture
def raw():
    return load_demo_data()


@pytest.fixture
def validated(raw):
    frame, criteria, _ = raw
    return validate_inputs(frame, criteria, {c["key"]: c["weight"] for c in criteria})
