"""DT015 - Run from original public data. No saved model or prediction inputs."""
import itertools
import sys,os,platform,hashlib,json,zipfile,io,datetime,shutil
from pathlib import Path
from xml.etree import ElementTree as ET
import numpy as np,pandas as pd,sklearn
os.chdir(Path(__file__).resolve().parent)
if not __debug__: raise SystemExit('Use Python without -O')
for stream in [sys.stdout,sys.stderr]:
 if hasattr(stream,'reconfigure'):stream.reconfigure(encoding='utf-8')
source=Path('nguon')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class Record:
 def __init__(self,terminal,log):
  self.terminal=terminal;self.log=log
 def write(self,s):
  self.log.write(s);self.log.flush()
  return self.terminal.write(s)
 def flush(self):
  self.terminal.flush();self.log.flush()
def start(label):
 global out
 out=Path('ket_qua')/(datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'_'+label)
 out.mkdir(parents=True)
 sys.stdout=Record(sys.stdout,(out/'run.log').open('w',encoding='utf-8'))
 print('RUN',out,datetime.datetime.now().astimezone().isoformat())
 print(platform.system(),sys.version.split()[0],'pandas',pd.__version__,'sklearn',sklearn.__version__)
 print('Analysis SHA256',sha(Path(__file__)))
def save(a,name):a.to_csv(out/(name+'.csv'),index=False)
def finish():
 print('DONE',out)
 sys.stdout.flush();sys.stdout=sys.stdout.terminal
 (out/'SHA256SUMS.txt').write_text(''.join(sha(p)+'  '+p.name+'\n' for p in sorted(out.glob('*')) if p.is_file() and p.name!='SHA256SUMS.txt'),encoding='utf-8')
def bphac():
 z=source/'bphac-dataset-1.0.0.zip'
 if z.exists():
  md5=hashlib.md5(z.read_bytes()).hexdigest()
  print('Zenodo 21701530',z,'MD5',md5,'SHA256',sha(z))
  if md5!='f97ffe4141c908e6c8637f3ccd15e76c':raise SystemExit('STOP: different archive. Check Zenodo v1.')
  with zipfile.ZipFile(z) as f:
   names=[n for n in f.namelist() if n.endswith('/data/access_logs_final.csv') or n=='data/access_logs_final.csv']
   if len(names)!=1:raise SystemExit('STOP: expected one access_logs_final.csv')
   print('ZIP member',names[0]);raw=f.read(names[0])
 else:
  p=source/'access_logs_final.csv'
  if not p.exists():raise SystemExit('Put original BPHAC v1 ZIP in nguon/')
  print('CSV only - ZIP provenance not checked',p);raw=p.read_bytes()
 digest=hashlib.sha256(raw).hexdigest()
 print('CSV SHA256',digest)
 if digest!='ef32ec760a8bd4839d3c7523fd67dec4bea59759f1172e6ddffa07c425ad245d':raise SystemExit('STOP: CSV differs from DT015 reference. Do not edit the source.')
 return raw
def pause(message):
 if input(message+' | Enter RUN to continue: ').strip()!='RUN':raise SystemExit('Stopped by user')
def liu():
 files=list(source.glob('tyaf020*.zip'))
 if len(files)!=1:raise SystemExit('Place one tyaf020*.zip in nguon/')
 print('Source',files[0],sha(files[0]))
 with zipfile.ZipFile(files[0]) as z:
  files2=[n for n in z.namelist() if n.endswith('Appendix A - D.docx')]
  if len(files2)!=1:raise SystemExit('Missing Appendix A - D.docx')
  raw=z.read(files2[0])
 print('Appendix SHA256',hashlib.sha256(raw).hexdigest())
 with zipfile.ZipFile(io.BytesIO(raw)) as f:
  root=ET.fromstring(f.read('word/document.xml'))
 rows=[[''.join(t.text or '' for t in c.findall('.//{*}t')).strip() for c in r.findall('{*}tc')] for r in root.find('.//{*}tbl').findall('{*}tr')][1:]
 a=pd.DataFrame(rows,columns=['process_id','name','mean','median','mode','sd','iqr'])
 assert a.process_id.is_unique and len(a)==36
 for k in ['median','iqr']:a[k]=pd.to_numeric(a[k])
 print(a[a.process_id.isin(['OP.4','OP.5'])].to_string(index=False))
 for m,h in [(4,1),(4.5,1),(4,.75),(4.5,.75)]:
  mask=(a['median']>=m)&(a.iqr<=h);a[f'{m}_{h}']=mask
  print('Median >=',m,'IQR <=',h,'kept',mask.sum(),'OP.5 kept',bool(mask[a.process_id=='OP.5'].iloc[0]))
 save(a,'A1')
