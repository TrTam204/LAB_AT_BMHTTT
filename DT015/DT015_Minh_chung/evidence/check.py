import glob,zipfile,csv,io,hashlib,collections
z=zipfile.ZipFile(glob.glob('*DT015*zip')[0])
def read(n):
 b=z.read(next(i for i in z.namelist() if i.endswith('/'+n+'.csv')))
 print(n,hashlib.sha256(b).hexdigest())
 return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
a=read('published_round3')
print(collections.Counter(i['tier'] for i in a),sum(float(i['median'])>=4 and float(i['iqr'])<=1 for i in a))
for os in ['Windows','Linux']:
 a=read(os+'_ACL_Dataset')
 def rows(x):return collections.Counter(tuple(sorted(r.items())) for r in x)
 print(len(a),len(rows(a)),len(set(r['Path'] for r in a)),len(read(os+'_ACL_Labels')))
 for suf in (['FullControl','NoViolation'] if os=='Windows' else ['NoViolation']):
  b=read(os+'_ACL_'+suf+'_Test')
  print(suf,len(b),sum((rows(a)&rows(b)).values()))
runs=read('Experiment_Runs_Detail')
print(collections.Counter((r['Scenario'],r['TP'],r['FN']) for r in runs))
import xml.etree.ElementTree as ET
s=zipfile.ZipFile(glob.glob('tyaf020*zip')[0])
for name in s.namelist():
 assert s.read(name)==z.read('DT015/sources/tyaf020_supplement_original/'+name)
b=s.read('Appendix A - D.docx')
print('Appendix',hashlib.sha256(b).hexdigest())
t=ET.fromstring(zipfile.ZipFile(io.BytesIO(b)).read('word/document.xml')).find('.//{*}tbl')
a=read('published_round3')
rows=[[ ''.join(x.text or '' for x in c.findall('.//{*}r/{*}t')).strip() for c in r.findall('{*}tc')] for r in t.findall('{*}tr')][1:]
assert len(a)==len(rows)==36
for r,i in zip(rows,a):
 assert r[0]==i['process_id'] and list(map(float,r[2:]))==[float(i[k]) for k in ['mean','median','mode','sd','iqr']]
print('A1 OK')
