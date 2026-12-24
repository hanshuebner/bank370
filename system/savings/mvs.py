#!/usr/bin/env python3
"""The savings programs under OS/360 (user MVS): card decks. Side by side with CMS until they are in charge (decision 84). Usage: mvs.py JOB [ARGUMENTS] > DECK
sidx                    once: the generations of accounts and posted cards, and the pattern they need
sueb                    compile the programs into SPAR.LOAD; the sources are the ones CMS uses
slad YEAR LAST          the accounts from the tape of kasseaus.exec (drive 581) as a new generation; the rates of YEAR; LAST (YYMMDD) is the last evening in them
stag N DIR DAY [LIST]   evening N of a week (job STAGN): DIR/DAY-gut.deck is checked, sorted, posted; LIST: with the lists for the branches
svgl                    every account, all 80 characters, against the tape of kasseaus.exec from the same evening
Accounts (SPAR.STAMM) and posted cards (SPAR.GEBUCHT) become valid at the end of one and the same step. So an evening that was cut off is simply run again, and an evening that is posted is refused by TAGPRUEF: its cards are not later than the last ones posted."""
import importlib.util, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
def load(name, p): spec = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
mvt = load('mvt_jobs', HERE.parent / 'mvt/jobs.py')
PROGRAMS = 'sparbuch', 'tagpruef', 'tagliste', 'bestlist', 'hspar'; PACK = 'PERMA0'; FB = 'RECFM=FB,LRECL=80,BLKSIZE=6400'
LIB = '//STEPLIB  DD DSN=SPAR.LOAD,DISP=SHR\n//SYSOUT   DD SYSOUT=A\n//SYSUDUMP DD SYSOUT=A\n'
def new(dsn, cyl, disp='CATLG', dcb=FB): return f"DSN={dsn},DISP=(NEW,{disp},DELETE),\n//             UNIT=3330,VOL=SER={PACK},SPACE=(CYL,({cyl},2),RLSE),\n//             DCB=({dcb})"
def gen(dsn, cyl, disp='CATLG'): return new(f'{dsn}(+1)', cyl, disp, 'SPAR.MODELL,' + FB)
TAPE = "UNIT=581,VOL=(,RETAIN,SER=KASSEI),LABEL=(1,NL),\n//             DISP=(OLD,PASS),DCB=(RECFM=FB,LRECL=80,BLKSIZE=8000)"
def copy(name, out, src): return f"//{name:8} EXEC PGM=IEBGENER,COND=(0,NE)\n//SYSPRINT DD SYSOUT=A\n//SYSIN    DD DUMMY\n//SYSUT2   DD {out}\n//SYSUT1   DD {src}\n"
def sort(name, a, out, fields, after='(OLD,DELETE)'):
    work = ''.join(f'//SORTWK0{i} DD UNIT=2314,VOL=SER=SORTA0,SPACE=(CYL,(8),,CONTIG)\n' for i in (1, 2, 3))
    return f"//{name:8} EXEC PGM=SORT,PARM='MSG=AP',COND=(0,NE)\n//SYSOUT   DD SYSOUT=A\n//SORTLIB  DD DSN=SYS1.SORTLIB,DISP=SHR\n{work}//SORTIN   DD DSN={a},DISP={after}\n//SORTOUT  DD {out}\n//SYSIN    DD *\n SORT FIELDS=({fields})\n END\n/*\n"
def sidx():
    return mvt.job('SIDX', f"""//MODELL   EXEC PGM=IEFBR14
//M        DD DSN=SPAR.MODELL,DISP=(NEW,CATLG),UNIT=3330,
//             VOL=SER={PACK},SPACE=(TRK,0),
//             DCB=({FB})
//INDEX    EXEC PGM=IEHPROGM
//SYSPRINT DD SYSOUT=A
//DD1      DD UNIT=3330,VOL=SER={PACK},DISP=OLD
//SYSIN    DD *
 BLDG INDEX=SPAR.STAMM,ENTRIES=3,DELETE
 BLDG INDEX=SPAR.GEBUCHT,ENTRIES=3,DELETE
/*
""")
def sueb():
    steps = ''.join(mvt.schritte(p.upper(), i, n=str(i)) for i, p in enumerate(PROGRAMS)).replace('BANK.LOAD', 'SPAR.LOAD')
    lib = f"//LIB      EXEC PGM=IEFBR14\n//LOAD     DD DSN=SPAR.LOAD,DISP=(NEW,CATLG),UNIT=3330,\n//             VOL=SER={PACK},SPACE=(CYL,(3,1,20)),\n//             DCB=(RECFM=U,BLKSIZE=7294)\n"
    return mvt.job('SUEB', mvt.weg('SPAR.LOAD') + lib + steps, *(mvt.cobol(HERE / f'{p}.cobol') for p in PROGRAMS))
