import math
import numpy as np
import pandas as pd
import pytest
from ward.mcdm.model import run_analysis,rank_scores,normalize_wsm,calculate_topsis
from ward.mcdm.validation import validate_inputs

WSM=[.49583333333333335,.7235714285714285,.4442857142857143,.45666666666666667,.5041666666666667]
TOPSIS=[.30925638710503506,.5139711103955682,.6543451089172387,.6126375801385743,.6907436128949649]

def test_baseline_and_independent_intermediates(validated,raw):
    b=run_analysis(validated,raw[2][0])
    np.testing.assert_allclose(b['comparison']['WSM score'],WSM,atol=1e-12,rtol=0)
    np.testing.assert_allclose(b['comparison']['TOPSIS score'],TOPSIS,atol=1e-12,rtol=0)
    assert b['comparison']['WSM rank'].tolist()==[3,1,5,4,2]
    assert b['comparison']['TOPSIS rank'].tolist()==[5,4,2,3,1]
    # Scalar reference deliberately independent of production matrix functions.
    x=validated.matrix.to_numpy().tolist();w=validated.weights.tolist()
    cols=list(zip(*x));norm=[math.sqrt(sum(v*v for v in c)) for c in cols]
    u=[[(v-min(cols[j]))/(max(cols[j])-min(cols[j])) if j<3 else (max(cols[j])-v)/(max(cols[j])-min(cols[j])) for j,v in enumerate(row)] for row in x]
    r=[[v/norm[j] for j,v in enumerate(row)] for row in x]
    v=[[value*w[j] for j,value in enumerate(row)] for row in r]
    vc=list(zip(*v));best=[max(c) if j<3 else min(c) for j,c in enumerate(vc)];worst=[min(c) if j<3 else max(c) for j,c in enumerate(vc)]
    for actual,expected in [(b['U'],u),(b['Q'],[[a*w[j] for j,a in enumerate(row)] for row in u]),(b['topsis']['R'],r),(b['topsis']['V'],v),(b['topsis']['norms'],norm),(b['topsis']['ideals'],[best,worst]),(b['topsis']['distances']['D+'],[math.dist(row,best) for row in v]),(b['topsis']['distances']['D−'],[math.dist(row,worst) for row in v])]:
        np.testing.assert_allclose(actual,expected,atol=1e-12,rtol=0)

@pytest.mark.parametrize('weights,winner', [([.1,.1,.1,.5,.2],'A5'),([.7,.1,.1,.05,.05],'A1')])
def test_presets(raw,weights,winner):
    f,c,s=raw;b=run_analysis(validate_inputs(f,c,dict(zip([v['key'] for v in c],weights))),s[0])
    assert b['wsm_ranking']['winners']==b['topsis_ranking']['winners']==[winner]

def test_permutation_and_no_mutation(raw):
    f,c,s=raw;original=f.copy(deep=True);w={v['key']:v['weight'] for v in c}
    a=run_analysis(validate_inputs(f,c,w),s[0]);b=run_analysis(validate_inputs(f.iloc[::-1,::-1],c[::-1],w),s[0])
    pd.testing.assert_frame_equal(f,original)
    np.testing.assert_allclose(a['comparison'][['WSM score','TOPSIS score']],b['comparison'].loc[a['X'].index,['WSM score','TOPSIS score']])

def test_ties_anchor_and_id_order():
    r=rank_scores(pd.Series({'D':1-1.5e-9,'B':1-0.75e-9,'A':1,'C':.1}))
    assert r['groups']==[['A','B'],['D'],['C']]
    assert r['ranks'].to_dict()=={'D':3,'B':1,'A':1,'C':4}
    r=rank_scores(pd.Series({'B':.5000001,'A':.5000002}))
    assert r['ranks'].to_dict()=={'B':2,'A':1} # same 6-decimal text is not a tie

@pytest.mark.parametrize('value',[0,5])
def test_constants(raw,value):
    f,c,s=raw;keys=[v['key'] for v in c];f[keys]=float(value)
    b=run_analysis(validate_inputs(f,c,{v['key']:v['weight'] for v in c}),s[0])
    np.testing.assert_allclose(b['comparison'][['WSM score','TOPSIS score']],.5)
    assert (b['comparison'][['WSM rank','TOPSIS rank']]==1).all().all()
    assert np.isfinite(b['topsis']['R']).all().all()

def test_zero_weight_informative_columns(raw):
    f,c,s=raw;f['relevance']=5
    b=run_analysis(validate_inputs(f,c,{v['key']:float(v['key']=='relevance') for v in c}),s[0])
    np.testing.assert_allclose(b['comparison'][['WSM score','TOPSIS score']],.5)

def test_single_criterion_ideals_and_units():
    X=pd.DataFrame({'cost':[1.,3.]},index=['A','B']);c=[{'key':'cost','direction':'cost'}];w=pd.Series({'cost':1.})
    t=calculate_topsis(X,c,w)
    assert t['distances']['TOPSIS score'].tolist()==[1.,0.]
    U,_,_=normalize_wsm(X,c);assert U['cost'].tolist()==[1.,0.]
    np.testing.assert_allclose(calculate_topsis(X*60,c,w)['distances']['TOPSIS score'],t['distances']['TOPSIS score'])
    assert normalize_wsm(X*60+10,c)[0].equals(U)

def test_near_constant_notice():
    U,_,notices=normalize_wsm(pd.DataFrame({'x':[1.,1.+1e-12]}),[{'key':'x','direction':'benefit'}])
    assert U.x.tolist()==[0.,1.] and any('near-constant' in x for x in notices)
