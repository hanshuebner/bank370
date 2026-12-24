#!/usr/bin/env python3
"""Card decks for the counters under OS/360 (user MVS): jobs.py JOB [ARGUMENTS] > DECK
kueb [kasse|klade|klist|termon ...]   assemble TERMON and compile the programs (nothing named: the library anew)
kdat          the accounts (load.py accounts, tape on drive 581) into the counters' file, index, empty journal; kdat only: the journal stays, the accounts are made again from it at the next start
kasse DAY N CARDS   the counters open: day YYMMDD, N terminals (0C0-0DF, then 3C0 on), staff and stopped checks from the file CARDS
kidx DECK     once: empty journal, index and first generation of the blocks; knam: names of the savers; kmorg LAST TODAY: before the first customer; kabend DAY HALF N: after the last one
klist         journal of the day and every account that moved
Data sets KASSE.* on WORK02, journal and its copies on PERMA0."""
import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'mvt'))
import importlib.util
_s = importlib.util.spec_from_file_location('mvtjobs', HERE.parent / 'mvt/jobs.py'); mvt = importlib.util.module_from_spec(_s); _s.loader.exec_module(mvt)
def source(p):
    t = (HERE / f'{p}.cobol').read_text()
    for c in ('kassdat', 'journal', 'girokto'): t = t.replace(f'           COPY {c.upper()}.\n', ((HERE if c != 'girokto' else HERE.parent / 'giro') / f'{c}.copy').read_text())
    return t
def pack(v, cyl, dcb, dsn, contig=''): return f"DSN={dsn},DISP=(NEW,CATLG,DELETE),\n//             UNIT=3330,VOL=SER={v},SPACE=(CYL,({cyl}){contig}),\n//             DCB=({dcb})"
def weg(*names): return '//WEG      EXEC PGM=IEFBR14\n' + ''.join(f'//D{i}       DD DSN={n},DISP=(MOD,DELETE),\n//             UNIT=3330,SPACE=(TRK,(1,1))\n' for i, n in enumerate(names))
LIB = '//STEPLIB  DD DSN=KASSE.LOAD,DISP=SHR\n//SYSOUT   DD SYSOUT=A\n//SYSUDUMP DD SYSOUT=A\n'
def kueb(*names):
    steps, data = '', []
    if not names: steps = weg('KASSE.LOAD') + "//LIB      EXEC PGM=IEFBR14\n//LOAD     DD DSN=KASSE.LOAD,DISP=(NEW,CATLG),UNIT=3330,\n//             VOL=SER=WORK02,SPACE=(CYL,(3,1,20)),\n//             DCB=(RECFM=U,BLKSIZE=7294)\n"
    names = names or ('termon', 'kjleer', 'klade', 'klist', 'kmorg', 'kabend', 'kasse')
    if "termon" in names and "kasse" not in names: names += ("kasse",)      # TERMON is linked into KASSE
    if 'termon' in names:
        steps += """//ASM      EXEC PGM=IFOX00,PARM='NODECK,LOAD'
//SYSLIB   DD DSN=SYS1.MACLIB,DISP=SHR
//SYSUT1   DD UNIT=SYSDA,SPACE=(CYL,(5,2))
//SYSUT2   DD UNIT=SYSDA,SPACE=(CYL,(5,2))
//SYSUT3   DD UNIT=SYSDA,SPACE=(CYL,(5,2))
//SYSPRINT DD SYSOUT=A
//SYSPUNCH DD DUMMY
//SYSGO    DD DSN=&&TOBJ,DISP=(NEW,PASS),UNIT=SYSDA,
//             SPACE=(TRK,(10,5)),
//             DCB=(RECFM=FB,LRECL=80,BLKSIZE=400)
//SYSIN    DD *
##0
/*
//LKEDT    EXEC PGM=IEWL,PARM='LIST,LET,NCAL',COND=(5,LT)
//SYSPRINT DD SYSOUT=A
//SYSUT1   DD UNIT=SYSDA,SPACE=(1024,(50,20))
//SYSLMOD  DD DSN=KASSE.LOAD(TERMON),DISP=OLD
//SYSLIN   DD DSN=&&TOBJ,DISP=(OLD,DELETE)
"""; data.append((HERE / 'termon.assemble').read_text())
    for n in names:
        if n == 'termon': continue
        steps += mvt.schritte(n.upper(), len(data), n=str(len(data))).replace('BANK.LOAD', 'KASSE.LOAD').replace('//SYSLIB   DD DSN=SYS1.COBLIB,DISP=SHR', '//SYSLIB   DD DSN=SYS1.COBLIB,DISP=SHR\n//         DD DSN=KASSE.LOAD,DISP=SHR\n//         DD DSN=GIRO.LOAD,DISP=SHR'); data.append(source(n))
    return mvt.job('KUEB', steps, *data)
