"""Serial logger for deployed firmware. Close other serial clients first."""
from datetime import datetime
from pathlib import Path
import time, serial
from serial.tools import list_ports

def main():
 print('Detected ports:', ', '.join(p.device for p in list_ports.comports()))
 port=input('COM port: ').strip(); target=Path('spectra_'+datetime.now().strftime('%Y%m%d_%H%M%S')+'.txt'); blank=None
 with serial.Serial(port,115200,timeout=1,write_timeout=3) as dev, target.open('a',encoding='utf-8') as log:
  time.sleep(3); dev.reset_input_buffer()
  while True:
   cmd=input('b=calibrate, m=measure, q=quit: ').strip().lower()
   if cmd=='q': break
   if cmd not in ('b','m'): continue
   if cmd=='m' and blank is None: print('Calibrate first.'); continue
   label=input('Sample label: ').strip() if cmd=='m' else 'WATER CALIBRATION'
   log.write('\n'+label+'\n'+datetime.now().isoformat()+'\n');
   if cmd=='m': log.write(blank+'\n')
   if cmd=='b': blank=None
   dev.write((cmd+'\n').encode()); end=time.monotonic()+180; finished=False; last=None
   while time.monotonic()<end:
    line=dev.readline().decode('utf-8',errors='replace').strip()
    if not line:
     if finished and last and time.monotonic()-last>2: break
     continue
    print(line); log.write(line+'\n'); log.flush()
    if cmd=='b' and line.startswith('Blank reference:'): blank=line
    if cmd=='b' and 'Blank calibration complete' in line: finished=True; break
    if 'failed' in line.lower() or 'Invalid blank' in line: blank=None if cmd=='b' else blank; break
    if cmd=='m' and line.startswith('Prediction:'): finished=True
    last=time.monotonic()
   if not finished:
    if cmd=='b': blank=None
    print('Incomplete operation; retain log and check device before retry.')
 print('Saved',target)
if __name__=='__main__':main()
