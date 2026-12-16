"""Build the shared interpreter as 16-bit big-endian words starting at 0x1E000."""
import math,struct
from pathlib import Path
M=bytearray(131072)
words={};labels={};patch=[];pc=0
def org(n):
 global pc
 pc=n
def label(k):
 assert k not in labels,k
 labels[k]=pc
def put(*args):
 global pc
 for n in args:
  assert pc not in words and pc<4096 and 0<=n<65536,(hex(pc),n)
  words[pc]=n;pc+=1
def j(k,cc=0):patch.append((pc,k));put(cc<<12)
def z(k):j(k,1)
def nz(k):j(k,2)
def cy(k):j(k,3)
def nc(k):j(k,4)
def ld(m):put(0x8000+m)
def st(m):put(0x9000+m)
def add(m):put(0xa000+m)
def sub(m):put(0xb000+m)
def mask(m):put(0xc000+m)
def xor(m):put(0xd000+m)
def bor(m):put(0xe000+m)
def adc(m):put(0xf000+m)
def k(n):return 0x800+(n&255)
def lut(n):ld(0xf00+n)
def imm(n):ld(k(n))
def setm(m,v):imm(v);st(m)
def mv(dst,src):ld(src);st(dst)
def pointer(lo):ld(lo);put(PL);ld(lo+1);put(PH)
def savep(lo):put(RL);st(lo);put(RH);st(lo+1)
def tab(pg,f):
 for i in range(256):M[0x10000+pg*256+i]=f(i)&255
VX,VY,KK,R,U,IX=[n<<8 for n in range(9,15)]
PL,PH,SX,MODE,SOUND,RATE,WAIT,END,HALT,INC,ACK,RUN,JUMP,SKIP,GPL,GPH=range(0x6000,0x6010)
RL,RH,RX,KEY,CARRY,FLAG,SHR,SHL,GLO,GHI,XX,YY,N,RNG=range(0x7000,0x700e)
I,DT,ST,SP,HI,PLAN,PITCH,CFG,QS,QH,REM,SX0=0x20,0x22,0x23,0x24,0x25,0x26,0x27,0x28,0x29,0x2a,0x2b,0x2c
VF=15;TMP=0x2d;TMP2=0x2e;TMP3=0x2f
# QS/QH in SRAM set the frame budget. WAIT consumes a pending frame event or waits for the next frame.
org(0x80);ld(REM);z('frame');sub(k(1));st(REM);imm(255);put(SX,RUN)
label('frame');put(WAIT,ACK);j('clock')
org(0x90);label('start');mv(REM,QH);ld(QS);put(SX,RUN)
label('clock');ld(DT);z('st');sub(k(1));st(DT)
label('st');ld(ST);z('start');sub(k(1));st(ST);put(SOUND);j('start')
org(0xb0);label('skip');put(GLO,PL,GHI,PH,SKIP);ld(R);xor(k(240));nz('normal')
put(INC);ld(R);nz('normal');put(SKIP)
label('normal');put(END)
org(0);ld(KK);z('halt')
for code,dest in [(0xee,'ret'),(0xe0,'clear'),(0xfd,'halt'),(0xfe,'mode'),(0xff,'mode'),(0xfb,'horizontal'),(0xfc,'horizontal')]:
 ld(KK);xor(k(code));z(dest)