if len(sys.argv)!=2 or sys.argv[1] not in ['liu','cases','bphac']:raise SystemExit('Choose liu, cases or bphac')
mode=sys.argv[1];start(mode)
if mode=='liu':
 liu();finish();sys.exit()
if mode=='cases':
 print('DT015 teaching cases - not real OS measurements. cases.csv SHA256',sha(Path('cases.csv')))
 c=pd.read_csv('cases.csv',dtype=str,keep_default_na=False)
 def rule(r,field,exc,early=False):
  permitted=r.allowed=='1' or (exc and r.exception=='1')
  if early and permitted:return '0'
  if r[field]=='?':return '?'
  return str(int(not permitted and int(r[field])>=(90 if r.task=='idle' else 1)))
 for n,f,b in [('M0','observed',False),('M0_E','observed',True),('M0_V','verified',False),('M1','verified',True),('M2','verified',True)]:
  c[n]=c.apply(lambda r:rule(r,f,b,n=='M2'),axis=1)
  print(n,'matched',((c[n]==c.label)&(c.label!='?')).sum(),'unknown',(c[n]=='?').sum())
 c['M2_needs_verified']=((c.allowed=='0')&(c.exception=='0')).astype(int)
 save(c,'rules')
 print('M2 requests',c.M2_needs_verified.sum(),'changed',(c.M2!=c.M1).sum())
 print(c[['id','os','label','M1','M2','M2_needs_verified']].to_string(index=False))
 finish();sys.exit()
raw=bphac()
from sklearn.metrics import average_precision_score
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import OneHotEncoder
from pathlib import Path
d=pd.read_csv(io.BytesIO(raw),keep_default_na=False,low_memory=False)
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
print('Source rows',len(d),'Unique subjects',d.user_id.nunique(),'Features',cols)
pause('1/3 Source checked. Train from days 1-14')
m=fit()
key=['user_id','previous_action']
den=tr.groupby(key).size().to_dict()
num=tr.groupby(key+['action','resource']).size().to_dict()
def more(df):
 a=score(m,df);fuse(a,.25)
 a['seq']=[-num.get((u,v,x,y),0)/max(1,den.get((u,v),0)) for u,v,x,y in zip(a.user_id,a.previous_action,a.action,a.resource)]
 a['sr']=a.groupby('day').seq.rank(pct=True)
 return a
# Phân tích ngoại tuyến. Mốc biên 0 và 1 được kiểm tra bổ sung.
assert d.timestamp.is_monotonic_increasing
assert (d.groupby('user_id').action.shift().fillna('')==d.previous_action).all()
v=more(d[d.day.between(15,21)])
grid=[]
for w in [.25,.50,.75]:
 fuse(v,w)
 v['Mix']=(1-w)*v.B1rank+w*v.sr
 grid.append([w,int(ev(v,'B3').tp.sum()),int(ev(v,'Mix').tp.sum())])
