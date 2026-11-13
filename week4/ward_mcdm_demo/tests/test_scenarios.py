import json
from pathlib import Path
import pandas as pd
from io import StringIO
from streamlit.testing.v1 import AppTest
from data_io import export_json,export_csv
from model import run_analysis

APP=Path(__file__).resolve().parents[1]/'app.py'

def test_exports(validated,raw):
    b=run_analysis(validated,raw[2][0]);payload=json.loads(export_json(b))
    assert payload['policy_version']=='ward-mcdm-v1'
    assert payload['topsis']['R']['columns']==validated.matrix.columns.tolist()
    csv=pd.read_csv(StringIO(export_csv(b)))
    assert len(csv)==5 and csv.eligible.all()

def test_ui_baseline_and_invalid_weights():
    app=AppTest.from_file(str(APP)).run(timeout=30)
    assert not app.exception
    assert [m.value for m in app.metric]==['Alternative meal','Water alternative']
    app.number_input(key='w_relevance').set_value(-.3).run()
    assert not app.exception and app.error and not app.metric
    app.selectbox(key='preset').select('Time-focused').run()
    assert not app.exception
    assert [m.value for m in app.metric]==['Water alternative','Water alternative']

def test_ui_gate_and_reset():
    app=AppTest.from_file(str(APP)).run(timeout=30)
    app.selectbox(key='scenario').set_value(3).run()
    assert not app.exception and not app.metric and app.warning
    next(b for b in app.button if b.label=='Reset demo').click().run()
    assert not app.exception
    assert [m.value for m in app.metric]==['Alternative meal','Water alternative']
