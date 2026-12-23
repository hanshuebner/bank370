#!/usr/bin/env python3
"""Card decks for the counters under OS/360 (user MVS): jobs.py JOB [ARGUMENTS] > DECK
kueb [kasse|klade|klist|termon ...]   assemble TERMON and compile the programs (nothing named: the library anew)
kdat          the accounts (load.py accounts, tape on drive 581) into the counters' file, index, empty journal; kdat only: the journal stays, the accounts are made again from it at the next start
kasse DAY N CARDS   the counters open: day YYMMDD, N terminals (0C0-0DF, then 3C0 on), staff and stopped checks from the file CARDS
klist         journal of the day and every account that moved
Data sets KASSE.* on WORK02 (trial; BANK04 has no room for them beside the evenings)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'mvt'))
import importlib.util
_s = importlib.util.spec_from_file_location('mvtjobs', HERE.parent / 'mvt/jobs.py'); mvt = importlib.util.module_from_spec(_s); _s.loader.exec_module(mvt)
BLOCKS, JOURNAL = 5400, 30000
def source(p):
    t = (HERE / f'{p}.cobol').read_text()
    for c in ('kassdat', 'journal'): t = t.replace(f'           COPY {c.upper()}.\n', (HERE / f'{c}.copy').read_text())
    return t
def pack(v, cyl, dcb, dsn, contig=''): return f"DSN={dsn},DISP=(NEW,CATLG,DELETE),\n//             UNIT=3330,VOL=SER={v},SPACE=(CYL,({cyl}){contig}),\n//             DCB=({dcb})"
def weg(*names): return '//WEG      EXEC PGM=IEFBR14\n' + ''.join(f'//D{i}       DD DSN={n},DISP=(MOD,DELETE),\n//             UNIT=3330,SPACE=(TRK,(1,1))\n' for i, n in enumerate(names))
LIB = '//STEPLIB  DD DSN=KASSE.LOAD,DISP=SHR\n//SYSOUT   DD SYSOUT=A\n//SYSUDUMP DD SYSOUT=A\n'
def kueb(*names):
    steps, data = '', []
    if not names: steps = weg('KASSE.LOAD') + "//LIB      EXEC PGM=IEFBR14\n//LOAD     DD DSN=KASSE.LOAD,DISP=(NEW,CATLG),UNIT=3330,\n//             VOL=SER=WORK02,SPACE=(CYL,(3,1,20)),\n//             DCB=(RECFM=U,BLKSIZE=7294)\n"
    names = names or ('termon', 'klade', 'klist', 'kasse')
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
        steps += mvt.schritte(n.upper(), len(data), n=str(len(data))).replace('BANK.LOAD', 'KASSE.LOAD').replace('//SYSLIB   DD DSN=SYS1.COBLIB,DISP=SHR', '//SYSLIB   DD DSN=SYS1.COBLIB,DISP=SHR\n//         DD DSN=KASSE.LOAD,DISP=SHR'); data.append(source(n))
    return mvt.job('KUEB', steps, *data)
def kdat(only=''):
    t = mvt.job('KDAT', weg('KASSE.KASSDAT', 'KASSE.INDEXD', *([] if only else ['KASSE.JOURNAL'])) + f"""//LADEN    EXEC PGM=KLADE
{LIB}//INDEXD   DD {pack('WORK02', 3, 'RECFM=FB,LRECL=80,BLKSIZE=6400', 'KASSE.INDEXD')}
//KASSDAT  DD {pack('WORK02', 58, 'DSORG=DA', 'KASSE.KASSDAT', ',,CONTIG')}
//JOURNAL  DD {pack('WORK02', 30, 'DSORG=DA', 'KASSE.JOURNAL', ',,CONTIG')}
//KONTEN   DD UNIT=581,VOL=(,RETAIN,SER=KASSEI),LABEL=(1,NL),
//             DISP=(OLD,PASS),DCB=(RECFM=FB,LRECL=80,BLKSIZE=8000)
""")
    return t.replace('DSN=KASSE.JOURNAL,DISP=(NEW,CATLG,DELETE)', 'DSN=&&JLEER,DISP=(NEW,DELETE)') if only else t
def kasse(day, n, cards):
    n = int(n); a = [0xC0 + i if i < 32 else 0x3C0 + i - 32 for i in range(n)]
    return mvt.job('KASSE', f"""//KASSE    EXEC PGM=KASSE,REGION=512K
{LIB}//INDEXD   DD DSN=KASSE.INDEXD,DISP=SHR
//KASSDAT  DD DSN=KASSE.KASSDAT,DISP=OLD
//JOURNAL  DD DSN=KASSE.JOURNAL,DISP=OLD
""" + ''.join(f"//{'TERM' if i == 0 else '':8} DD UNIT={a[i]:03X}\n" for i in range(n)) + """//KARTEN   DD *
##0
/*
""", f'T{day}{n:02d}\n' + Path(cards).read_text().rstrip('\n'))
def klist():
    return mvt.job('KLIST', f"""//LISTE    EXEC PGM=KLIST
{LIB}//KASSDAT  DD DSN=KASSE.KASSDAT,DISP=SHR
//JOURNAL  DD DSN=KASSE.JOURNAL,DISP=SHR
//LISTE    DD SYSOUT=A,DCB=(RECFM=FA,LRECL=121,BLKSIZE=121)
""")
if __name__ == '__main__': sys.stdout.write(globals()[sys.argv[1]](*sys.argv[2:]))
