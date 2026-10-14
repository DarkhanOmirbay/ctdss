import numpy as np
import pytest
from ward.mcdm.model import run_analysis
from ward.mcdm.validation import ValidationError

@pytest.mark.parametrize('status',['safety_alert','confirmation_required','insufficient_data','no_action'])
def test_gate(validated,raw,status):
    b=run_analysis(validated,raw[2][0]|{'status':status})
    assert b['status']=='blocked' and 'comparison' not in b and len(b['eligibility'].excluded)==5

def test_missing_status(validated,raw):
    with pytest.raises(ValidationError):run_analysis(validated,raw[2][0]|{'status':None})

def test_missing_eligibility_field(validated,raw):
    s=raw[2][0];del s['water_available']
    with pytest.raises(ValidationError):run_analysis(validated,s)

def test_exclusion_before_normalization(validated,raw):
    b=run_analysis(validated,raw[2][0]|{'walking_feasible':False})
    assert 'A1' not in b['X'].index
    assert b['ranges'].loc['time_min','maximum']==10
    assert b['topsis']['norms']['time_min']==np.sqrt(106)
    validated.matrix.loc['A1','time_min']=120
    c=run_analysis(validated,raw[2][0]|{'walking_feasible':False})
    np.testing.assert_allclose(b['comparison'][['WSM score','TOPSIS score']],c['comparison'][['WSM score','TOPSIS score']])

def test_single_empty_time_and_drink(validated,raw):
    s=raw[2][0]
    all_actions=validated.actions.action_id.tolist()
    b=run_analysis(validated,s|{'prohibited_actions':all_actions[:-1]})
    assert b['status']=='single' and b['wsm_ranking']['winners']==['A5']
    np.testing.assert_allclose(b['comparison'][['WSM score','TOPSIS score']],.5)
    assert run_analysis(validated,s|{'prohibited_actions':all_actions})['status']=='empty'
    assert 'A5' not in run_analysis(validated,s|{'sugary_drink_present':False})['X'].index
    assert run_analysis(validated,s|{'max_time_min':1})['X'].index.tolist()==['A4','A5']
