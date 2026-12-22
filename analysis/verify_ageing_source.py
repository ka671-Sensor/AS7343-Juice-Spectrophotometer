"""Audit extracted channel values against source PDF, using Poppler pdftotext."""
from pathlib import Path
import subprocess,re
import pandas as pd
import numpy as np
root=Path(__file__).resolve().parent
p=root/'data/ageing'
source = p/'aged_juice_readings_source.pdf'
if not source.is_file():
    raise SystemExit('Original storage-log PDF is retained separately. See analysis/source_records/README.txt for authorised source-audit instructions.')
s=subprocess.check_output(['pdftotext','-layout',str(source),'-'],text=True)
s=re.sub(r'(?<=A:)\s*','',s);s=re.sub(r'(?<=A:-)\s+','',s)
m=re.findall(r'(\d+)nm:\s*(\d+)\s*,A:\s*([-+]?(?:\d*\.\d+|\d+)|nan)',s,re.I)
w=[405,425,450,475,515,550,555,600,640,690,745]; raw=[];a=[]
for k,r in enumerate(m):
    if r[0]=='405' and [int(q[0]) for q in m[k:k+11]]==w:
        raw.append([int(q[1]) for q in m[k:k+11]]);a.append([float(q[2]) for q in m[k:k+11]])
x=pd.read_csv(p/'aged_spectra_extracted.csv');assert len(x)==len(raw)==495;assert np.array_equal(x[[f'I{i}' for i in w]].values,raw);assert np.allclose(x[[f'A{i}' for i in w]].values,a,atol=1e-10,rtol=0)
print('PASS: all 495 ordered complete spectra match PDF raw counts and printed absorbances exactly (11 channels each). One 11-value group starts with the truncated label 05nm rather than 405nm and is conservatively excluded. Sample headings anchor assignments; copy/footer boundaries remain uncertain.')
