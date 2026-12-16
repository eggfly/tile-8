from preload import preload
from io import BytesIO
class Mock:
 def __init__(self):self.cs=1;self.mode=0;self.data=bytearray(131072);self.done=False
 def value(self,x):self.cs=x
 def write(self,b):
  assert not self.cs and not self.done
  self.cmd=b[0];self.a=int.from_bytes(b[1:4],'big')
  if self.cmd==1:self.mode=b[1]
  elif self.cmd==2:self.data[self.a:self.a+256]=b[4:]
  elif self.cmd==0x38:self.done=True
  else:assert self.cmd in [3,5]
 def read(self,n,dummy):
  assert self.cs==0
  return bytes([self.mode])if self.cmd==5 else bytes(self.data[self.a:self.a+n])
m=Mock();released=[]
data=bytes((x^(x>>8)^(x>>16))&255 for x in range(131072))
preload(m,m,BytesIO(data),lambda:released.append(1))
assert m.data==data and m.cs==1 and released==[1] and m.done
print('PASS 512 blocks checked, EQIO and release')
