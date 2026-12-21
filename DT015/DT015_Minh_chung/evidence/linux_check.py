import tempfile,os,ctypes as c,platform,datetime
from pathlib import Path
lib=c.CDLL('libacl.so.1',use_errno=True)
lib.acl_get_file.restype=c.c_void_p
lib.acl_to_text.restype=c.c_void_p
print(platform.system(),platform.release(),datetime.datetime.now(datetime.timezone.utc).isoformat())
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp)/'DT015.txt'
 p.write_text('DT015')
 original=p.stat().st_mode&0o777
 print('Initial mode',oct(original))
 assert original & 0o600==0o600
 try:
  for phase,mode in [('Before',original),('Owner read only',0o400),('Restore',original)]:
   if phase!='Before':p.chmod(mode)
   acl=c.c_void_p(lib.acl_get_file(os.fsencode(p),0x8000))
   if acl.value:lib.acl_free(acl);print('ACL handle available, no ACL evaluation')
   else: print('ACL read:',os.strerror(c.get_errno()))
   print(phase,oct(p.stat().st_mode&0o777),'read',p.read_text()=='DT015')
   assert p.read_text()=='DT015' and p.stat().st_mode&0o777==mode
 finally:p.chmod(original)
print('PASS: mode bits and readback only. No M1 or Windows test.')
