from copy import deepcopy
import altair as alt
import pandas as pd
import streamlit as st
from data_io import load_demo_data, export_json, export_csv
from eligibility import REQUIREMENTS
from model import run_analysis
from validation import ValidationError, validate_inputs, normalize_weights

st.set_page_config(page_title='Ward · Decision lab', page_icon='🌿', layout='wide')
st.markdown('''<style>
.block-container {max-width:1250px;padding-top:2rem;}
[data-testid="stMetric"] {background:#f1f6f4;padding:1rem;border-radius:12px;color:#183e34;}
[data-testid="stMetric"] * {color:#183e34 !important;}
h1,h2,h3 {letter-spacing:-.025em;}
</style>''', unsafe_allow_html=True)
base, criteria, scenarios = load_demo_data()
keys = [c['key'] for c in criteria]
PRESETS = {'Baseline': [.30,.25,.20,.15,.10], 'Time-focused': [.10,.10,.10,.50,.20], 'Relevance-focused': [.70,.10,.10,.05,.05]}

def apply_preset():
    for k, w in zip(keys, PRESETS[st.session_state.preset]):
        st.session_state['w_' + k] = w

def reset():
    for k in list(st.session_state):
        del st.session_state[k]

def normalize_entered():
    try:
        weights = normalize_weights({k: st.session_state['w_' + k] for k in keys})
        for k, value in weights.items():
            st.session_state['w_' + k] = value
        st.session_state.weight_message = 'Weights explicitly normalized. Effective weights are shown below.'
    except ValidationError as e:
        st.session_state.weight_message = str(e)

st.caption('WARD / ASSIGNMENT 4 / DECISION SUPPORT')
st.title('Which routine action fits best?')
st.write('Compare five coaching options, explore your priorities and inspect every calculation.')
st.info('Illustrative teaching data · Scores describe a fictional context, not measured medical benefits. The user makes the final decision.')

with st.sidebar:
    st.header('Decision context')
    selected = st.selectbox('Scenario', range(len(scenarios)), format_func=lambda i: scenarios[i]['title'], key='scenario')
    scenario = deepcopy(scenarios[selected])
    st.caption(scenario['rationale'])
    st.button('Reset demo', on_click=reset, use_container_width=True)
    st.divider()
    st.caption('Standalone demo · No connection to Week 3 memory or clinical services.')

with st.expander('The decision problem · Task 4.1'):
    st.write('**Decision maker:** the user considering a routine suggestion. **Objective:** balance contextual fit, preferences, supporting information, time and effort among feasible options.')
    st.write('**Semi-structured problem:** calculations are structured; ratings, preferences and suitability require judgment. **Model-driven DSS**, supported by explicit eligibility rules. Real consequences remain uncertain.')
    st.write('A walk needs time and mobility; an alternative meal needs availability and preparation; meal order needs applicable components; portion adjustment requires a starch component and acceptance; replacing a drink needs a sugary drink and available water. None promises a glucose change.')
    st.dataframe(pd.DataFrame(criteria).rename(columns={'lower':'minimum', 'upper':'maximum'}), hide_index=True, use_container_width=True)
    st.caption('Benefit: larger is preferred. Cost: smaller is preferred. Ratings use 0–10 points; time uses minutes. Effort measures practical complexity, excluding elapsed time. Support is information about applicability, not efficacy.')

st.header('1 · Set the inputs')
st.caption('Changes recalculate immediately. Invalid inputs remove the current ranking. All five original alternatives remain visible even when excluded.')
edited = st.data_editor(base, disabled=['alternative_id','action_id','label'], column_order=['alternative_id','label',*keys], column_config={'alternative_id': 'ID', 'label': 'Option', 'relevance': 'Relevance ↑', 'preference': 'Preference ↑', 'support': 'Support ↑', 'time_min': 'Minutes ↓', 'effort': 'Effort ↓'}, hide_index=True, key='matrix', use_container_width=True)
left, right = st.columns([1,1])
with left:
    st.subheader('Priorities')
    st.selectbox('Weight preset', list(PRESETS), on_change=apply_preset, key='preset')
    weights = {}
    for c in criteria:
        key = 'w_' + c['key']
        if key not in st.session_state:
            st.session_state[key] = c['weight']
        weights[c['key']] = st.number_input(c['label'] + ' weight', step=.05, format='%.6f', key=key)
    total = sum(weights.values())
    st.caption(f'Entered weight total: {total:.9f} · required: 1.000000000')
    st.button('Normalize entered weights', on_click=normalize_entered)
    if st.session_state.get('weight_message'):
        st.caption(st.session_state.weight_message)
