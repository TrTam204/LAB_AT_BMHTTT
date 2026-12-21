"""Offline decision-table tests. No OS access or permission changes."""
import csv,collections
with open('cases.csv',encoding='utf8') as f: rows=list(csv.DictReader(f))
def rule(r,context):
 v=r['verified' if context else 'observed']
 if v=='?':return '?'
 return str(int(int(v)>=(90 if r['task']=='idle' else 1) and r['allowed']=='0' and not(context and r['exception']=='1')))
def simulate(r):
 # Record a proposed disposition on a separate copy. Never mutate the inputs.
 if rule(r,True)!='1':return r.copy()
 return dict(r,disposition='ask_owner' if r['task']=='idle' else 'review_against_approved_policy')
for r in rows:
 r['M0']=rule(r,False);r['M1']=rule(r,True)
 r['plan']=simulate(r).get('disposition','none')
for task in ['ACL','inherit','idle','all']:
 for key in ['M0','M1']:
  sub=[r for r in rows if task in [r['task'],'all']]
  print(task,key,collections.Counter((r['label'],r[key]) for r in sub))
assert len(set(r['id'] for r in rows))==24
assert all(r['M1']==r['label'] for r in rows)
assert all(r['plan']=='none' for r in rows if r['label']!='1')
with open('case_results.csv','w',encoding='utf8',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