JOURNAL = 'PERMA0'      # not on the pack with the accounts: either of them can be made again from the other
def fb(n, b): return f'RECFM=FB,LRECL={n},BLKSIZE={b}'
def leer():
    return f"""//LEER     EXEC PGM=KJLEER
{LIB}//JOURNAL  DD {pack(JOURNAL, 90, 'DSORG=DA', 'KASSE.JOURNAL', ',,CONTIG')}
"""
def laden(konten):
    return f"""//LADEN    EXEC PGM=KLADE,COND=(0,NE)
{LIB}//INDEXD   DD {pack('WORK02', 3, fb(80, 6400), 'KASSE.INDEXD')}
//KASSDAT  DD {pack('WORKA0', 58, 'DSORG=DA', 'KASSE.KASSDAT', ',,CONTIG')}
//KONTEN   DD {konten}
"""
def kdat(only=''):
    """Accounts from a tape of load.py, for the load program."""
    return mvt.job('KDAT', weg('KASSE.KASSDAT', 'KASSE.INDEXD', *([] if only else ['KASSE.JOURNAL'])) + ('' if only else leer()) + laden(f"UNIT=581,VOL=(,RETAIN,SER=KASSEI),LABEL=(1,NL),\n//             DISP=(OLD,PASS),DCB=({fb(80, 8000)})"))
SPERRE = lambda n: f"KASSE.SPERRE({'+' if n > 0 else ''}{n})"
def kidx(blocks):
    """Once: index and first generation of the blocks (the deck of the last evening), the empty journal."""
    return mvt.job('KIDX', weg('KASSE.JOURNAL') + leer() + f"""//INDEX    EXEC PGM=IEHPROGM,COND=(0,NE)
//SYSPRINT DD SYSOUT=A
//DD1      DD UNIT=3330,VOL=SER=WORKA0,DISP=OLD
//SYSIN    DD *
 BLDG INDEX=KASSE.SPERRE,ENTRIES=4,DELETE
/*
""" + sperren(0).replace('COND=(0,NE)', 'COND=(8,LT)'), Path(blocks).read_text())
def sperren(i):
    return f"""//SPERREN  EXEC PGM=IEBGENER,COND=(0,NE)
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT2   DD {neu_sperre()}
//SYSUT1   DD *
##{i}
/*
"""
def neu_sperre(): return pack('WORK02', 1, 'GIRO.MODELL,' + fb(80, 6400), SPERRE(1))
def kblock(blocks):
    """The blocks from a deck again, as a new generation (a trial, or after a mistake)."""
    return mvt.job('KBLOCK', sperren(0), Path(blocks).read_text())
