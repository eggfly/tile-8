"""Combine the firmware, fonts and game into a memory image without changing the ROM bytes."""
import argparse
from pathlib import Path as P
p=argparse.ArgumentParser()
p.add_argument('rom',type=P);p.add_argument('out',type=P)
p.add_argument('--font',type=P,required=True,help='80 bytes of small glyphs followed by 160 bytes of large glyphs')
p.add_argument('--ticks',type=int,default=15)
p.add_argument('--quirks',type=lambda x:int(x,0),default=0)
a=p.parse_args()
image=bytearray((P(__file__).resolve().parents[1]/'work'/'boot.bin').read_bytes())
game=a.rom.read_bytes();font=a.font.read_bytes()
if not(0<len(game)<=65024 and len(font)==240 and 1<=a.ticks<=65536 and 0<=a.quirks<=31):p.error('Invalid ROM size, font size, tick count or quirks mask')
image[:240]=font;image[512:512+len(game)]=game
image[0x10828]=a.quirks;image[0x10829:0x1082b]=(a.ticks-1).to_bytes(2,'little')
with a.out.open('xb') as f:f.write(image)
