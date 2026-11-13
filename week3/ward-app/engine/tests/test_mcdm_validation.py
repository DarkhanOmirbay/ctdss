from copy import deepcopy
import numpy as np
import pytest
from ward.mcdm.validation import validate_inputs,ValidationError,normalize_weights

@pytest.mark.parametrize('value',[None,'oops','',True,np.nan,np.inf,-np.inf,-1,11])
def test_bad_cells(raw,value):
    f,c,_=raw;f=f.astype(object);f.loc[0,'relevance']=value
    with pytest.raises(ValidationError,match='A1 / relevance'):
        validate_inputs(f,c,{v['key']:v['weight'] for v in c})

@pytest.mark.parametrize('value',[-1,None,True,np.nan,np.inf,0])
def test_invalid_weights(raw,value):
    f,c,_=raw;w={v['key']:v['weight'] for v in c};w['relevance']=value
    with pytest.raises(ValidationError):validate_inputs(f,c,w)

def test_weight_normalization(raw):
    f,c,_=raw;w={v['key']:v['weight'] for v in c}
    assert sum(normalize_weights({k:v*2 for k,v in w.items()}).values())==1
    for bad in [{k:0 for k in w},{k:-1 for k in w}]:
        with pytest.raises(ValidationError):normalize_weights(bad)
    w['relevance']+=5e-10
    v=validate_inputs(f,c,w);assert abs(v.weights.sum()-1)<1e-15 and v.notices

def test_numeric_strings(raw):
    f,c,_=raw;keys=[v['key'] for v in c];f[keys]=f[keys].astype(str)
    assert validate_inputs(f,c,{v['key']:v['weight'] for v in c}).matrix.loc['A1','relevance']==9

@pytest.mark.parametrize('problem',['duplicate_id','missing_col','extra_col','missing_weight','extra_weight','direction','duplicate_criterion'])
def test_schema(raw,problem):
    f,c,_=raw;w={v['key']:v['weight'] for v in c}
    if problem=='duplicate_id':f.loc[1,'alternative_id']='A1'
    if problem=='missing_col':f=f.drop(columns='effort')
    if problem=='extra_col':f['oops']=0
    if problem=='missing_weight':del w['effort']
    if problem=='extra_weight':w['oops']=0
    if problem=='direction':c[0]['direction']='up'
    if problem=='duplicate_criterion':c.append(deepcopy(c[0]))
    with pytest.raises(ValidationError):validate_inputs(f,c,w)

def test_overflowing_weight_total(raw):
    f,c,_=raw;w={v['key']:1e308 for v in c}
    with pytest.raises(ValidationError):validate_inputs(f,c,w)
    with pytest.raises(ValidationError):normalize_weights(w)