def knam():
    """After a month-end: the names of the savers from the tape of kasseaus.exec NAMEN (files 2 and 3)."""
    return mvt.job('KNAM', weg('KASSE.NAMEN') + f"""//NAMEN    EXEC PGM=IEBGENER
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT2   DD {pack('WORK02', 40, fb(80, 6400), 'KASSE.NAMEN').replace(',(40)', ',(40,5),RLSE')}
//SYSUT1   DD {band(2)}
//         DD {band(3)}
""")
def band(n): return f"UNIT=581,VOL=(,RETAIN,SER=KASSEI),LABEL=({n},NL),\n//             DISP=(OLD,PASS),DCB=({fb(80, 8000)})"
STAMM = ('NACH' if os.environ.get('NACHLAUF') else 'GIRO') + '.STAMM(0)'      # NACHLAUF=1: a trial beside the accounts of today
MVS = os.environ.get('SAVINGS') == 'mvs'      # the savings accounts of OS/360 are in charge (from October 1977): no tape in the morning, no cards for CMS in the evening
def kmorg(last, today):
    """Before the first customer: LAST evening and TODAY, both YYMMDD. Master file of the evening, savings from tape 581, blocks: the accounts for the counters."""
    return mvt.job('KMORG', weg('KASSE.KASSDAT', 'KASSE.INDEXD', 'KASSE.STOPS', 'KASSE.KONTEN') + f"""//MISCHEN  EXEC PGM=KMORG
{LIB}//STAMALT  DD DSN={STAMM},DISP=SHR
//STAMNEU  DD DUMMY,DCB=(LRECL=120,BLKSIZE=6000,RECFM=FB)
//SPAREIN  DD {'DSN=SPAR.STAMM(0),DISP=SHR' if MVS else band(1)}
//NAMEN    DD DSN=KASSE.NAMEN,DISP=SHR
//SPERRE   DD DSN={SPERRE(0)},DISP=SHR
//KONTEN   DD {pack('WORK02', 40, fb(80, 6400), 'KASSE.KONTEN').replace('((40)', '((40,5),RLSE').replace('(40)', '(40,5),RLSE')}
//STOPS    DD {pack('WORK02', 1, fb(80, 6400), 'KASSE.STOPS')}
//TAGK     DD *
##0
/*
""" + laden('DSN=KASSE.KONTEN,DISP=SHR'), last + today)
def kkont(dsn='KASSE.KONTEN'):
    """A small file of cards printed (blocks). Not for the accounts: they are 1,626 pages, see kprob."""
    return mvt.job('KKONT', f"""//DRUCK    EXEC PGM=IEBGENER
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT1   DD DSN={dsn},DISP=SHR
//SYSUT2   DD SYSOUT=A,DCB=(RECFM=F,LRECL=80,BLKSIZE=80)
""")
def kprob():
    """The accounts as the counters got them this morning, to an empty tape on drive 581, for the comparison with the books."""
    return mvt.job('KPROB', f"""//BAND     EXEC PGM=IEBGENER
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT1   DD DSN=KASSE.KONTEN,DISP=SHR
//SYSUT2   DD UNIT=581,VOL=SER=KASSEP,LABEL=(1,NL),DISP=(NEW,PASS),
//             DCB=({fb(80, 8000)})
""")
def kabend(day, half, n):
    """The counters are closed: the journal of DAY (YYMMDD) for evening N of the week. HALF: until when a check stopped today is stopped. The savings cards stay in KASSE.SPARKn for the evening under OS/360 (savings/mvs.py stag); as long as CMS is in charge they are also punched, for the user of VM whose the punch is (day.sh)."""
    return mvt.job('KABEND', weg(f'KASSE.AUFTR{n}', f'KASSE.JARCH{n}', f'KASSE.SPARK{n}') + f"""//ABEND    EXEC PGM=KABEND
{LIB}//JOURNAL  DD DSN=KASSE.JOURNAL,DISP=SHR
//SPERALT  DD DSN={SPERRE(0)},DISP=SHR
//SPERNEU  DD {neu_sperre()}
//GIROAUF  DD {pack('WORK02', 10, fb(80, 6400), f'KASSE.AUFTR{n}').replace('(10)', '(10,5),RLSE')}
//ARCHIV   DD {pack('PERMA0', 10, fb(100, 13000), f'KASSE.JARCH{n}').replace('(10)', '(10,5),RLSE')}
//SPARKAR  DD {pack('PERMA0', 1, 'RECFM=F,LRECL=80,BLKSIZE=80', f'KASSE.SPARK{n}').replace('(1)', '(1,2)')}
//LISTE    DD SYSOUT=A,DCB=(RECFM=FA,LRECL=121,BLKSIZE=121)
//TAGK     DD *
##0
/*
""" + ('' if MVS else f"""//STANZEN  EXEC PGM=IEBGENER,COND=(0,NE)
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT1   DD DSN=KASSE.SPARK{n},DISP=SHR
//SYSUT2   DD SYSOUT=B,DCB=(RECFM=F,LRECL=80,BLKSIZE=80)
"""), day + half)
def kasse(day, n, cards, live=''):
    """live: the stopped checks from KASSE.STOPS (kmorg) and not from the cards. A dump of this program has all the sign-on numbers in it: class D, which no printer takes."""
    n = int(n); text = [l for l in Path(cards).read_text().splitlines() if not (live and l[0] == 'S')]; a = [0xC0 + i if i < 32 else 0x3C0 + i - 32 for i in range(n)]
    return mvt.job('KASSE', f"""//KASSE    EXEC PGM=KASSE,REGION=512K
{LIB.replace('SYSUDUMP DD SYSOUT=A', 'SYSUDUMP DD SYSOUT=D')}//INDEXD   DD DSN=KASSE.INDEXD,DISP=SHR
//KASSDAT  DD DSN=KASSE.KASSDAT,DISP=OLD
//JOURNAL  DD DSN=KASSE.JOURNAL,DISP=OLD
""" + ''.join(f"//{'TERM' if i == 0 else '':8} DD UNIT={a[i]:03X}\n" for i in range(n)) + (f"//STOPS    DD {'DSN=KASSE.STOPS,DISP=SHR' if live else 'DUMMY,DCB=(' + fb(80, 6400) + ')'}\n//KARTEN   DD *\n") + """##0
/*
""", f'T{day}{n:02d}\n' + '\n'.join(text))
def klist():
    return mvt.job('KLIST', f"""//LISTE    EXEC PGM=KLIST
{LIB}//KASSDAT  DD DSN=KASSE.KASSDAT,DISP=SHR
//JOURNAL  DD DSN=KASSE.JOURNAL,DISP=SHR
//LISTE    DD SYSOUT=A,DCB=(RECFM=FA,LRECL=121,BLKSIZE=121)
""")
if __name__ == '__main__': sys.stdout.write(globals()[sys.argv[1]](*sys.argv[2:]))
