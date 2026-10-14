"""Pure WSM/TOPSIS calculations. All alignment uses criterion and alternative IDs."""
import numpy as np
import pandas as pd
from .eligibility import evaluate_eligibility

POLICY_VERSION = 'ward-mcdm-v1'


def normalize_wsm(X, criteria):
    minimum, maximum = X.min(), X.max()
    U, notices = X.copy(), []
    for c in criteria:
        k = c['key']
        span = maximum[k] - minimum[k]
        if span == 0:
            U[k] = 0.5
            notices.append(f'{k}: constant criterion; WSM utility is 0.5, weight retained.')
        else:
            U[k] = ((X[k] - minimum[k]) if c['direction'] == 'benefit' else (maximum[k] - X[k])) / span
            if span < 1e-9 * max(1, abs(minimum[k]), abs(maximum[k])):
                notices.append(f'{k}: near-constant range; inspect rating precision.')
    return U, pd.DataFrame({'minimum': minimum, 'maximum': maximum}), notices


def calculate_wsm(U, weights):
    contributions = U.mul(weights, axis='columns')
    return contributions, contributions.sum(axis=1).rename('WSM score')


def calculate_topsis(X, criteria, weights):
    norms = pd.Series(np.linalg.norm(X.to_numpy(), axis=0), index=X.columns, name='norm')
    R = X.div(norms.replace(0, 1), axis='columns')
    V = R.mul(weights, axis='columns')
    best, worst, notices = {}, {}, []
    for c in criteria:
        k = c['key']
        best[k], worst[k] = (V[k].max(), V[k].min()) if c['direction'] == 'benefit' else (V[k].min(), V[k].max())
        if X[k].nunique() == 1:
            notices.append(f'{k}: constant/zero column contributes no TOPSIS distance; weight retained.')
    best, worst = pd.Series(best, name='ideal best'), pd.Series(worst, name='ideal worst')
    plus = ((V - best) ** 2).sum(axis=1).pow(.5)
    minus = ((V - worst) ** 2).sum(axis=1).pow(.5)
    denominator = plus + minus
    C = minus.div(denominator.where(denominator > 1e-15)).fillna(.5)
    if (denominator <= 1e-15).any():
        notices.append('No numerical separation from the ideals: affected TOPSIS scores set to 0.5.')
    return dict(norms=norms, R=R, V=V, ideals=pd.DataFrame([best, worst]), distances=pd.DataFrame({'D+': plus, 'D−': minus, 'TOPSIS score': C}), notices=notices)


def rank_scores(scores, tolerance=1e-9):
    if scores.empty or not np.isfinite(scores.to_numpy()).all() or not scores.index.is_unique:
        raise ValueError('Ranking requires nonempty finite scores with unique IDs.')
    ordered = sorted(scores.index, key=lambda id: (-scores[id], id))
    groups = []
    for id in ordered:
        if not groups or scores[groups[-1][0]] - scores[id] > tolerance:
            groups.append([id])
        else:
            groups[-1].append(id)
    ranks, display, position = {}, [], 1
    for group in groups:
        group.sort()
        for id in group:
            ranks[id] = position
        position += len(group)
        display.extend(group)
    return dict(ranks=pd.Series(ranks, dtype=int).reindex(scores.index), order=display, groups=groups, winners=groups[0])


def compare_methods(wsm_ranks, topsis_ranks):
    result = pd.DataFrame({'WSM rank': wsm_ranks, 'TOPSIS rank': topsis_ranks})
    result['Rank difference (TOPSIS − WSM)'] = result['TOPSIS rank'] - result['WSM rank']
    return result


def run_analysis(inputs, scenario):
    eligibility = evaluate_eligibility(inputs.actions, inputs.matrix, scenario)
    result = dict(policy_version=POLICY_VERSION, scenario=dict(scenario), inputs=inputs, eligibility=eligibility, notices=list(inputs.notices))
    if eligibility.status != 'routine_eligible' or not eligibility.eligible_ids:
        result['status'] = 'blocked' if eligibility.status != 'routine_eligible' else 'empty'
        return result
    X = inputs.matrix.loc[eligibility.eligible_ids].copy()
    U, ranges, notices = normalize_wsm(X, inputs.criteria)
    Q, S = calculate_wsm(U, inputs.weights)
    T = calculate_topsis(X, inputs.criteria, inputs.weights)
    wr, tr = rank_scores(S), rank_scores(T['distances']['TOPSIS score'])
    comparison = inputs.actions.loc[X.index, ['label']].join(S).join(T['distances']['TOPSIS score']).join(compare_methods(wr['ranks'], tr['ranks']))
    result.update(status='single' if len(X) == 1 else 'ranked', X=X, U=U, Q=Q, ranges=ranges, topsis=T, wsm_ranking=wr, topsis_ranking=tr, comparison=comparison)
    result['notices'] += notices + T['notices']
    return result
