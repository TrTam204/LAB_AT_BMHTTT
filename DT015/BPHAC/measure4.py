import time,psutil,statistics,sys,pandas as pd
sys.argv=['thuc_nghiem.py','bphac']
src=open('thuc_nghiem.py').read()
a={'__file__':'thuc_nghiem.py','__name__':'__main__'}
exec(src.split('m=fit()')[0],a)
t=time.perf_counter_ns();u=time.process_time_ns()
exec('m=fit()'+src.split('m=fit()')[1].split('def more')[0],a)
print('TRAIN4',(time.perf_counter_ns()-t)/1e6,(time.process_time_ns()-u)/1e6)
exec('def more'+src.split('def more')[1].split('score=x[[')[0],a)
proc=psutil.Process()
with open('t4.txt','w') as f:
 for day in range(22,29):
  g=a['d'][a['d'].day==day];res=[]
  for j in range(5):
   t=time.perf_counter_ns();u=time.process_time_ns()
   x=a['more'](g);a['fuse'](x,a['role']);x['B4']=x.seq;x['Mix75']=.25*x.B1rank+.75*x.sr
   v=pd.concat([a['ev'](x,k) for k in a['keys']])
   res.append([(time.perf_counter_ns()-t)/1e6,(time.process_time_ns()-u)/1e6,proc.memory_info().rss/2**20])
   assert v.tp.tolist()==a['metrics'].query('day==@day').tp.tolist()
  print(day,len(g),*[round(statistics.median(k),3) for k in zip(*res)],file=f)
