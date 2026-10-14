"""Read only this demo's fixtures; serialize the exact displayed result."""
import json
from pathlib import Path
import numpy as np
import pandas as pd

from .. import config


def load_demo_data(data_dir=None):
    folder = Path(data_dir) if data_dir else config.DATA_DIR / 'mcdm'
    return pd.read_csv(folder / 'alternatives.csv'), json.loads((folder / 'criteria.json').read_text()), json.loads((folder / 'scenarios.json').read_text())


def export_json(bundle):
    def convert(value):
        if isinstance(value, pd.DataFrame):
            return {'index': value.index.tolist(), 'columns': value.columns.tolist(), 'data': value.to_numpy().tolist()}
        if isinstance(value, pd.Series):
            return value.to_dict()
        if hasattr(value, '__dataclass_fields__'):
            return {key: convert(getattr(value, key)) for key in value.__dataclass_fields__}
        if isinstance(value, dict):
            return {str(k): convert(v) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [convert(v) for v in value]
        if isinstance(value, np.generic):
            return value.item()
        return value
    return json.dumps(convert(bundle), indent=2, allow_nan=False)


def export_csv(bundle):
    inputs = bundle['inputs']
    frame = inputs.actions.join(inputs.matrix)
    reasons = bundle['eligibility'].excluded.set_index('alternative_id')['reason']
    frame['eligible'] = frame.index.isin(bundle['eligibility'].eligible_ids)
    frame['exclusion_reason'] = reasons.reindex(frame.index).fillna('')
    if 'comparison' in bundle:
        frame = frame.join(bundle['comparison'].drop(columns='label'))
    return frame.to_csv()