put(YY);xor(k(12));z('vertical');put(YY);xor(k(13));z('vertical');put(END)
label('halt');put(HALT);j('halt')
label('ret');put(RX);st(SX0);ld(SP);sub(k(2));st(SP);put(SX);ld(IX);put(GPL,RX);add(k(1));put(SX);ld(IX);put(GPH);ld(SX0);put(SX,END)
org(0x100);put(JUMP,END)
org(0x200);put(RX);st(SX0);ld(SP);put(SX,GLO);st(IX);put(RX);add(k(1));put(SX,GHI);st(IX);put(RX);add(k(1));mask(k(31));bor(k(64));st(SP);ld(SX0);put(SX,JUMP,END)
org(0x300);ld(VX);xor(KK);z('skip');put(END)
org(0x400);ld(VX);xor(KK);nz('skip');put(END)
org(0x500);put(N);nz('range');ld(VX);xor(VY);z('skip');put(END)
org(0x600);ld(KK);st(VX);put(END)
org(0x700);ld(VX);add(KK);st(VX);put(END)
org(0x800);put(N,0xa810,0x5900)  # Arithmetic dispatch table at 0x910
org(0x810)
for op in [0,1,2,3,4,5,6,7,14]:
 label('alu'+str(op))
 if op==0:mv(VX,VY);put(END);continue
 if op in (6,14):
  ld(CFG);mask(k(2));z(('sy',op));ld(VX);j(('ss',op));label(('sy',op));ld(VY);label(('ss',op));put(SHR if op==6 else SHL)
 else:
  ld(VY if op==7 else VX);[None,bor,mask,xor,add,sub,None,sub][op](VX if op==7 else VY)
 st(VX)
 if op<=3:
  ld(CFG);mask(k(16));z('normal');imm(0)
 else:put(CARRY)
 st(VF);put(END)
org(0x900);ld(VX);xor(VY);nz('skip');put(END)
org(0xa00);mv(I,KK);put(XX);st(I+1);put(END)
org(0x910)
for n in range(16):j('alu'+str(n) if n in [0,1,2,3,4,5,6,7,14]else 'halt')
org(0xb00);ld(CFG);mask(k(8));z('b0');ld(VX);j('bplus')
label('b0');ld(0)
label('bplus');add(KK);put(GPL,XX);adc(k(0));put(GPH,END)
org(0xc00);put(RNG);mask(KK);st(VX);put(END)
org(0xe00);put(KEY);st(TMP);mask(k(128));z('up');ld(TMP);mask(k(15));xor(VX);nz('up');ld(KK);xor(k(0x9e));z('skip');put(END)
label('up');ld(KK);xor(k(0xa1));z('skip');put(END)
# F-family opcodes
org(0xf00);ld(KK);put(0xa810,0x5600)  # Extended instruction table at 0x610
for n in [0,1,2,7,10,0x15,0x18,0x1e,0x29,0x30,0x33,0x3a,0x55,0x65,0x75,0x85]:
 org(0x610+n);j(('f',n))
def fx(n):label(('f',n))
org(0xf10)
fx(0);put(GLO,PL,GHI,PH,SKIP);mv(I+1,R);put(INC);mv(I,R);put(END)
fx(1);put(XX);mask(k(3));st(PLAN);put(END)
fx(2);pointer(I)
for n in range(16):mv(0x70+n,R);put(INC)
put(END)
fx(7);mv(VX,DT);put(END)
fx(10);put(KEY);mask(k(64));z(('f',10));put(KEY);mask(k(15));st(VX);put(END)
fx(0x15);mv(DT,VX);put(END)
fx(0x18);ld(VX);st(ST);put(SOUND,END)
fx(0x1e);ld(I);add(VX);st(I);ld(I+1);adc(k(0));st(I+1);put(END)
for n,pg in [(0x29,0x13),(0x30,0x14)]:
 fx(n);ld(VX);lut(pg);st(I);setm(I+1,0);put(END)