with right:
    st.subheader('Eligibility before ranking')
    st.write(f"**Upstream status:** `{scenario['status']}`")
    st.caption('Only routine-eligible scenarios can be ranked. Switch scenarios to inspect blocked states.')
    labels = {'walking_feasible':'Walking is feasible', 'alternative_available':'Approved meal alternative is available', 'meal_order_applicable':'Meal order is applicable', 'starch_present':'Starch component is present', 'sugary_drink_present':'Sugary drink is planned', 'water_available':'Water is available'}
    for field, label in labels.items():
        scenario[field] = st.checkbox(label, value=scenario[field], key=f'{selected}_{field}')
    scenario['prohibited_actions'] = st.multiselect('Explicitly prohibited actions', list(REQUIREMENTS), format_func=lambda a: base.set_index('action_id').loc[a,'label'], key=f'{selected}_prohibited')
    limited = st.checkbox('Apply a hard time limit', key='limited')
    scenario['max_time_min'] = st.number_input('Maximum additional minutes', min_value=0., value=15., key='time_limit') if limited else None

try:
    validated = validate_inputs(edited, criteria, weights)
    bundle = run_analysis(validated, scenario)
except ValidationError as e:
    st.error('Inputs need attention. There is no current ranking.')
    for error in e.errors:
        st.write('• ' + error)
    st.stop()

st.header('2 · Compare eligible options')
eligibility = bundle['eligibility']
st.caption(f'{len(eligibility.eligible_ids)} of {len(base)} options eligible · Policy {bundle["policy_version"]}')
if not eligibility.excluded.empty:
    st.dataframe(eligibility.excluded, hide_index=True, use_container_width=True)
if bundle['status'] in ('blocked','empty'):
    st.warning(f"Routine ranking paused: {scenario['status']}." if bundle['status']=='blocked' else 'No eligible options remain. Review applicability and constraints.')
