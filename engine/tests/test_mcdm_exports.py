import json
from io import StringIO

import pandas as pd

from ward.mcdm import export_csv, export_json, run_analysis

def test_exports(validated,raw):
    b=run_analysis(validated,raw[2][0]);payload=json.loads(export_json(b))
    assert payload['policy_version']=='ward-mcdm-v1'
    assert payload['topsis']['R']['columns']==validated.matrix.columns.tolist()
    csv=pd.read_csv(StringIO(export_csv(b)))
    assert len(csv)==5 and csv.eligible.all()