save(pd.DataFrame(grid,columns=['weight','B3','Mix']),'weights')
role=max(grid,key=lambda x:x[1])[0]
mix=max(grid,key=lambda x:x[2])[0]
print('Validation',grid)
config=dict(seed=seed,train=[1,14],validation=[15,21],test=[22,28],daily_budget=.2,role=role,mix=mix,trees=100,B4='exploratory endpoint')
(out/'config.json').write_text(json.dumps(config,indent=2))
print('Config',config,'SHA256',sha(out/'config.json'))
pause('2/3 Validation finished. Evaluate the fixed models')
keys=['B0','B1','B2','B3','Mix75','B4','IF']
for name,x in [('val',v),('test',more(d[d.day>21]))]:
 fuse(x,role)
 x['Mix75']=(1-mix)*x.B1rank+mix*x.sr
 x['B4']=x.seq
 metrics=pd.concat([ev(x,k) for k in keys])
 save(metrics,name)
 print(name,metrics.groupby('model').tp.sum().to_dict())
print('Train pairs',len(den),'no history',sum((u,p) not in den for u,p in zip(x.user_id,x.previous_action)))
for k in keys:
 x[k+'_rank']=x.sort_values([k,'tie'],ascending=[False,True]).groupby('day').cumcount()+1
score=x[['day','log_id','is_anomaly','agent_type','tie']+keys+[k+'_rank' for k in keys]]
save(score,'scores');save(score[score.log_id=='log_0071928'],'example')
rows=[]
for k in keys:
 for j in (5,10,15,20,25,30):
  sel=x[x[k+'_rank']<=((x.groupby('day').log_id.transform('size')*j+99)//100)]
  rows.append([k,j,len(sel),sel.is_anomaly.sum(),*sel.groupby('agent_type').is_anomaly.sum().reindex(['human','robot'],fill_value=0)])
save(pd.DataFrame(rows,columns=['model','pct','k','tp','human','robot']),'budgets')
t=metrics.pivot(index='day',columns='model',values='tp')
signs=np.array(list(itertools.product([-1,1],repeat=7)))
for k in ['B3','B4']:
 diff=(t[k]-t.B1).to_numpy()
 total=signs@diff
 print(k,'minus B1',diff,'p=',np.mean(abs(total)>=abs(sum(diff))))
 save(pd.DataFrame(dict(total=total,extreme=abs(total)>=abs(sum(diff)))),'permutation_'+k)
 if k=='B3':
  print('B3 minus B1 percentile interval',np.quantile([sum(z) for z in itertools.product(diff,repeat=len(diff))],[.025,.975]))
g=metrics.groupby('model').agg(TP=('tp','sum'),K=('k','sum'),positive=('pos','sum'),AP=('ap','mean'))
g['FP']=g.K-g.TP;g['FN']=g.positive-g.TP;g['Precision_pct']=100*g.TP/g.K;g['Recall_pct']=100*g.TP/g.positive
print(g.round(4).to_string());save(g.reset_index(),'summary')
print(t.to_string());print('B4 is exploratory on a previously examined test week.')
ex=score[score.log_id=='log_0071928'].iloc[0]
print('Example',ex.log_id,'day',ex.day,'B1 rank',ex.B1_rank,'B4 rank',ex.B4_rank)
pause('3/3 Save charts computed from this run')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(11,6))
z=g.sort_values('TP')
ax.bar_label(ax.barh(z.index,z.TP,color=['#008676' if n=='B4' else '#28548b' for n in z.index]),padding=6)
ax.set_xlim(0,g.positive.iloc[0]);ax.set_title('BPHAC v1 • Số bất thường được chọn ở mức duyệt 20% mỗi ngày')
fig.tight_layout();fig.savefig(out/'compare.png',dpi=180);plt.close()
fig,ax=plt.subplots(figsize=(11,6));t[['B1','B4']].plot.bar(ax=ax,rot=0,color=['#28548b','#008676'])
for q in ax.containers:ax.bar_label(q,padding=3)
ax.set_title('BPHAC v1 • Số ca đúng theo ngày');ax.set_xlabel('Ngày kiểm tra');ax.margins(y=.15);fig.tight_layout();fig.savefig(out/'days.png',dpi=180)
finish()
