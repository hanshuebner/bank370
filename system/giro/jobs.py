#!/usr/bin/env python3
"""Card decks for the current accounts under OS/360 MVT (user MVS). Usage: jobs.py JOB [DIRECTORY] > DECK
Jobs: gueb (compile all programs), glad (master file, orders and expected balances from the tape made by data.py and tape.py, mounted as 580), gabend DIR (the evening run), gpruf DIR (compare every account)."""
import os, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'mvt'))
import importlib.util
spec = importlib.util.spec_from_file_location('mvt_jobs', HERE.parent / 'mvt/jobs.py'); mvt = importlib.util.module_from_spec(spec); spec.loader.exec_module(mvt)
PROGRAMS = 'girodat', 'girolade', 'giroteil', 'girodisp', 'girobuch', 'giropruf', 'girodruc', 'giroabsl', 'girodaue', 'giroaend', 'giroausz', 'giroausk', 'giroabsa', 'giroums', 'giroarch', 'girozwei', 'giromorg', 'giromdru'
FB = lambda n, b: f'DCB=(RECFM=FB,LRECL={n},BLKSIZE={b})'
PACK = {'BANK03': ('GIRO.UMS', 'GIRO.STAMM', 'GIRO.DAUER', 'GIRO.NICHTB'), 'BANK05': ('GIRO.SAMMEL',), 'BANK04': ('GIRO.AUFTR', 'GIRO.AEND', 'GIRO.SPERR', 'GIRO.SOLL', 'GIRO.ABRECH', 'GIRO.PRIVAT', 'GIRO.AUSZUG', 'GIRO.ABSAM')}      # everything else is work space
# BANK05 belongs to the waiting lines alone: three generations fill it after a quarter's end. On 6 January 1976 the archive of the week stood there too, and there was no room
PACK.update(PERMA0=('GIRO.WARTEN2', 'GIRO.UMSGES'), WORKA0=('GIRO.ARCH', 'GIRO.ABSAMS', 'GIRO.SAMHEUT', 'GIRO.SAMS'))      # the day's lines not beside the waiting lines: on 3 January 1977 WORK02 was too small for both
if os.environ.get('NACHLAUF'): PACK = {**{v: l for v, l in PACK.items() if v != 'BANK05'}, 'PERMA0': ('GIRO.SAMMEL', 'GIRO.WARTEN2')}      # a second set of files needs packs of its own
def pack(dsn): return max(((len(x), v) for v, l in PACK.items() for x in l if dsn.startswith(x)), default=(0, 'WORK02'))[1]      # the longest name that fits
def new(dsn, cyl, n=80, b=6400): return f"DSN={dsn},DISP=(NEW,CATLG,DELETE),\n//             UNIT=3330,VOL=SER={pack(dsn)},SPACE=(CYL,({cyl},5),RLSE),\n//             {FB(n, b)}"
def source(p): return (HERE / f'{p}.cobol').read_text().replace('           COPY GIROKTO.\n', (HERE / 'girokto.copy').read_text()).replace('           COPY UMSATZ.\n', (HERE / 'umsatz.copy').read_text())
def gueb():
    lib = """//LIB      EXEC PGM=IEFBR14
//LOAD     DD DSN=GIRO.LOAD,DISP=(NEW,CATLG),UNIT=3330,
//             VOL=SER=WORKA0,SPACE=(CYL,(5,1,20)),
//             DCB=(RECFM=U,BLKSIZE=7294)
"""
    steps = ''.join(mvt.schritte(p.upper(), i, n=str(i)) for i, p in enumerate(PROGRAMS)).replace('BANK.LOAD', 'GIRO.LOAD').replace('//SYSLIB   DD DSN=SYS1.COBLIB,DISP=SHR', '//SYSLIB   DD DSN=SYS1.COBLIB,DISP=SHR\n//         DD DSN=GIRO.LOAD,DISP=SHR')
    return mvt.job('GUEB', mvt.weg('GIRO.LOAD', 'BANK.SPARALT', 'BANK.SPARNEU', 'BANK.GIRO', 'BANK.PROTOK', 'BANK.AUFTRAG', 'BANK.SOLL', 'BANK.POSTEN') + lib + steps, *map(source, PROGRAMS))
def eins(*names):
    """Compile single programs again; GIRO.LOAD and the loan programs in it stay (gueb makes it anew)."""
    steps = ''.join(mvt.schritte(p.upper(), i, n=str(i)) for i, p in enumerate(names)).replace('BANK.LOAD', 'GIRO.LOAD').replace('//SYSLIB   DD DSN=SYS1.COBLIB,DISP=SHR', '//SYSLIB   DD DSN=SYS1.COBLIB,DISP=SHR\n//         DD DSN=GIRO.LOAD,DISP=SHR')
    return mvt.job('EINS', steps, *map(source, names))
LIB = '//STEPLIB  DD DSN=GIRO.LOAD,DISP=SHR\n//SYSOUT   DD SYSOUT=A\n//SYSUDUMP DD SYSOUT=A\n'
# sort files of a run that was cut off stay on SORTA0; then there is no room for new ones and the initiator ends with S804
SORTFREI = """//SORTFREI EXEC PGM=IEHPROGM
//SYSPRINT DD SYSOUT=A
//DD1      DD UNIT=2314,VOL=SER=SORTA0,DISP=OLD
//SYSIN    DD *
 SCRATCH VTOC,VOL=2314=SORTA0,PURGE,SYS
/*
"""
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
{wk}//SORTIN   DD DSN={a},DISP=(OLD,DELETE)
//SORTOUT  DD {new(b, cyl)}
//SYSIN    DD *
 SORT FIELDS=({fields}),SIZE=E80000
 END
