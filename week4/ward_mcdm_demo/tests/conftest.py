import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from data_io import load_demo_data
from validation import validate_inputs

@pytest.fixture
def raw():
    return load_demo_data()

@pytest.fixture
def validated(raw):
    frame,criteria,_=raw
    return validate_inputs(frame,criteria,{c['key']:c['weight'] for c in criteria})
