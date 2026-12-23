#!/usr/bin/env python3
"""extract.py LISTING > auszuege.txt : the statements out of a listing of job qdruck, one record of 80 characters per line, with the account number in front."""
import re, sys
no = None
for l in open(sys.argv[1], encoding='latin-1'):
    l = l.rstrip().replace('\f', ''); m = re.match(r'\s*KONTO (\d{8})  ', l)
    if m: no = m[1]
    elif not re.match(r'\s*\d\d\.\d\d\.', l) and 'SALDO' not in l: no = None if l.strip() else no
    if no and l.strip(): print(f'01{no}{"":6}{l.strip()[:64]}')
