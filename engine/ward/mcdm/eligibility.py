"""Demonstration eligibility contract, not a clinical triage engine."""
from dataclasses import dataclass
import pandas as pd
from .validation import ValidationError, number

REQUIREMENTS = {
    'post_meal_walk': [('walking_feasible', 'Walking is unavailable or prohibited')],
    'swap_alternative': [('alternative_available', 'An approved alternative meal is unavailable')],
    'food_order': [('meal_order_applicable', 'Meal components or timing make meal order inapplicable')],
    'reduce_starch_portion': [('starch_present', 'No applicable starch component')],
    'water_instead_of_sugary_drink': [('sugary_drink_present', 'No sugary drink is planned'), ('water_available', 'Water is unavailable')],
}
STATUSES = ('routine_eligible', 'safety_alert', 'confirmation_required', 'insufficient_data', 'no_action')


@dataclass
class Eligibility:
    status: str
    eligible_ids: list[str]
    excluded: pd.DataFrame


def evaluate_eligibility(actions, matrix, scenario):
    status = scenario.get('status')
    if status not in STATUSES:
        raise ValidationError(['Missing or unknown upstream status; routine ranking is blocked.'])
    fields = {field for reqs in REQUIREMENTS.values() for field, _ in reqs}
    for field in fields:
        if type(scenario.get(field)) is not bool:
            raise ValidationError([f'{field}: an explicit true/false value is required.'])
    prohibited = scenario.get('prohibited_actions')
    if not isinstance(prohibited, list) or any(not isinstance(a, str) or a not in REQUIREMENTS for a in prohibited):
        raise ValidationError(['prohibited_actions must be a list of known action IDs.'])
    limit = scenario.get('max_time_min')
    if limit is not None:
        limit = number(limit, 'Maximum time')
        if limit < 0:
            raise ValidationError(['Maximum time cannot be negative.'])
    eligible, excluded = [], []
    for id, row in actions.iterrows():
        action = row['action_id']
        if action not in REQUIREMENTS:
            raise ValidationError([f'{id}: unknown action {action}; no eligibility policy exists.'])
        reasons = []
        if status != 'routine_eligible':
            reasons.append(f'Upstream gate: {status}')
        if action in prohibited:
            reasons.append('Explicit user prohibition')
        reasons.extend(reason for field, reason in REQUIREMENTS[action] if not scenario[field])
        if limit is not None and matrix.loc[id, 'time_min'] > limit:
            reasons.append(f'Exceeds the hard time limit of {limit:g} minutes')
        if reasons:
            excluded.append(dict(alternative_id=id, label=row['label'], reason='; '.join(reasons)))
        else:
            eligible.append(id)
    return Eligibility(status, eligible, pd.DataFrame(excluded, columns=['alternative_id', 'label', 'reason']))
