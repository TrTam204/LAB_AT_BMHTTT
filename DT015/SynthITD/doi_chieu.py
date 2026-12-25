from pathlib import Path
import os,itertools,hashlib
import pandas as pd,numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import average_precision_score
os.chdir(Path(__file__).resolve().parent)
for f,h in [('file.csv','003465128cd821bfb02532f79de95ac1825fceebfda5e93c7efcb33f4c3303a9'),('labels.csv','f2d543d3b819a476310550f8066d05ece68c169fe6ee89af5a688f9841bb5581'),('../BPHAC/thuc_nghiem.py','984ef14f953b357e11abba9752b101701ec909d647acd4ece792ddc5369b4188')]:
 assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
d=pd.read_csv('file.csv').merge(pd.read_csv('labels.csv')[['id','date','user','label']],how='left',on=['id','date','user'],validate='one_to_one')
d['ts']=pd.to_datetime(d.date,format='%m/%d/%Y %H:%M:%S')
d['day']=d.ts.dt.dayofyear
d=d[d.day<=28].sort_values(['ts','id']).copy()
d['user_id']=d.user;d['role']=d.user.str.split('-').str[0];d['action']=d.activity
d['resource']=d.filename.str.split('/').str[2];d['shift_id']=d.ts.dt.hour//8
d['previous_action']=d.groupby('user').action.shift().fillna('')
d['is_anomaly']=d.label.isin(['precursor','malicious']).astype(int)
seed=15015;d['tie']=np.random.default_rng(seed).permutation(len(d))
print('duplicates',d.id.duplicated().sum(),d.duplicated(['user','date','activity','filename']).sum())
print(d.groupby(pd.cut(d.day,[0,14,21,28])).agg({'id':'size','user':'nunique','is_anomaly':'sum'}))
tr=d[(d.day<=14)&(d.is_anomaly==0)]
print('train',len(tr))
src=Path('../BPHAC/thuc_nghiem.py').read_text(encoding='utf8')
exec(src[src.index("cols=['user_id'"):src.index("print('Source rows")])
exec(src[src.index('m=fit()'):src.index('# Phân tích ngoại tuyến')])
for name,g in [('val',d[d.day.between(15,21)]),('test',d[d.day>21])]:
 x=more(g);fuse(x,.25);x['B4']=x.seq;x['Mix75']=.25*x.B1rank+.75*x.sr
 metrics=pd.concat([ev(x,k) for k in ['B0','B1','B2','B3','B4','IF','Mix75']])
 metrics.to_csv(name+'.csv',index=False)
 print(metrics.groupby('model').agg({'tp':'sum','pos':'sum','k':'sum','ap':'mean'}))
t=metrics.pivot(index='day',columns='model',values='tp')
print(t);diff=(t.B4-t.B1).to_numpy()
tot=np.array(list(itertools.product([-1,1],repeat=7)))@diff
pd.DataFrame({'total':tot,'extreme':abs(tot)>=abs(sum(diff))}).to_csv('permutation.csv',index=False)
print('p',np.mean(abs(tot)>=abs(sum(diff))))
