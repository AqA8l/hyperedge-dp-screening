import copy,json
from pathlib import Path
from replay_r11 import audit
from r19_fixture import fixture
base=fixture()
assert len(audit(base)['intervals'])==80
cases={
 'duplicate_job':lambda p:p['results'].__setitem__(1,p['results'][0]),
 'missing_job':lambda p:p['results'].pop(),
 'changed_plan':lambda p:p.__setitem__('plan_sha256','0'*64),
 'changed_tables':lambda p:p.__setitem__('tables_sha256','0'*64),
 'wrong_cutoff':lambda p:p['results'][0]['job'].__setitem__('cutoffs',[25,50,75]),
 'partial_triples':lambda p:p['results'][0].__setitem__('triples',1023),
 'new_worlds':lambda p:p['results'][0].__setitem__('worlds_generated',1),
 'bad_roles':lambda p:p['results'][0]['large_edges'].__setitem__('100',4),
 'missing_bottom':lambda p:p['ab_bottom_sums'].pop(p['results'][0]['job']['id']),
 'bad_bottom':lambda p:p['ab_bottom_sums'].__setitem__(p['results'][0]['job']['id'],1),
 'bad_score':lambda p:p['results'][0]['arms']['25']['AB'].__setitem__('score_sum',1),
 'bad_variance':lambda p:p['results'][0]['arms']['25']['AB'].__setitem__('score_square_sum',0),
 'wrong_IR':lambda p:p['results'][0]['arms']['50']['AB'].__setitem__('IR',0.5),
 'wrong_interval':lambda p:p['results'][0]['contrasts']['25']['AB_IR_interval'].__setitem__('lower_fraction','0'),
 'unexpected_sets':lambda p:p['results'][0].__setitem__('selected_sets',[]),
 'release_flag':lambda p:p['results'][0].__setitem__('public_release_authorized',True),
}
checks={}
for name,fn in cases.items():
 p=copy.deepcopy(base);fn(p)
 try:audit(p)
 except ValueError as e:checks[name]=str(e)
 else:raise RuntimeError('failed to reject '+name)
print(json.dumps(dict(public_fixture_pass=True,synthetic_jobs=20,arithmetic_intervals=80,metric_reports=300,negative_tests=len(checks),rejected=checks,real_jobs=0,real_draws=0,provenance_verified=False),sort_keys=True,indent=2))