def rates(year):
    """The cards of ZINSSATZ DATEN: the rate on 1 January and every change in the year."""
    sys.path.insert(0, str(ROOT / 'tools')); from books import read, BANK
    r = [(x['from'], int(x['rate'])) for x in read(BANK / 'savings-rates.csv')]; first = [v for d, v in r if d <= f'{year}-01-01'][-1]
    return '\n'.join([f'0101{first:04d}'] + [f'{d[8:]}{d[5:7]}{v:04d}' for d, v in r if d[:4] == str(year) and d[5:] != '01-01'])
def slad(year, last):
    card = f'{"0" * 24}{last[4:]}{last[2:4]}{last[:2]}'
    return mvt.job('SLAD', mvt.weg('SPAR.SATZ', 'SPAR.STELLEN') + copy('SATZ', new('SPAR.SATZ', 1), '*\n##0\n/*') + copy('STELLEN', new('SPAR.STELLEN', 1), '*\n##1\n/*')
        + copy('KONTEN', gen('SPAR.STAMM', 22), TAPE) + copy('KARTEN', gen('SPAR.GEBUCHT', 1), '*\n##2\n/*'), rates(year), (HERE / 'stellen.daten').read_text().rstrip('\n'), card)
def stag(n, d, day, lists=''):
    cards = (Path(d) / f'{day}-gut.deck').read_text().split('\n', 1)[1].rstrip('\n'); assert not (Path(d) / f'{day}.kasse').exists(), 'a day at the counters: their cards are not in this job yet'
    text = mvt.weg('SPAR.GUT', 'SPAR.LISTE', 'SPAR.LISTS', 'SPAR.SUMMEN') + f"""//PRUEFEN  EXEC PGM=TAGPRUEF
{LIB}//STELLDAT DD DSN=SPAR.STELLEN,DISP=SHR
//LETZTER  DD DSN=SPAR.GEBUCHT(0),DISP=SHR
//GUTDAT   DD {new('SPAR.GUT', 1)}
//KARTEN   DD *
##0
/*
""" + sort('SORT1', 'SPAR.GUT', gen('SPAR.GEBUCHT', 1, 'PASS'), '1,8,CH,A,19,6,CH,A') + f"""//BUCHEN   EXEC PGM=SPARBUCH,COND=(0,NE)
{LIB}//ALTDAT   DD DSN=SPAR.STAMM(0),DISP=SHR
//SATZDAT  DD DSN=SPAR.SATZ,DISP=SHR
//LISTE    DD {new('SPAR.LISTE', 4, dcb='RECFM=FB,LRECL=133,BLKSIZE=6384')}
//POSTEN   DD DSN=SPAR.GEBUCHT(+1),DISP=(OLD,CATLG,DELETE)
//NEUDAT   DD {gen('SPAR.STAMM', 22)}
//SUMMEN   EXEC PGM=HSPAR,COND=(0,NE)
{LIB}//SPARKTO  DD DSN=SPAR.STAMM(+1),DISP=SHR
//SUMMEN   DD {new('SPAR.SUMMEN', 1)}
//TAGK     DD *
##1
/*
"""
    if lists: text += sort('SORT2', 'SPAR.LISTE', new('SPAR.LISTS', 4, dcb='RECFM=FB,LRECL=133,BLKSIZE=6384'), '12,2,CH,A,2,8,CH,A') + f"""//LISTEN   EXEC PGM=TAGLISTE,COND=(0,NE)
{LIB}//SORTLIST DD DSN=SPAR.LISTS,DISP=SHR
//STELLDAT DD DSN=SPAR.STELLEN,DISP=SHR
//DRUCK    DD SYSOUT=A,DCB=(RECFM=FA,LRECL=133,BLKSIZE=133)
"""
    return mvt.job(f'STAG{n}', text, cards, day[2:].replace('-', ''))
def svgl():
    return mvt.job('SVGL', f"""//VERGL    EXEC PGM=IEBCOMPR
//SYSPRINT DD SYSOUT=A
//SYSUT1   DD DSN=SPAR.STAMM(0),DISP=SHR
//SYSUT2   DD {TAPE}
//SYSIN    DD *
 COMPARE TYPORG=PS
/*
""")
if __name__ == '__main__': sys.stdout.write(globals()[sys.argv[1]](*sys.argv[2:]))
