#!/usr/bin/env python3
"""Card decks for the general ledger under OS/360 (user MVS). Usage: jobs.py JOB [ARGUMENTS] > DECK
hueb [PROGRAM...]   compile into GIRO.LOAD (they share GIRODAT with the current accounts)
hsum DAY            after the evening: totals of current accounts, loans and savings by branch, as cards on HAUPT.SUMMEN (DAY YYMMDD). Savings from the counters' tape (kasse/day.sh morning) on drive 581"""
import importlib.util, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
def load(name, p): spec = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
giro = load('giro_jobs', HERE.parent / 'giro/jobs.py'); mvt = giro.mvt; PROGRAMS = 'hsumme',
def hueb(*names):
    names = names or PROGRAMS; steps = ''.join(mvt.schritte(p.upper(), i, n=str(i)) for i, p in enumerate(names)).replace('BANK.LOAD', 'GIRO.LOAD').replace('//SYSLIB   DD DSN=SYS1.COBLIB,DISP=SHR', '//SYSLIB   DD DSN=SYS1.COBLIB,DISP=SHR\n//         DD DSN=GIRO.LOAD,DISP=SHR')
    return mvt.job('HUEB', steps, *((HERE / f'{p}.cobol').read_text() for p in names))
CARDS = 'RECFM=FB,LRECL=80,BLKSIZE=6400'; NONE = f'DUMMY,DCB=({CARDS})'; NEW = f"DSN=HAUPT.SUMMEN,DISP=(NEW,CATLG,DELETE),\n//             UNIT=3330,VOL=SER=BANK04,SPACE=(TRK,(5,5)),\n//             DCB=({CARDS})"
def hsum(day):
    def step(name, k, old, tape=NONE): return f"""//{name:8} EXEC PGM=HSUMME,COND=(0,NE)
{giro.LIB}//STAMALT  DD {old}
//STAMNEU  DD DUMMY,DCB=(LRECL=120,BLKSIZE=6000,RECFM=FB)
//SPAREIN  DD {tape}
//SUMMEN   DD {NEW if k == 0 else 'DSN=HAUPT.SUMMEN,DISP=(MOD,KEEP)'}
//WAHL     DD *
##{k}
/*
"""
    empty = 'DUMMY,DCB=(LRECL=120,BLKSIZE=6000,RECFM=FB)'
    return mvt.job('HSUM', mvt.weg('HAUPT.SUMMEN') + step('GIRO', 0, f'DSN={giro.GEN(0)},DISP=SHR') + step('DARLEHEN', 1, 'DSN=DARL.STAMM,DISP=SHR')
        + step('SPAREN', 2, empty, 'UNIT=581,VOL=(,RETAIN,SER=KASSEI),LABEL=(1,NL),\n//             DISP=(OLD,PASS),DCB=(RECFM=FB,LRECL=80,BLKSIZE=8000)')
        + '//ZEIGEN   EXEC PGM=IEBGENER,COND=(0,NE)\n//SYSPRINT DD SYSOUT=A\n//SYSIN    DD DUMMY\n//SYSUT1   DD DSN=HAUPT.SUMMEN,DISP=SHR\n//SYSUT2   DD SYSOUT=A,DCB=(RECFM=F,LRECL=80,BLKSIZE=80)\n', *(b + day for b in 'GDS'))
if __name__ == '__main__': sys.stdout.write(globals()[sys.argv[1]](*sys.argv[2:]))
