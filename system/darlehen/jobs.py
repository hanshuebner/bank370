#!/usr/bin/env python3
"""Card decks for the loans under OS/360 MVT (user MVS). Usage: jobs.py JOB [DIRECTORY]. The programs share GIRODAT and GIRO.LOAD with the current accounts.
lueb: compile. lkonv DIR: conversion, all loans into an empty master file. lmon DIR: a month: new loans and changes, instalments, comparison of every loan. DIR comes from loans.py."""
import importlib.util, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
def load(name, p): spec = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
giro = load('giro_jobs', HERE.parent / 'giro/jobs.py'); mvt = giro.mvt; PROGRAMS = 'darlneu', 'darlrate', 'darlpruf'
def source(p): return (HERE / f'{p}.cobol').read_text().replace('           COPY DARLKTO.\n', (HERE / 'darlkto.copy').read_text())
def lueb(d=None):
    steps = ''.join(mvt.schritte(p.upper(), i, n=str(i)) for i, p in enumerate(PROGRAMS)).replace('BANK.LOAD', 'GIRO.LOAD').replace('//SYSLIB   DD DSN=SYS1.COBLIB,DISP=SHR', '//SYSLIB   DD DSN=SYS1.COBLIB,DISP=SHR\n//         DD DSN=GIRO.LOAD,DISP=SHR')
    return mvt.job('LUEB', steps, *map(source, PROGRAMS))
def disk(dsn, n, vol='BANK03'): return f"DSN={dsn},DISP=(NEW,CATLG,DELETE),\n//             UNIT=3330,VOL=SER={vol},SPACE=(CYL,(10,5),RLSE),\n//             {giro.FB(n, 6000 if n == 120 else 6400)}"
DUMMY = 'DUMMY,DCB=(LRECL=120,BLKSIZE=6000,RECFM=FB)'
def step(name, pgm, old, new, more): return f"//{name:8} EXEC PGM={pgm},COND=(0,NE)\n{giro.LIB}//STAMALT  DD {old}\n//STAMNEU  DD {new}\n{more}"
def run(name, d, conv):
    """Old master file DARL.STAMM is kept as DARL.STAMALT until the next month."""
    d = Path(d); old = DUMMY if conv else 'DSN=DARL.STAMM,DISP=SHR'
    return mvt.job(name, mvt.weg('DARL.MIT', 'DARL.STAMNEU', 'DARL.AUFTRAG') + step('NEUE', 'DARLNEU', old, disk('DARL.MIT', 120), '//KARTEN   DD *\n##0\n/*\n')
        + step('RATEN', 'DARLRATE', 'DSN=DARL.MIT,DISP=(OLD,DELETE,KEEP)', disk('DARL.STAMNEU', 120), f"//AUFTRAG  DD {disk('DARL.AUFTRAG', 80, 'BANK04')}\n//MONATK   DD *\n##1\n/*\n")
        + step('PRUEFEN', 'DARLPRUF', 'DSN=DARL.STAMNEU,DISP=SHR', DUMMY, '//SOLL     DD *\n##2\n/*\n')
        + """//ALT      EXEC PGM=IEHPROGM,COND=(0,NE)
//SYSPRINT DD SYSOUT=A
//DD1      DD UNIT=3330,VOL=SER=BANK03,DISP=OLD
//SYSIN    DD *
##3
/*
""", *((d / f).read_text() for f in ('neu', 'monat', 'soll')), '\n'.join(([] if conv else [' SCRATCH DSNAME=DARL.STAMALT,VOL=3330=BANK03,PURGE', ' UNCATLG DSNAME=DARL.STAMALT', ' RENAME DSNAME=DARL.STAMM,VOL=3330=BANK03,NEWNAME=DARL.STAMALT', ' UNCATLG DSNAME=DARL.STAMM', ' CATLG DSNAME=DARL.STAMALT,VOL=3330=BANK03']) + [' RENAME DSNAME=DARL.STAMNEU,VOL=3330=BANK03,NEWNAME=DARL.STAMM', ' UNCATLG DSNAME=DARL.STAMNEU', ' CATLG DSNAME=DARL.STAMM,VOL=3330=BANK03']))
def lkonv(d): return run('LKONV', d, True)
def lmon(d): return run('LMON', d, False)
if __name__ == '__main__': sys.stdout.write(globals()[sys.argv[1]](*sys.argv[2:]))
