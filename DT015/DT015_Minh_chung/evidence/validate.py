import pandas as pd,numpy as np,itertools
t=pd.read_csv('test.csv').pivot(index='day',columns='model',values='tp')
d=(t.B3-t.B1).to_numpy()
r=np.array([sum(z) for z in itertools.product(d,repeat=len(d))])
print('Days',d,'Bootstrap N',len(r),'CI TP',np.quantile(r,[.025,.975]))
a=pd.read_csv('amazon_scores.csv')
for k in ['B1','B3']:print('Amazon',k,a.sort_values([k,'tie'],ascending=[False,True]).truth.head(1311).sum())
e=pd.read_csv('events.csv',low_memory=False)
b=pd.read_csv('scores.csv').merge(e[['log_id','agent_type']],validate='one_to_one')
for k in ['B1','B3']:
 q=pd.concat([g.head((len(g)+4)//5) for _,g in b.sort_values([k,'tie'],ascending=[False,True]).groupby('day')])
 print(k,len(q),q.groupby('agent_type').is_anomaly.sum().to_dict())
c=pd.read_csv('case_results.csv',dtype=str);print('Unknown',list(c[c.label=='?'].id))
print('M0 errors',list(c[(c.M0!=c.label)&(c.label!='?')].id))
