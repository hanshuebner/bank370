#!/usr/bin/env python3
"""Card decks for the current accounts under OS/360 MVT (user MVS). Usage: jobs.py JOB [DIRECTORY] > DECK
Jobs: gueb (compile all programs), glad (master file, orders and expected balances from the tape made by data.py and tape.py, mounted as 580), gabend DIR (the evening run), gpruf DIR (compare every account)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'mvt'))
import importlib.util
spec = importlib.util.spec_from_file_location('mvt_jobs', HERE.parent / 'mvt/jobs.py'); mvt = importlib.util.module_from_spec(spec); spec.loader.exec_module(mvt)
PROGRAMS = 'girodat', 'girolade', 'giroteil', 'girodisp', 'girobuch', 'giropruf', 'girodruc'
FB = lambda n, b: f'DCB=(RECFM=FB,LRECL={n},BLKSIZE={b})'
def new(dsn, cyl, n=80, b=6400): return f"DSN={dsn},DISP=(NEW,CATLG,DELETE),\n//             UNIT=3330,VOL=SER=WORKA0,SPACE=(CYL,({cyl},5),RLSE),\n//             {FB(n, b)}"
def source(p): return (HERE / f'{p}.cobol').read_text().replace('           COPY GIROKTO.\n', (HERE / 'girokto.copy').read_text())
def gueb():
    lib = """//LIB      EXEC PGM=IEFBR14
//LOAD     DD DSN=GIRO.LOAD,DISP=(NEW,CATLG),UNIT=3330,
//             VOL=SER=WORKA0,SPACE=(CYL,(5,1,20)),
//             DCB=(RECFM=U,BLKSIZE=7294)
"""
    steps = ''.join(mvt.schritte(p.upper(), i, n=str(i)) for i, p in enumerate(PROGRAMS)).replace('BANK.LOAD', 'GIRO.LOAD').replace('//SYSLIB   DD DSN=SYS1.COBLIB,DISP=SHR', '//SYSLIB   DD DSN=SYS1.COBLIB,DISP=SHR\n//         DD DSN=GIRO.LOAD,DISP=SHR')
    return mvt.job('GUEB', mvt.weg('GIRO.LOAD', 'BANK.SPARALT', 'BANK.SPARNEU', 'BANK.GIRO', 'BANK.PROTOK', 'BANK.AUFTRAG', 'BANK.SOLL', 'BANK.POSTEN') + lib + steps, *map(source, PROGRAMS))
LIB = '//STEPLIB  DD DSN=GIRO.LOAD,DISP=SHR\n//SYSOUT   DD SYSOUT=A\n//SYSUDUMP DD SYSOUT=A\n'
def tape(n): return f"UNIT=580,VOL=(,RETAIN,SER=GIROEI),LABEL=({n},NL),\n//             DISP=(OLD,PASS),{FB(80, 8000)}"
def gen(name, dsn, cyl, n):
    """Copy file n of the tape to disk."""
    return f"""//{name:8} EXEC PGM=IEBGENER,COND=(0,NE)
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT2   DD {new(dsn, cyl)}
//SYSUT1   DD {tape(n)}
"""
def glad(d=None):
    return mvt.job('GLAD', mvt.weg('GIRO.STAMM', 'GIRO.AUFTRAG', 'GIRO.SOLL') + f"""//LADEN    EXEC PGM=GIROLADE
{LIB}//STAMNEU  DD {new('GIRO.STAMM', 25, 120, 6000)}
//KARTEN   DD {tape(1)}
""" + gen('A', 'GIRO.AUFTRAG', 25, 2) + gen('S', 'GIRO.SOLL', 20, 3))
def sort(name, a, b, cyl, fields, work=40):
    """Sort data set a into b."""
    wk = ''.join(f'//SORTWK0{i} DD UNIT=2314,VOL=SER=SORTA0,SPACE=(CYL,({work}),,CONTIG)\n' for i in (1, 2, 3))
    return f"""//{name:8} EXEC PGM=SORT,PARM='MSG=AP',COND=(0,NE)
//SYSOUT   DD SYSOUT=A
//SORTLIB  DD DSN=SYS1.SORTLIB,DISP=SHR
{wk}//SORTIN   DD DSN={a},DISP=OLD
//SORTOUT  DD {new(b, cyl)}
//SYSIN    DD *
 SORT FIELDS=({fields}),SIZE=E80000
 END
/*
"""
def gabend(d, lines=400):
    """The evening run. lines: how many lines of statements are printed (0: all, about 160,000)."""
    y, m, t = next(l.split()[1] for l in open(Path(d) / 'plan') if l.startswith('day')).split('-')
    return mvt.job('GABEND', mvt.weg('GIRO.TEIL', 'GIRO.TEILS', 'GIRO.BUCH', 'GIRO.BUCHS', 'GIRO.OFFEN', 'GIRO.STAMNEU', 'GIRO.AUSZUG', 'GIRO.AUSZUGS', 'GIRO.DIVERSE') + f"""//TEILEN   EXEC PGM=GIROTEIL
{LIB}//AUFTRAG  DD DSN=GIRO.AUFTRAG,DISP=SHR
//TEIL     DD {new('GIRO.TEIL', 25)}
""" + sort('SORT1', 'GIRO.TEIL', 'GIRO.TEILS', 25, '1,17,CH,A') + f"""//DISPO    EXEC PGM=GIRODISP,COND=(0,NE)
{LIB}//STAMALT  DD DSN=GIRO.STAMM,DISP=SHR
//STAMNEU  DD DUMMY,DCB=(LRECL=120,BLKSIZE=6000,RECFM=FB)
//TEIL     DD DSN=GIRO.TEILS,DISP=SHR
//BUCHUNG  DD {new('GIRO.BUCH', 25)}
//OFFEN    DD {new('GIRO.OFFEN', 1)}
""" + sort('SORT2', 'GIRO.BUCH', 'GIRO.BUCHS', 25, '1,17,CH,A') + f"""//BUCHEN   EXEC PGM=GIROBUCH,COND=(0,NE)
{LIB}//STAMALT  DD DSN=GIRO.STAMM,DISP=SHR
//STAMNEU  DD {new('GIRO.STAMNEU', 25, 120, 6000)}
//BUCHUNG  DD DSN=GIRO.BUCHS,DISP=SHR
//AUSZUG   DD {new('GIRO.AUSZUG', 60)}
//DIVERSE  DD {new('GIRO.DIVERSE', 1)}
//DATUMK   DD *
##0
/*
""" + sort('SORT3', 'GIRO.AUSZUG', 'GIRO.AUSZUGS', 60, '1,15,CH,A', 64) + f"""//DRUCK    EXEC PGM=GIRODRUC,COND=(0,NE)
{LIB}//AUSZUG   DD DSN=GIRO.AUSZUGS,DISP=SHR
//LISTE    DD SYSOUT=A,DCB=(RECFM=FA,LRECL=133,BLKSIZE=133)
//GRENZE   DD *
##1
/*
""", f'{t}{m}{y[2:]}', f'{int(lines):07d}')
def gpruf(d=None):
    return mvt.job('GPRUF', f"""//PRUEFEN  EXEC PGM=GIROPRUF
{LIB}//STAMALT  DD DSN=GIRO.STAMNEU,DISP=SHR
//STAMNEU  DD DUMMY,DCB=(LRECL=120,BLKSIZE=6000,RECFM=FB)
//SOLL     DD DSN=GIRO.SOLL,DISP=SHR
""")
if __name__ == '__main__': sys.stdout.write(globals()[sys.argv[1]](*sys.argv[2:]))