/*
"""
def gabend(d, lines=400):
    """The evening run. lines: how many lines of statements are printed (0: all, about 160,000)."""
    y, m, t = next(l.split()[1] for l in open(Path(d) / 'plan') if l.startswith('day')).split('-')
    return mvt.job('GABEND', mvt.weg('GIRO.TEIL', 'GIRO.TEILS', 'GIRO.BUCH', 'GIRO.BUCHS', 'GIRO.OFFEN', 'GIRO.STAMNEU', 'GIRO.AUSZUG', 'GIRO.AUSZUGS', 'GIRO.SAMHEUT', 'GIRO.DIVERSE') + f"""//TEILEN   EXEC PGM=GIROTEIL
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
//SAMMEL   DD {new('GIRO.SAMHEUT', 60)}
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
GEN = lambda n: f"GIRO.STAMM({'+' if n > 0 else ''}{n})"          # generations of the master file; the old one is never changed
def gidx(d=None):
    """Once: the index for the generations of the master file and the pattern they need (four are kept, the oldest goes)."""
    return mvt.job('GIDX', """//MODELL   EXEC PGM=IEFBR14
//M        DD DSN=GIRO.MODELL,DISP=(NEW,CATLG),UNIT=3330,
//             VOL=SER=WORKA0,SPACE=(TRK,0),
//             DCB=(RECFM=FB,LRECL=120,BLKSIZE=6000)
//INDEX    EXEC PGM=IEHPROGM
//SYSPRINT DD SYSOUT=A
//DD1      DD UNIT=3330,VOL=SER=WORKA0,DISP=OLD
//SYSIN    DD *
 BLDG INDEX=GIRO.STAMM,ENTRIES=4,DELETE
 BLDG INDEX=GIRO.SAMMEL,ENTRIES=1,DELETE
/*
""")
SAMMEL1 = new('GIRO.SAMMEL(+1)', 120).replace('DCB=(', 'DCB=(GIRO.MODELL,')      # the waiting lines of the evening, a new generation
def master(n): return new(GEN(n), 25, 120, 6000).replace('DCB=(', 'DCB=(GIRO.MODELL,')
def qlad(d):
    """The test of quarter.py: everything from the tape to disk. Files: stamm, dauer, soll, then auftrag and aender of each evening."""
    n = sum(l.startswith('evening') for l in open(Path(d) / 'plan'))
    return mvt.job('QLAD', mvt.weg('GIRO.STAMNEU', 'GIRO.AUFTRAG', 'GIRO.SOLL', 'GIRO.DAUER', *(f'GIRO.{x}{i}' for i in range(1, n + 1) for x in ('AUFTR', 'AEND'))) + f"""//LADEN    EXEC PGM=GIROLADE
{LIB}//STAMNEU  DD {master(1)}
//KARTEN   DD {tape(1)}
//LEER     EXEC PGM=IEBGENER
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT1   DD DUMMY,{FB(80, 6400)}
//SYSUT2   DD {new('GIRO.SAMMEL(+1)', 1).replace('DCB=(', 'DCB=(GIRO.MODELL,')}
""" + gen('DAUER', 'GIRO.DAUER', 6, 2) + gen('SOLL', 'GIRO.SOLL', 20, 3) + ''.join(gen(f'A{i}', f'GIRO.AUFTR{i}', 20, 2 + 2 * i) + gen(f'C{i}', f'GIRO.AEND{i}', 1, 3 + 2 * i) for i in range(1, n + 1)))
def week_files(d):
    """What a week's directory of evenings.py holds, in the order of the tape."""
    d = Path(d); n = sum(l.startswith('evening') for l in open(d / 'plan')); return n, [f for f in ('stamm', 'dauer') if (d / f).exists()] + [f'{x}{i}' for i in range(1, n + 1) for x in ('auftrag', 'aender', 'sperre') if (d / f'{x}{i}').exists()] + [f for f in ('soll',) if (d / f).exists()]
def wlad(d):
    """A week of evenings.py from the tape to disk; the first week of all also builds the master file and the empty collection of the private customers' lines."""
    n, files = week_files(d); at = {f: i for i, f in enumerate(files, 1)}; ds = {'dauer': ('GIRO.DAUER', 6), 'soll': ('GIRO.SOLL', 20)}
    for i in range(1, n + 1): ds[f'sperre{i}'] = f'GIRO.SPERR{i}', 1; ds[f'auftrag{i}'] = f'GIRO.AUFTR{i}', 25; ds[f'aender{i}'] = f'GIRO.AEND{i}', 1
    return redo(mvt.job('WLAD', mvt.weg(*(f'GIRO.{x}{i}' for i in range(1, 6) for x in ('AUFTR', 'AEND', 'SPERR')), *(ds[f][0] for f in ('dauer', 'soll') if f in at)) + (f"""//LADEN    EXEC PGM=GIROLADE
{LIB}//STAMNEU  DD {master(1)}
//KARTEN   DD {tape(at['stamm'])}
//LEER     EXEC PGM=IEBGENER
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT1   DD DUMMY,{FB(80, 6400)}
//SYSUT2   DD {new('GIRO.SAMMEL(+1)', 1).replace('DCB=(', 'DCB=(GIRO.MODELL,')}
""" if 'stamm' in at else '') + ''.join(gen(f'L{i}', *ds[f], i) for f, i in at.items() if f != 'stamm')))
def keep(name, a, b):
    return f"""//{name:8} EXEC PGM=IEBGENER,COND=(0,NE)
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT1   DD DSN={a},DISP=SHR
//SYSUT2   DD {b}
"""
def settle_lines(stamm, waiting, out):
    """The settlements of the private customers become lines of their next statement; nobody's statement is due in this step (day 99)."""
    return f"""//ABSAMMEL EXEC PGM=GIROABSA,COND=(0,NE)
{LIB}//STAMALT  DD DSN={stamm},DISP=SHR
//STAMNEU  DD DUMMY,DCB=(LRECL=120,BLKSIZE=6000,RECFM=FB)
//ABRECH   DD DSN=GIRO.ABRECH,DISP=SHR
//SAMMEL   DD {new('GIRO.ABSAM', 60)}
""" + sort('SORT5', 'GIRO.ABSAM', 'GIRO.ABSAMS', 60, '1,15,CH,A', 64) + f"""//WARTET   EXEC PGM=GIROAUSZ,COND=(0,NE)
{LIB}//ZEILEN   DD DSN={waiting},DISP=SHR
//NEUE     DD DSN=GIRO.ABSAMS,DISP=(OLD,DELETE)
//WARTEN   DD {out}
//AUSZUG   DD DUMMY,{FB(80, 6400)}
//TAGKART  DD *
99N
/*
"""
def qkorr(d=None):
    """Once, on 1 July 1975 before the first evening: the settlements of 30 June had not been put with the waiting lines."""
    return mvt.job('QKORR', SORTFREI + mvt.weg('GIRO.ABSAM', 'GIRO.ABSAMS') + settle_lines(GEN(0), 'GIRO.SAMMEL(0)', new('GIRO.SAMMEL(+1)', 120).replace('DCB=(', 'DCB=(GIRO.MODELL,')))
UMS = ('GIRO.UMSPRV', 408, 6120, 65), ('GIRO.UMSGES', 1048, 6288, 25)          # the last movements of private and of business customers; generations like the master file
def ums(i, n): dsn, l, b, cyl = UMS[i]; return new(f"{dsn}({'+' if n > 0 else ''}{n})", cyl, l, b).replace('DCB=(', 'DCB=(GIRO.MODELL,')
def movements(stamm, date):
    """After posting: the last movements for the counter (giroums). It may run again after a stop; what is from today is taken out first."""
    return f"""//UMSATZ   EXEC PGM=GIROUMS,COND=(0,NE)
{LIB}//STAMALT  DD DSN={stamm},DISP=SHR
//STAMNEU  DD DUMMY,DCB=(LRECL=120,BLKSIZE=6000,RECFM=FB)
//BUCHUNG  DD DSN=GIRO.BUCHS,DISP=SHR
//PRIVALT  DD DSN=GIRO.UMSPRV(0),DISP=SHR
//GESALT   DD DSN=GIRO.UMSGES(0),DISP=SHR
//PRIVNEU  DD {ums(0, 1)}
//GESNEU   DD {ums(1, 1)}
//DATUMK   DD *
{date}
/*
"""
def morning(stamm, date):
    """The list of what was not paid, for the branches at seven in the morning (decision 64), with its history of twelve months."""
    return mvt.weg('GIRO.MZEIL', 'GIRO.MZEILS').replace('//WEG  ', '//WEGM ') + f"""//MORGEN   EXEC PGM=GIROMORG,COND=(0,NE)
{LIB}//STAMALT  DD DSN={stamm},DISP=SHR
//STAMNEU  DD DUMMY,DCB=(LRECL=120,BLKSIZE=6000,RECFM=FB)
//OFFEN    DD DSN=GIRO.OFFEN,DISP=SHR
//GESALT   DD DSN=GIRO.NICHTB(0),DISP=SHR
//GESNEU   DD {new('GIRO.NICHTB(+1)', 6).replace('DCB=(', 'DCB=(GIRO.MODELL,')}
//ZEILEN   DD {new('GIRO.MZEIL', 2, 120, 6000)}
//DATUMK   DD *
{date}
/*
""" + sort('SORTM', 'GIRO.MZEIL', 'GIRO.MZEILS', 2, '1,18,CH,A').replace(FB(80, 6400), FB(120, 6000)) + f"""//MORGDRU  EXEC PGM=GIROMDRU,COND=(0,NE)
{LIB}//ZEILEN   DD DSN=GIRO.MZEILS,DISP=SHR
//LISTE    DD SYSOUT=A,DCB=(RECFM=FA,LRECL=133,BLKSIZE=133)
"""
def midx(d=None):
    """Once: the index for the history of unpaid items, and an empty first generation."""
    return mvt.job('MIDX', f"""//INDEX    EXEC PGM=IEHPROGM
//SYSPRINT DD SYSOUT=A
//DD1      DD UNIT=3330,VOL=SER=WORKA0,DISP=OLD
//SYSIN    DD *
 BLDG INDEX=GIRO.NICHTB,ENTRIES=3,DELETE
/*
//LEER     EXEC PGM=IEBGENER
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT1   DD DUMMY,{FB(80, 6400)}
//SYSUT2   DD {new('GIRO.NICHTB(+1)', 1).replace('DCB=(', 'DCB=(GIRO.MODELL,')}
""")
def qmorg(day):
    """The morning list of the last evening by itself, for tests: day TTMMJJ."""
    return mvt.job('QMORG', SORTFREI + morning(GEN(0), day))
def uidx(d=None):
    """Once: the index for the generations of the movements."""
    return mvt.job('UIDX', """//INDEX    EXEC PGM=IEHPROGM
//SYSPRINT DD SYSOUT=A
//DD1      DD UNIT=3330,VOL=SER=WORKA0,DISP=OLD
//SYSIN    DD *
 BLDG INDEX=GIRO.UMSPRV,ENTRIES=1,DELETE
 BLDG INDEX=GIRO.UMSGES,ENTRIES=1,DELETE
/*
""")
def ulad(d=None):
    """Once: the movements of October 1975 from tape 580 (umsatz.py tape); from November GIROUMS goes on by itself."""
    return mvt.job('ULAD', ''.join(f"""//L{i}       EXEC PGM=IEBGENER,COND=(0,NE)
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT1   DD UNIT=580,VOL=(,RETAIN,SER=GIROEI),LABEL=({i},NL),
//             DISP=(OLD,PASS),{FB(u[1], u[2])}
//SYSUT2   DD {ums(i - 1, 1)}
""" for i, u in enumerate(UMS, 1)))
def quab(volume):
    """The movements to tape 581 for the counter (save.sh counter VOLUME-date); CMS reads the tape."""
    return mvt.job('QUAB', ''.join(f"""//AUF{i}     EXEC PGM=IEBGENER,COND=(0,NE)
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT1   DD DSN={u[0]}(0),DISP=SHR
//SYSUT2   DD DISP=(NEW,PASS),{cards(volume, i, u[1], u[2])}
""" for i, u in enumerate(UMS, 1)))
def qtag(d, n, lines=200):
    """Evening n of quarter.py: changes, standing orders, the evening run, and after the last evening of the quarter the closing."""
    plan = [l.split() for l in open(Path(d) / 'plan')]; e = [l for l in plan if l[0] == 'evening'][int(n) - 1]; day, before = e[2], e[3]; close = any(l[:2] == ['closing', day] for l in plan)
    c = lambda x: x[8:] + x[5:7] + x[2:4]; date = '//DATUMK   DD *\n##0\n/*\n'
    text = SORTFREI + mvt.weg('GIRO.DAUF', 'GIRO.TEIL', 'GIRO.TEILS', 'GIRO.BUCH', 'GIRO.BUCHS', 'GIRO.OFFEN', 'GIRO.AUSZUG', 'GIRO.AUSZUGS', 'GIRO.SAMHEUT', 'GIRO.DIVERSE', 'GIRO.SAMS', 'GIRO.PRIVAT', 'GIRO.WARTEN', 'GIRO.ABSAM', 'GIRO.ABSAMS', 'GIRO.WARTEN2', 'GIRO.STAMA', 'GIRO.STAMB', 'GIRO.STAMC', *(['GIRO.ABRECH'] if close else [])) + f"""//AENDERN  EXEC PGM=GIROAEND
{LIB}//STAMALT  DD DSN={GEN(0)},DISP=SHR
//STAMNEU  DD {new('GIRO.STAMA', 25, 120, 6000)}
//KARTEN   DD DSN=GIRO.AEND{n},DISP=SHR
{date}//DAUER    EXEC PGM=GIRODAUE,COND=(0,NE)
{LIB}//DAUER    DD DSN=GIRO.DAUER,DISP=SHR
//AUFTRAG  DD {new('GIRO.DAUF', 6)}
{date}//TEILEN   EXEC PGM=GIROTEIL,COND=(0,NE)
{LIB}//AUFTRAG  DD DSN=GIRO.AUFTR{n},DISP=SHR
//         DD DSN=GIRO.DAUF,DISP=SHR
//TEIL     DD {new('GIRO.TEIL', 25)}
""" + sort('SORT1', 'GIRO.TEIL', 'GIRO.TEILS', 25, '1,17,CH,A') + f"""//DISPO    EXEC PGM=GIRODISP,COND=(0,NE)
{LIB}//STAMALT  DD DSN=GIRO.STAMA,DISP=SHR
//STAMNEU  DD DUMMY,DCB=(LRECL=120,BLKSIZE=6000,RECFM=FB)
//TEIL     DD DSN=GIRO.TEILS,DISP=SHR
//SPERRE   DD {f'DSN=GIRO.SPERR{n},DISP=SHR' if (Path(d) / f'sperre{n}').exists() else 'DUMMY,' + FB(80, 6400)}
//BUCHUNG  DD {new('GIRO.BUCH', 25)}
//OFFEN    DD {new('GIRO.OFFEN', 1)}
""" + sort('SORT2', 'GIRO.BUCH', 'GIRO.BUCHS', 25, '1,17,CH,A') + f"""//BUCHEN   EXEC PGM=GIROBUCH,COND=(0,NE)
{LIB}//STAMALT  DD DSN=GIRO.STAMA,DISP=SHR
//STAMNEU  DD {new('GIRO.STAMB', 25, 120, 6000)}
//BUCHUNG  DD DSN=GIRO.BUCHS,DISP=SHR
//AUSZUG   DD {new('GIRO.AUSZUG', 30)}
//SAMMEL   DD {new('GIRO.SAMHEUT', 40)}
//DIVERSE  DD {new('GIRO.DIVERSE', 1)}
{date}"""
    nth, last = e[23], e[24]
    if 'journal' in e:      # the counters posted at the screen: their movements (kasse/kabend) come with the orders, the blocks from their file and not from a deck
        text = text.replace('//         DD DSN=GIRO.DAUF,DISP=SHR\n', f'//         DD DSN=GIRO.DAUF,DISP=SHR\n//         DD DSN=KASSE.AUFTR{n},DISP=SHR\n'); text = re.sub(r'//SPERRE   DD .*(\n//             DCB.*)?', '//SPERRE   DD DSN=KASSE.SPERRE(0),DISP=SHR', text)
    text += sort('SORT4', 'GIRO.SAMHEUT', 'GIRO.SAMS', 40, '1,15,CH,A', 64) + f"""//PRIVAT   EXEC PGM=GIROAUSZ,COND=(0,NE)
{LIB}//ZEILEN   DD DSN=GIRO.SAMMEL(0),DISP=SHR
//NEUE     DD DSN=GIRO.SAMS,DISP=(OLD,DELETE)
//WARTEN   DD {new('GIRO.WARTEN', 120)}
//AUSZUG   DD {new('GIRO.PRIVAT', 40)}
//TAGKART  DD *
##2
/*
"""
    if day == os.environ.get('URSCHRIFT', '1975-12-12') and not REDO: text += f"""//URSCHR   EXEC PGM=GIRODRUC,COND=(0,NE)
{LIB}//AUSZUG   DD DSN=GIRO.PRIVAT,DISP=SHR
//LISTE    DD SYSOUT=A,DCB=(RECFM=FA,LRECL=133,BLKSIZE=133)
//GRENZE   DD *
##3
/*
"""      # the original statements of one evening printed in full, to compare a second copy with (decision 63)
    if close: text += f"""//ABSCHL   EXEC PGM=GIROABSL,COND=(0,NE)
{LIB}//STAMALT  DD DSN=GIRO.STAMB,DISP=SHR
//STAMNEU  DD {new('GIRO.STAMC', 25, 120, 6000)}
//AUSZUG   DD {new('GIRO.ABRECH', 70)}
//SATZK    DD *
##1
/*
""" + settle_lines('GIRO.STAMC', 'GIRO.WARTEN', new('GIRO.WARTEN2', 120))
    if day >= '1975-11' and not REDO: text += movements('GIRO.STAMC' if close else 'GIRO.STAMB', c(day) + ('J' if close else 'N'))
    if day >= '1976-01' or REDO: text += mvt.weg(f'GIRO.ARCH{n}').replace('//WEG  ', '//WEGA ') + f"""//ARCHIV   EXEC PGM=GIROARCH,COND=(0,NE)
{LIB}//PRIVAT   DD DSN=GIRO.PRIVAT,DISP=SHR
//GESCH    DD DSN=GIRO.AUSZUG,DISP=SHR
//ABRECH   DD {'DSN=GIRO.ABRECH,DISP=SHR' if close else 'DUMMY,' + FB(80, 6400)}
//ARCHIV   DD {new(f'GIRO.ARCH{n}', 45, *ARCH)}
{date}"""
    # only now the new state gets its generation. The room for the waiting lines is taken in the same step (PLATZ): no room, no new state, and the next evening refuses to run.
    # After a stop before SICH1 the job runs again from the start; between SICH1 and SICH2 the waiting lines are copied by qsammel.
    text += keep('SICH1', 'GIRO.STAMC' if close else 'GIRO.STAMB', master(1)) + '//PLATZ    DD ' + SAMMEL1.replace('(NEW,CATLG,DELETE)', '(NEW,PASS,DELETE)') + '\n'
    text += keep('SICH2', 'GIRO.WARTEN2' if close else 'GIRO.WARTEN', SAMMEL1.replace('(NEW,CATLG,DELETE)', '(OLD,CATLG,DELETE)').replace(f"UNIT=3330,VOL=SER={pack('GIRO.SAMMEL')},", ''))
    # after the copies: a list that fails does not undo an evening
    if day >= '1976-02' and not REDO: text += morning('GIRO.STAMC' if close else 'GIRO.STAMB', c(day))
    if day >= '1976-10' and not REDO: text += mvt.weg(f'HAUPT.G{day[2:].replace("-", "")}').replace('//WEG  ', '//WEGH ') + f"""//HAUPT    EXEC PGM=HSUMME,COND=(0,NE)
{LIB}//STAMALT  DD DSN={'GIRO.STAMC' if close else 'GIRO.STAMB'},DISP=SHR
//STAMNEU  DD DUMMY,DCB=(LRECL=120,BLKSIZE=6000,RECFM=FB)
//SPAREIN  DD DUMMY,{FB(80, 6400)}
//SUMMEN   DD DSN=HAUPT.G{day[2:].replace('-', '')},DISP=(NEW,CATLG,DELETE),
//             UNIT=3330,VOL=SER=BANK04,SPACE=(TRK,(1,1)),
//             {FB(80, 6400)}
//WAHL     DD *
G{day[2:].replace('-', '')}
/*
"""      # the totals of the evening for the general ledger (hauptbuch/)
    return redo(mvt.job(f'QTAG{n}', text, c(day) + c(before) + '50000001', c(day) + '0050' + ('1000' if day >= '1975-10' else '1050' if day >= '1975-04' else '1100') + '00300' + '01200' + '000' + '030', f'{int(nth):02d}{last}', '0000000'))
def qdruck(lines=3000):
    """Print the statements of the last evening: private customers, then business customers; at most so many lines each (0: all)."""
    step = lambda n, ds: f"""//{n:8} EXEC PGM=GIRODRUC,COND=(0,NE)
{LIB}//AUSZUG   DD DSN={ds},DISP=SHR
//LISTE    DD SYSOUT=A,DCB=(RECFM=FA,LRECL=133,BLKSIZE=133)
//GRENZE   DD *
##0
/*
"""
    return mvt.job('QDRUCK', mvt.weg('GIRO.AUSZUGS') + sort('SORT3', 'GIRO.AUSZUG', 'GIRO.AUSZUGS', 60, '1,15,CH,A', 64) + step('PRIV', 'GIRO.PRIVAT') + step('GESCH', 'GIRO.AUSZUGS'), f'{int(lines):07d}')
def qabr(lines=6000):
    """Print the first settlements of the quarterly closing."""
    return mvt.job('QABR', f"""//DRUCK    EXEC PGM=GIRODRUC
{LIB}//AUSZUG   DD DSN=GIRO.ABRECH,DISP=SHR
//LISTE    DD SYSOUT=A,DCB=(RECFM=FA,LRECL=133,BLKSIZE=133)
//GRENZE   DD *
##0
/*
""", f'{int(lines):07d}')
def qpruf(d=None):
    return redo(gpruf().replace('GPRUF', 'QPRUF').replace('GIRO.STAMNEU', GEN(0)))
def qausk(d=None):
    """The balances for the counter screen, punched (class B); VM hands the cards to SCHALTER when the guest's punch is spooled there (handover.sh)."""
    return mvt.job('QAUSK', f"""//AUSKUNFT EXEC PGM=GIROAUSK
{LIB}//STAMALT  DD DSN={GEN(0)},DISP=SHR
//STAMNEU  DD DUMMY,DCB=(LRECL=120,BLKSIZE=6000,RECFM=FB)
//KARTEN   DD SYSOUT=B,DCB=(RECFM=F,LRECL=80,BLKSIZE=80)
""")
SAVED = (GEN(0), 120, 6000), ('GIRO.SAMMEL(0)', 80, 6400), ('GIRO.DAUER', 80, 6400)
ARCH = 88, 13024
def qarch(d, volume):
    """The statements of a week, line by line as they were printed, to tape 581, read back and compared (save.sh archive)."""
    n = week_files(d)[0]; disk = '\n//         DD '.join(f'DSN=GIRO.ARCH{i},DISP=SHR' for i in range(1, n + 1))
    return redo(mvt.job('QARCH', f"""//AUF      EXEC PGM=IEBGENER
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT1   DD {disk}
//SYSUT2   DD DISP=(NEW,PASS),{cards(volume, 1, *ARCH)}
//VERGL    EXEC PGM=IEBCOMPR,COND=(0,NE)
//SYSPRINT DD SYSOUT=A
//SYSUT1   DD {disk}
//SYSUT2   DD DISP=(OLD,PASS),{cards(volume, 1, *ARCH)}
//SYSIN    DD *
 COMPARE TYPORG=PS
/*
"""))
def qzwei(request, *volumes):
    """A second copy from the archive: REQUEST is the card (account 8, from and to JJMMTT, number of the request 8, date 8); the tapes in the order of their days."""
    dd = '\n//         DD '.join(f"UNIT={'AFF=ARCHIV' if i else '(581,,DEFER)'},VOL=SER={v},LABEL=(1,NL),\n//             DISP=(OLD,KEEP),{FB(*ARCH)}" for i, v in enumerate(volumes))
    return mvt.job('QZWEI', f"""//ZWEIT    EXEC PGM=GIROZWEI
{LIB}//LISTE    DD SYSOUT=A,DCB=(RECFM=FA,LRECL=133,BLKSIZE=133)
//ARCHIV   DD {dd}
//ANTRAG   DD *
##0
/*
""", request)
# NACHLAUF=1: evenings of the past once more, beside the accounts of today, only for the archive (decision 63). Master file, waiting lines, orders and statements have
# names of their own; the work files are shared, so never while an evening run is not finished.
REDO = os.environ.get('NACHLAUF')
def redo(text):
    if REDO:
        for x in ('STAMM', 'SAMMEL', 'DAUER', 'AUFTR', 'AEND', 'SOLL', 'ABRECH', 'PRIVAT', 'AUSZUG', 'ARCH', 'SPERR'): text = text.replace(f'GIRO.{x}', f'NACH.{x}')
    return text
def nidx(volume):
    """Once, for NACHLAUF: the indexes, and accounts, waiting lines and standing orders of the month-end tape 581 the run starts from. The indexes may be there already (8)."""
    out = master(1), new('GIRO.SAMMEL(+1)', 120).replace('DCB=(', 'DCB=(GIRO.MODELL,'), new('GIRO.DAUER', 6)
    return mvt.job('NIDX', mvt.weg('NACH.DAUER') + """//INDEX    EXEC PGM=IEHPROGM
//SYSPRINT DD SYSOUT=A
//DD1      DD UNIT=3330,VOL=SER=WORKA0,DISP=OLD
//SYSIN    DD *
 BLDG INDEX=NACH.STAMM,ENTRIES=4,DELETE
 BLDG INDEX=NACH.SAMMEL,ENTRIES=1,DELETE
/*
""" + ''.join(f"""//HOL{i}     EXEC PGM=IEBGENER,COND=(8,LT)
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT1   DD DISP=(OLD,PASS),{cards(volume, i, l, b)}
//SYSUT2   DD {out[i - 1].replace('GIRO.STAMM', 'NACH.STAMM').replace('GIRO.SAMMEL', 'NACH.SAMMEL').replace('GIRO.DAUER', 'NACH.DAUER')}
""" for i, (dsn, l, b) in enumerate(SAVED, 1)))
def nvgl(volume):
    """NACHLAUF at the end of a month: accounts and waiting lines, record by record, against the month-end tape 581 of the real run."""
    return mvt.job('NVGL', ''.join(f"""//VERGL{i}   EXEC PGM=IEBCOMPR,COND=(4,LT)
//SYSPRINT DD SYSOUT=A
//SYSUT1   DD DSN={dsn},DISP=SHR
//SYSUT2   DD DISP=(OLD,PASS),{cards(volume, i, l, b)}
//SYSIN    DD *
 COMPARE TYPORG=PS
/*
""" for i, (dsn, l, b) in enumerate((('NACH.STAMM(0)', 120, 6000), ('NACH.SAMMEL(0)', 80, 6400)), 1)))
def cards(volume, n, l, b): return f"UNIT=581,\n//             VOL=(,RETAIN,SER={volume}),LABEL=({n},NL),\n//             {FB(l, b)}"
def qsich(volume):
    """The accounts, the waiting lines of the private customers and the standing orders to tape 581, then the tape read back and compared with the disk (save.sh)."""
    text = ''
    for i, (dsn, l, b) in enumerate(SAVED, 1): text += f"""//AUF{i}     EXEC PGM=IEBGENER,COND=(0,NE)
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT1   DD DSN={dsn},DISP=SHR
//SYSUT2   DD DISP=(NEW,PASS),{cards(volume, i, l, b)}
"""
    for i, (dsn, l, b) in enumerate(SAVED, 1): text += f"""//VERGL{i}   EXEC PGM=IEBCOMPR,COND=(0,NE)
//SYSPRINT DD SYSOUT=A
//SYSUT1   DD DSN={dsn},DISP=SHR
//SYSUT2   DD DISP=(OLD,PASS),{cards(volume, i, l, b)}
//SYSIN    DD *
 COMPARE TYPORG=PS
/*
"""
    return mvt.job('QSICH', text)
def qspar(volume):
    """The savings accounts and the table of rates to tape 581, read back and compared (save.sh savings)."""
    sets = ('SPAR.STAMM(0)', 1), ('SPAR.SATZ(0)', 2)
    return mvt.job('QSPAR', ''.join(f"""//AUF{i}     EXEC PGM=IEBGENER,COND=(0,NE)
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT1   DD DSN={d},DISP=SHR
//SYSUT2   DD DISP=(NEW,PASS),{cards(volume, i, 80, 6400)}
""" for d, i in sets) + ''.join(f"""//VERGL{i}   EXEC PGM=IEBCOMPR,COND=(0,NE)
//SYSPRINT DD SYSOUT=A
//SYSUT1   DD DSN={d},DISP=SHR
//SYSUT2   DD DISP=(OLD,PASS),{cards(volume, i, 80, 6400)}
//SYSIN    DD *
 COMPARE TYPORG=PS
/*
""" for d, i in sets))
def qdarl(volume):
    """The loans to tape 581, read back and compared (save.sh loans)."""
    t = cards(volume, 1, 120, 6000)
    return mvt.job('QDARL', f"""//AUF      EXEC PGM=IEBGENER
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT1   DD DSN=DARL.STAMM,DISP=SHR
//SYSUT2   DD DISP=(NEW,PASS),{t}
//VERGL    EXEC PGM=IEBCOMPR,COND=(0,NE)
//SYSPRINT DD SYSOUT=A
//SYSUT1   DD DSN=DARL.STAMM,DISP=SHR
//SYSUT2   DD DISP=(OLD,PASS),{t}
//SYSIN    DD *
 COMPARE TYPORG=PS
/*
""")
def qhol(volume):
    """Restore test: the accounts from the tape into a data set of their own, compared with the balances expected (GIRO.SOLL)."""
    return mvt.job('QHOL', mvt.weg('GIRO.STAMPROB') + f"""//HOLEN    EXEC PGM=IEBGENER,COND=(0,NE)
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT1   DD DISP=(OLD,PASS),{cards(volume, 1, 120, 6000)}
//SYSUT2   DD {new('GIRO.STAMPROB', 25, 120, 6000).replace('BANK03', 'WORK02')}
//PRUEFEN  EXEC PGM=GIROPRUF,COND=(0,NE)
{LIB}//STAMALT  DD DSN=GIRO.STAMPROB,DISP=SHR
//STAMNEU  DD DUMMY,DCB=(LRECL=120,BLKSIZE=6000,RECFM=FB)
//SOLL     DD DSN=GIRO.SOLL,DISP=SHR
""" + mvt.weg('GIRO.STAMPROB').replace('//WEG  ', '//WEGE '))
def qplatz(d=None):
    """The contents of the bank's four OS/360 packs, for tools/measure.py."""
    vols = 'BANK03', 'BANK04', 'BANK05', 'WORK02'
    return mvt.job('QPLATZ', '//LISTE    EXEC PGM=IEHLIST\n//SYSPRINT DD SYSOUT=A\n' + ''.join(f'//DD{i}      DD UNIT=3330,VOL=SER={v},DISP=OLD\n' for i, v in enumerate(vols, 1)) + '//SYSIN    DD *\n' + ''.join(f' LISTVTOC VOL=3330={v}\n' for v in vols) + '/*\n')
def qkat(d=None):
    """Catalogue and packs, to find what an evening that was cut off has left behind (qrest)."""
    return mvt.job('QKAT', '//LISTE    EXEC PGM=IEHLIST\n//SYSPRINT DD SYSOUT=A\n' + ''.join(f'//DD{i}      DD UNIT=3330,VOL=SER={v},DISP=OLD\n' for i, v in enumerate(('BANK03', 'BANK05', 'PERMA0', 'WORKA0', 'ASPRES', 'BANK04', 'WORK02'), 1)) + """//SYSIN    DD *
 LISTCTLG VOL=3330=ASPRES,NODE=GIRO
 LISTCTLG VOL=3330=ASPRES,NODE=NACH
 LISTCTLG VOL=3330=ASPRES,NODE=SPAR
 LISTVTOC VOL=3330=BANK03
 LISTVTOC VOL=3330=BANK05
 LISTVTOC VOL=3330=PERMA0
 LISTVTOC VOL=3330=WORKA0
 LISTVTOC VOL=3330=BANK04
 LISTVTOC VOL=3330=WORK02
/*
""")
def generations(listing):
    """The newest generation of the master file and of the waiting lines in the catalogue (listing of qkat)."""
    text = open(listing, encoding='latin-1').read(); return [max((int(x) for x in re.findall(rf'^\s*GIRO\.{n}\.G(\d{{4}})V00\s+\w{{5}}\d\s+\d{{6}}\s', text, re.M)), default=0) for n in ('STAMM', 'SAMMEL')]
def qsammel(listing):
    """After a stop between SICH1 and SICH2: the evening's waiting lines get their generation. Both files are counted on together, so their numbers keep the distance in
    system/work/giro.distance. Before any other job: the next evening run deletes GIRO.WARTEN."""
    a, b = generations(listing); f = HERE.parent / 'work/giro.distance'
    if not a or not b or not f.exists() or a - b == int(f.read_text()): return ''
    if a - b != int(f.read_text()) + 1: sys.exit(f'generations of STAMM {a} and SAMMEL {b} do not belong together')
    close = re.search(r'^\s*GIRO\.WARTEN2\s+\w{5}\d\s', open(listing, encoding='latin-1').read(), re.M)
    return mvt.job('QSAMMEL', keep('SICH2', 'GIRO.WARTEN2' if close else 'GIRO.WARTEN', SAMMEL1))
def qrest(listing):
    """Scratch what is on a pack but in no catalogue, generations and (since 29 July 1977: GIRO.AUFTR1) plain files: half written, and the next run could not make them again (S804). Nothing to do: no job."""
    text = open(listing, encoding='latin-1').read(); gen = r'^\s*((?:GIRO|NACH|SPAR)\.\w+(?:\.G\d{4}V00)?)\s+'
    known = set(re.findall(gen + r'\w{5}\d\s+\d{6}\s', text, re.M)); there = set(re.findall(gen + r'\d{5}\s.*?(BANK\d\d|PERMA0|WORKA0|WORK02)', text, re.M)); left = sorted(x for x in there if x[0] not in known and any(k.startswith(x[0][:4]) for k in known))      # nothing at all of a name in the catalogue: rather too careful
    if not left or not any('.STAMM.' in k for k in known): return ''
    return mvt.job('QREST', '//RAEUMEN  EXEC PGM=IEHPROGM\n//SYSPRINT DD SYSOUT=A\n' + ''.join(f'//DD{i}      DD UNIT=3330,VOL=SER={v},DISP=OLD\n' for i, v in enumerate(('BANK03', 'BANK05', 'PERMA0', 'WORKA0', 'BANK04', 'WORK02'), 1)) + '//SYSIN    DD *\n' + ''.join(f' SCRATCH DSNAME={n},VOL=3330={v},PURGE\n' for n, v in left) + '/*\n')
def qweg(*names):
    """Take generations out of the catalogue and off their pack (NAME=VOLUME), by hand after a disturbance."""
    return mvt.job('QWEG', '//WEG      EXEC PGM=IEHPROGM\n//SYSPRINT DD SYSOUT=A\n//DD0      DD UNIT=3330,VOL=SER=ASPRES,DISP=OLD\n' + ''.join(f'//DD{i}      DD UNIT=3330,VOL=SER={v},DISP=OLD\n' for i, v in enumerate(dict.fromkeys(n.split('=')[1] for n in names), 1)) + '//SYSIN    DD *\n' + ''.join(' UNCATLG DSNAME={0}\n SCRATCH DSNAME={0},VOL=3330={1},PURGE\n'.format(*n.split('=')) for n in names) + '/*\n')
if __name__ == '__main__': sys.stdout.write(globals()[sys.argv[1]](*sys.argv[2:]))