else:
    if bundle['status'] == 'single':
        st.warning('Only one eligible option. Neutral scores of 0.5 indicate no comparison, not superiority.')
    columns = st.columns(2)
    for col, name, ranking in zip(columns, ['WSM','TOPSIS'], [bundle['wsm_ranking'],bundle['topsis_ranking']]):
        winners = ranking['winners']
        names = ', '.join(validated.actions.loc[id,'label'] for id in winners)
        col.metric(name + (' · tied first' if len(winners)>1 else ' · first'), names)
    same = set(bundle['wsm_ranking']['winners']) == set(bundle['topsis_ranking']['winners'])
    st.write('**Same winner set.**' if same else '**The methods select different winners.**')
    st.dataframe(bundle['comparison'].loc[bundle['wsm_ranking']['order']].style.format({'WSM score':'{:.6f}','TOPSIS score':'{:.6f}'}), use_container_width=True)
    st.caption('Ranks use full precision and competition ties (1, 1, 3). Display order within a tie is by alternative ID.')
    charts = st.columns(2)
    result = bundle['comparison'].reset_index()
    for col, method, color in zip(charts, ['WSM','TOPSIS'], ['#237d69','#526ca6']):
        score = method + ' score'
        chart = alt.Chart(result).mark_bar(color=color, cornerRadiusEnd=4).encode(x=alt.X(score+':Q', scale=alt.Scale(domain=[0,1]), title='Score · higher is preferred'), y=alt.Y('label:N',sort=alt.SortField(field=score,order='descending'),title=None), tooltip=['alternative_id','label',alt.Tooltip(score+':Q',format='.6f')]).properties(title=method,height=230)
        col.altair_chart(chart, use_container_width=True)
    st.caption('WSM and TOPSIS scores have different meanings; do not average them.')
    heat = bundle['U'].rename_axis('alternative_id').reset_index().melt('alternative_id',var_name='criterion',value_name='utility')
    chart = alt.Chart(heat).mark_rect().encode(x=alt.X('criterion:N',sort=keys,title=None),y=alt.Y('alternative_id:N',title=None),color=alt.Color('utility:Q',scale=alt.Scale(domain=[0,1],scheme='tealblues')),tooltip=['alternative_id','criterion',alt.Tooltip('utility:Q',format='.6f')]).properties(title='WSM utility heatmap · all columns point toward better',height=230)
    text = chart.mark_text().encode(text=alt.Text('utility:Q',format='.2f'),color=alt.condition(alt.datum.utility>.6,alt.value('white'),alt.value('#18332e')))
    st.altair_chart(chart+text,use_container_width=True)
    st.subheader('Why can the rankings differ?')
    st.write('WSM stretches each observed criterion range to 0–1 and adds weighted utilities. TOPSIS vector-normalizes raw values and compares Euclidean distances to ideal best and worst points. The same weights therefore do not create identical tradeoffs.')
    st.caption('Baseline example: the meal alternative has strong preference/support in WSM; low time and effort bring the water alternative closer to the TOPSIS ideal. Excluding an action changes the reference set and can change rankings.')
    st.header('3 · Inspect the calculations')
    tabs=st.tabs(['Inputs & weights','WSM steps','TOPSIS steps','Policies & notices'])
    with tabs[0]:
        st.write('Raw eligible matrix X')
        st.dataframe(bundle['X'],use_container_width=True)
        st.write('Effective weights (aligned by criterion key)')
        st.dataframe(validated.weights.to_frame(),use_container_width=True)
    with tabs[1]:
        st.latex(r'u_{ij}=\frac{x_{ij}-\min_i x_{ij}}{\max_i x_{ij}-\min_i x_{ij}}\;(benefit),\quad u_{ij}=\frac{\max_i x_{ij}-x_{ij}}{\max_i x_{ij}-\min_i x_{ij}}\;(cost)')
        st.dataframe(bundle['ranges'],use_container_width=True)
        st.write('Normalized utilities U');st.dataframe(bundle['U'].style.format('{:.6f}'),use_container_width=True)
        st.latex(r'q_{ij}=w_j u_{ij},\qquad S_i=\sum_j q_{ij}')
        st.write('Weighted contributions Q');st.dataframe(bundle['Q'].style.format('{:.6f}'),use_container_width=True)
    with tabs[2]:
        T=bundle['topsis']
        st.latex(r'n_j=\sqrt{\sum_i x_{ij}^2},\quad r_{ij}=x_{ij}/n_j,\quad v_{ij}=w_jr_{ij}')
        for title,obj in [('Column norms',T['norms'].to_frame()),('Vector-normalized R',T['R']),('Weighted V',T['V']),('Ideal best and worst',T['ideals'])]:
            st.write(title);st.dataframe(obj.style.format('{:.6f}'),use_container_width=True)
        st.caption('Best: maximum benefit, minimum cost. Worst: minimum benefit, maximum cost.')
        st.latex(r'D_i^\pm=\sqrt{\sum_j(v_{ij}-v_j^\pm)^2},\quad C_i=\frac{D_i^-}{D_i^++D_i^-}')
        st.dataframe(T['distances'].style.format('{:.6f}'),use_container_width=True)
    with tabs[3]:
        st.write('Constant columns: WSM utility 0.5; TOPSIS contributes no distance. Weights remain unchanged. A zero norm produces a zero normalized column. Total distance ≤ 1e−15 gives closeness 0.5.')
        st.write('Ties: absolute score tolerance 1e−9 relative to the highest score in each group; competition ranks. Weight sum tolerance: 1e−9. Near-one sums are canonicalized; invalid weights block results.')
        for notice in bundle['notices']:
            st.info(notice)
        if not bundle['notices']:st.success('No numerical edge cases detected.')

st.subheader('Download this calculation')
a,b=st.columns(2)
a.download_button('Inputs & results · CSV',export_csv(bundle),'ward_results.csv','text/csv',use_container_width=True)
b.download_button('Full calculation · JSON',export_json(bundle),'ward_calculation.json','application/json',use_container_width=True)
st.caption('Downloads contain the current input snapshot, not a saved patient record. JSON includes full precision, exclusions, weights and intermediate calculations.')
