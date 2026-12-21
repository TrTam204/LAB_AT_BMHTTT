import pandas as pd,numpy as np,hashlib,itertools,time,json
from scipy.stats import rankdata
from sklearn.metrics import average_precision_score
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import OneHotEncoder
from pathlib import Path
raw=Path('events.csv').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='ef32ec760a8bd4839d3c7523fd67dec4bea59759f1172e6ddffa07c425ad245d'
d=pd.read_csv('events.csv',keep_default_na=False,low_memory=False)
d['day']=pd.to_datetime(d.timestamp,format='mixed').dt.dayofyear-4
d['role']=d.human_role.where(d.agent_type=='human',d.robot_type)
assert d.log_id.is_unique and d.groupby('session_id').day.nunique().max()==1
print('dups',d.duplicated(['timestamp','user_id','action','resource']).sum(),'roles',d.role.nunique())
print(d.groupby(pd.cut(d.day,[0,14,21,28]),observed=True).agg({'log_id':'size','user_id':'nunique','session_id':'nunique','is_anomaly':'sum'}))
assert not d[d.day<=14].is_anomaly.any()
seed=15015
d['tie']=np.random.default_rng(seed).permutation(len(d))
tr=d[d.day<=14]
cols=['user_id','role','action','resource','shift_id']
def fit():
 maps=[]
 for key in [[],['user_id'],['role']]:
  den=tr.groupby(key).size().to_dict() if key else {0:len(tr)}
  num=tr.groupby(key+['action','resource']).size().to_dict()
  maps.append((den,num))
 enc=OneHotEncoder(handle_unknown='ignore').fit(tr[cols])
 iso=IsolationForest(n_estimators=100,random_state=seed,n_jobs=1).fit(enc.transform(tr[cols]))
 return maps,enc,iso
def score(model,df):
 maps,e,i=model
 a=df.copy()
 for name,col,(den,num) in zip(['B0','B1','B2'],[None,'user_id','role'],maps):
  a[name]=[-num.get(((k,) if col else ())+(x,y),0)/den[k] for k,x,y in zip(a[col] if col else [0]*len(a),a.action,a.resource)]
 a['IF']=-i.score_samples(e.transform(a[cols]))
 for b in ['B1','B2']:a[b+'rank']=a.groupby('day')[b].rank(pct=True)
 return a
def fuse(a,w):
 a['B3']=(1-w)*a.B1rank+w*a.B2rank
def ev(a,b):
 rows=[]
 for day,g in a.groupby('day'):
  k=(len(g)+4)//5
  q=g.sort_values([b,'tie'],ascending=[False,True]).head(k)
  rows.append([b,day,len(g),k,int(g.is_anomaly.sum()),int(q.is_anomaly.sum()),average_precision_score(g.is_anomaly,g[b])])
 return pd.DataFrame(rows,columns=['model','day','n','k','pos','tp','ap'])
def table(a):
 return pd.concat([ev(a,b) for b in ['B0','B1','B2','IF','B3']])
logs=[]
for j in range(3):
 start=time.perf_counter();model=fit();val=score(model,d[d.day.between(15,21)])
 grid={}
 for w in [.25,.5,.75]:
  fuse(val,w);grid[w]=int(ev(val,'B3').tp.sum())
 w=max(grid,key=grid.get);fuse(val,w)
 if not j:
  print('grid',grid,w)
  table(val).to_csv('val.csv',index=False)
  Path('freeze.json').write_text(json.dumps(dict(seed=seed,w=w,days=[14,21,28],budget=.2,trees=100)))
 mid=time.perf_counter()
 test=score(model,d[d.day>21]);fuse(test,w)
 end=time.perf_counter()
 out=test[['log_id','day','is_anomaly','tie','B0','B1','B2','IF','B3']].to_csv(index=False).encode()
 dig=hashlib.sha256(out).hexdigest()
 logs.append([j+1,mid-start,end-mid,dig])
 assert dig==logs[0][-1]
Path('scores.csv').write_bytes(out)
pd.DataFrame(logs,columns=['run','fit_val','score','digest']).to_csv('runs.csv',index=False)
res=table(test);res.to_csv('test.csv',index=False)
for f in ['val','test']:
 a=pd.read_csv(f+'.csv')
 m=a.groupby('model').agg({'n':'sum','k':'sum','pos':'sum','tp':'sum','ap':'mean'})
 m['P']=m.tp/m.k;m['R']=m.tp/m.pos;m['F1']=2*m.tp/(m.k+m.pos)
 print(m)
v=res.pivot(index='day',columns='model',values='tp')
diff=(v.B3-v.B1).values
p=np.mean([abs(np.dot(sign,diff))>=abs(sum(diff)) for sign in itertools.product([-1,1],repeat=7)])
print(v,'p',p)
def selected(b):
 return set().union(*(set(g.sort_values([b,'tie'],ascending=[False,True]).head((len(g)+4)//5).index) for _,g in test.groupby('day')))
x,z=selected('B3'),selected('B1')
for s in [x-z,z-x,x&z]:
 print(len(s),test.loc[list(s)].is_anomaly.sum())
print('benign',sum(test.anomaly_type=='benign_irregular'),sum(test.loc[list(x)].anomaly_type=='benign_irregular'))
print(logs)