fx(0x33);pointer(I)
for i in range(3):ld(VX);lut(0x10+i);st(R);put(INC)
put(END)
fx(0x3a);ld(VX);st(PITCH);lut(0x15);put(RATE);ld(VX);lut(0x16);put(RATE,END)
for n in [0x55,0x65,0x75,0x85]:fx(n);j(('transfer',n))
def hz(i):return min(1023,round(4000*2**((i-64)/48)*512/31500))
for i in range(3):tab(0x10+i,lambda a:a//(10**(2-i))%10)
tab(0x13,lambda a:5*(a&15));tab(0x14,lambda a:80+10*(a&15))
tab(0x15,lambda a:hz(a)>>8);tab(0x16,hz)
org(0x520)
label('range');put(RX);st(SX0);pointer(I);put(YY);st(TMP);put(XX,SX);sub(TMP);cy('reverse');imm(1);j('dir')
label('reverse');imm(-1)
label('dir');st(TMP2)
label('move');put(N);xor(k(2));nz('range_rd');mv(R,IX);j('advance')
label('range_rd');mv(IX,R)
label('advance');put(INC,RX);xor(TMP);z('restore');put(RX);add(TMP2);put(SX);j('move')
label('restore');ld(SX0);put(SX,END)
for n in [0x55,0x65,0x75,0x85]:
 label(('transfer',n));put(RX);st(SX0);imm(0);put(SX,XX);st(TMP)
 if n<0x70:pointer(I)
 else:imm(16);put(PL);imm(8);put(PH)
 label(('move',n));reg=R if n<0x70 else U
 if n in (0x55,0x75):mv(reg,IX)
 else:mv(IX,reg)
 put(INC,RX);xor(TMP);z(('done',n));put(RX);add(k(1));put(SX);j(('move',n))
 label(('done',n))
 if n<0x70:ld(CFG);mask(k(4));nz('restore');savep(I)
 j('restore')
# Each display row uses 32 bytes. Consecutive byte pairs hold planes 0 and 1.
# DXYN splits each source byte, checks for collisions and XORs each part. A copy of I advances through the selected planes.
HM,WM,CLIP,COL,ROW,Z,ROWS,SPR,LEFT,RIGHT,YY0,XX0,SS,BASE,PART,SHIFT,ZW=range(0x80,0x91)
for i in range(8):
 tab(0x20+i,lambda a:a>>i)
 tab(0x28+i,lambda a:a<<(8-i))
tab(0x17,lambda a:a<<5);tab(0x18,lambda a:a>>3);tab(0x19,lambda a:(a>>3)*2)
tab(0x1a,lambda a:a<<4);tab(0x1b,lambda a:a>>4)
# SS and SS+1 point to the next sprite byte. PART selects the left or right half of a 16-pixel sprite.
org(0xd00)
ld(VX);st(XX0);ld(VY);st(YY0);setm(VF,0)
ld(PLAN);z('normal');ld(HI);z('drawlo')
setm(HM,63);setm(WM,31);j('dims')
label('drawlo');setm(HM,31);setm(WM,15)
label('dims');ld(CFG);mask(k(1));st(CLIP)
ld(XX0);mask(k(7));st(SHIFT)
ld(XX0);lut(0x19);mask(WM);st(XX0)
ld(YY0);mask(HM);st(YY0)
mv(SS,I);mv(SS+1,I+1)
ld(PLAN);mask(k(1));z('face1');setm(Z,0)
label('face');mv(ROW,YY0);put(N);nz('nrows');imm(16)
label('nrows');st(ROWS)
label('drawrow');ld(ROW);mask(HM);lut(0x17);st(ZW)
ld(XX0);bor(Z);st(COL);setm(PART,0)
label('src');pointer(SS);mv(SPR,R);put(INC);savep(SS)
ld(SHIFT);add(k(0x80));put(0x5a00)
label('mix');ld(CLIP);z('inside');ld(HM);sub(ROW);nc('nextbyte')
label('inside');ld(ROW);mask(HM);lut(0x18);put(PH)
for b in [LEFT,RIGHT]:
 ld(b);z(('zero',b));ld(CLIP);z(('ok',b));ld(WM);sub(COL);nc(('zero',b))
 label(('ok',b));ld(COL);mask(WM);bor(ZW);put(PL)
 ld(U);mask(b);z(('miss',b));setm(VF,1)
 label(('miss',b));ld(U);xor(b);st(U)
 label(('zero',b))
 if b==LEFT:ld(COL);add(k(2));st(COL)
label('nextbyte');put(N);nz('nextrow');ld(PART);nz('nextrow');setm(PART,1);j('src')
label('nextrow');ld(ROW);add(k(1));st(ROW);ld(ROWS);sub(k(1));st(ROWS);nz('drawrow')
ld(Z);nz('normal');ld(PLAN);mask(k(2));z('normal')
label('face1');setm(Z,1);j('face')
for n in range(8):
 org(0xa80+n);j(('shift',n))
org(0xa90)
for n in range(8):
 label(('shift',n));ld(SPR);lut(0x20+n);st(LEFT);ld(SPR);lut(0x28+n);st(RIGHT);j('mix')
# Clear the display and switch resolutions. Low resolution uses the first 16 bytes of each row.
org(0x110)
label('mode');ld(KK);mask(k(1));st(HI);put(MODE);imm(3);j('clr')
label('clear');ld(PLAN);z('normal')
label('clr');st(Z);ld(HI);z('clrlo');setm(ROWS,64);j('clrptr')
label('clrlo');setm(ROWS,32)
label('clrptr');imm(0);put(PL,PH)
label('clrrow');ld(Z);xor(k(3));nz('oneplane')
imm(0)
for _ in range(16):st(U);put(INC)
ld(HI);z('pad');imm(0)
for _ in range(16):st(U);put(INC)
j('clrnext')
label('oneplane');ld(Z);xor(k(1));z('clr1')
for start in [1,0]:
 if not start:label('clr1')
 if start:put(INC)
 imm(0)
 for i in range(8):
  st(U);put(INC)
  if not start or i!=7:put(INC)
 ld(HI);z('pad')
 if start:put(INC)
 imm(0)
 for i in range(8):
  st(U);put(INC)
  if not start or i!=7:put(INC)
 j('clrnext')
label('pad');put(*([INC]*16))
label('clrnext');ld(ROWS);sub(k(1));st(ROWS);nz('clrrow');put(END)
# Vertical scroll starts at the far edge. Horizontal scroll buffers each row and shifts it by four bits. Both reuse the row transfer logic.
org(0x220)
SRC,DST,STEP,HEIGHT,OFF,DIR=range(0x94,0x9a)
label('vertical');label('horizontal');ld(PLAN);z('normal');ld(HI);z('scrlow');imm(64);j('scrdim')
label('scrlow');imm(32)
label('scrdim');st(HEIGHT);st(ROWS);put(YY);xor(k(12));z('down')
setm(DST,0);setm(STEP,1);put(YY);xor(k(13));z('scrup');imm(0);j('srcoff')
label('scrup');put(N);j('srcoff')
label('down');setm(STEP,-1);ld(HEIGHT);sub(k(1));st(DST);put(N);st(TMP);imm(0);sub(TMP)
label('srcoff');st(OFF)
label('scrrow');ld(DST);add(OFF);st(SRC);sub(HEIGHT);cy('emptyrow')
def rowptr(addr):
 ld(addr);lut(0x17);put(PL);ld(addr);lut(0x18);put(PH)
rowptr(SRC)
for t in range(32):mv(0x100+t,U);put(INC)
j('rowdata')
label('emptyrow');imm(0)
for t in range(32):st(0x100+t)
label('rowdata');rowptr(DST);j('shiftrow')
org(0x310)
label('shiftrow');ld(KK);xor(k(0xfb));z('right');ld(KK);xor(k(0xfc));z('left');j('write')
# Shift right from the last byte and left from the first byte.
for direction,start in [('right',0x410),('left',0x710)]:
 org(start);label(direction)
 for i in (reversed(range(32))if direction=='right' else range(32)):
  t=0x100+i;ld(t);lut(0x1b if direction=='right'else 0x1a);st(t)
  if (i>=2 if direction=='right' else i<30):
   if direction=='left' and i in [14,15]:ld(HI);z(('noadj',i))
   ld(t+(-2 if direction=='right'else 2));lut(0x1a if direction=='right'else 0x1b);bor(t);st(t)
   if direction=='left' and i in [14,15]:label(('noadj',i))
 j('write')
org(0xc10);label('write')
for i in range(32):
 if i==16:ld(HI);z('rowdone')
 ld(PLAN);mask(k(1<<(i%2)));z(('nowrite',i));mv(U,0x100+i)
 label(('nowrite',i));put(INC)
label('rowdone');ld(DST);add(STEP);st(DST);ld(ROWS);sub(k(1));st(ROWS);nz('scrrow');put(END)
for pos,name in patch:words[pos]|=labels[name]
for pos,value in words.items():struct.pack_into('>H',M,0x1e000+2*pos,value)
M[0x10824]=64;M[0x10826]=1;M[0x10827]=64;M[0x10870:0x10880]=bytes([240])*16
if __name__=='__main__':
 Path('work').mkdir(exist_ok=True)
 Path('work/boot.bin').write_bytes(M)
 print(len(words),'words',len(M),'bytes')
