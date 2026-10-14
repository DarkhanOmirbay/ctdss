"""Strict, side-effect-free input validation. No missing-value imputation."""
from dataclasses import dataclass
import math
import numpy as np
import pandas as pd


class ValidationError(ValueError):
    def __init__(self, errors):
        self.errors = list(errors)
        super().__init__('; '.join(self.errors))


@dataclass
class ValidatedInputs:
    actions: pd.DataFrame
    matrix: pd.DataFrame
    criteria: list[dict]
    weights: pd.Series
    notices: list[str]


def number(value, location):
    if isinstance(value, (bool, np.bool_)):
        raise ValidationError([f'{location}: booleans are not numeric values.'])
    try:
        result = float(value)
    except (ValueError, TypeError):
        raise ValidationError([f'{location}: enter a numeric value; missing values are not allowed.'])
    if not math.isfinite(result):
        raise ValidationError([f'{location}: value must be finite and nonmissing.'])
    return result


def normalize_weights(weights):
    """Explicit user-requested normalization; never repairs invalid entries."""
    vals = {k: number(v, f'Weight {k}') for k, v in weights.items()}
    if any(v < 0 for v in vals.values()):
        raise ValidationError(['Weights cannot be negative.'])
    try:
        total = math.fsum(vals.values())
    except OverflowError:
        raise ValidationError(['Weight total is too large; use smaller finite values.'])
    if not math.isfinite(total) or total <= 0:
        raise ValidationError(['Weights must have a finite positive total.'])
    return {k: v / total for k, v in vals.items()}


def validate_inputs(frame, criteria, weights):
    if not isinstance(frame, pd.DataFrame) or frame.empty:
        raise ValidationError(['Provide at least one alternative.'])
    if not criteria or not all(isinstance(c, dict) for c in criteria):
        raise ValidationError(['Provide criterion metadata.'])
    keys = [c.get('key') for c in criteria]
    if any(not isinstance(k, str) or not k.strip() for k in keys) or len(set(keys)) != len(keys):
        raise ValidationError(['Criterion keys must be nonempty and unique.'])
    meta = ['alternative_id', 'action_id', 'label']
    if frame.columns.duplicated().any() or set(frame.columns) != set(meta + keys):
        raise ValidationError([f'Matrix must contain exactly these columns: {meta + keys}.'])
    for col in meta:
        if not frame[col].map(lambda x: isinstance(x, str) and bool(x.strip())).all():
            raise ValidationError([f'{col}: every value must be a nonempty string.'])
    if frame['alternative_id'].duplicated().any():
        raise ValidationError(['Alternative IDs must be unique.'])
    if set(weights) != set(keys):
        raise ValidationError(['Weight keys must exactly match the criteria.'])
    errors, notices = [], []
    numeric = pd.DataFrame(index=pd.Index(frame['alternative_id'], name='alternative_id'), columns=keys, dtype=float)
    for c in criteria:
        k = c['key']
        if c.get('direction') not in ('benefit', 'cost'):
            errors.append(f'{k}: direction must be benefit or cost.')
        try:
            low, high = number(c.get('lower'), f'{k} lower bound'), number(c.get('upper'), f'{k} upper bound')
            if low < 0 or low > high:
                raise ValidationError([f'{k}: bounds must satisfy 0 ≤ lower ≤ upper.'])
        except ValidationError as e:
            errors.extend(e.errors)
            continue
        for _, row in frame.iterrows():
            loc = f"{row['alternative_id']} / {k}"
            try:
                value = number(row[k], loc)
                if not low <= value <= high:
                    raise ValidationError([f'{loc}: value must be between {low:g} and {high:g}.'])
                numeric.loc[row['alternative_id'], k] = value
            except ValidationError as e:
                errors.extend(e.errors)
    vals = {}
    for k in keys:
        try:
            vals[k] = number(weights[k], f'Weight {k}')
            if vals[k] < 0:
                errors.append(f'Weight {k}: cannot be negative.')
        except ValidationError as e:
            errors.extend(e.errors)
    if errors:
        raise ValidationError(errors)
    try:
        total = math.fsum(vals.values())
    except OverflowError:
        raise ValidationError(['Weight total is too large; use smaller finite values.'])
    if not math.isfinite(total) or total <= 0 or abs(total - 1) > 1e-9:
        raise ValidationError([f'Weights must sum to 1 (current total: {total:g}). Use Normalize entered weights explicitly if appropriate.'])
    if total != 1:
        notices.append(f'Weight sum {total:.16g} canonicalized to 1 within tolerance.')
    series = pd.Series({k: vals[k] / total for k in keys}, name='weight')
    return ValidatedInputs(frame[meta].set_index('alternative_id').copy(), numeric, [dict(c) for c in criteria], series, notices)
