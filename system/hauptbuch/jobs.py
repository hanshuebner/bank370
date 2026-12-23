#!/usr/bin/env python3
"""Card decks for the general ledger under OS/360 (user MVS). Usage: jobs.py JOB [ARGUMENTS] > DECK
hueb [PROGRAM...]   compile into GIRO.LOAD (they share GIRODAT with the current accounts)
hsum DAY            after the evening: totals of current accounts, loans and savings by branch, as cards on HAUPT.SUMMEN (DAY YYMMDD). Savings from the counters' tape (kasse/day.sh morning) on drive 581
hlad DAY FILE       the first day: the ledger accounts from the cards of vouchers.py opening
hbuch DAY OLD FILE [COPY]   post the totals and the vouchers in FILE on the ledger of OLD: HAUPT.B<DAY>, never written twice. COPY: a trial with bad cards, nothing is kept
hdarl DAY           after the month's run of the loans: their totals on HAUPT.D<DAY>
hkopf FIRST DAY     steering cards for the savings (CMS files HKOPF and HFUSS): their totals of the evenings FIRST to DAY on HAUPT.S<DAY>
hwoche OLD LOANS DIR DAY:WEEK[:LOANS]...   the ledger evening after evening: totals of the current accounts (HAUPT.G<DAY>), savings (HAUPT.S<WEEK>), loans (HAUPT.D<LOANS>, the last evening of a month on its own with the new ones), vouchers from DIR/DAY.belege"""
import importlib.util, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
def load(name, p): spec = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
giro = load('giro_jobs', HERE.parent / 'giro/jobs.py'); mvt = giro.mvt; PROGRAMS = 'hsumme', 'hbuch'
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
def small(dsn): return f"DSN={dsn},DISP=(NEW,CATLG,DELETE),\n//             UNIT=3330,VOL=SER=BANK04,SPACE=(TRK,(1,1)),\n//             DCB=({CARDS})"
def hdarl(day): return mvt.job('HDARL', mvt.weg('HAUPT.D' + day) + f"""//DARLEHEN EXEC PGM=HSUMME
{giro.LIB}//STAMALT  DD DSN=DARL.STAMM,DISP=SHR
//STAMNEU  DD DUMMY,DCB=(LRECL=120,BLKSIZE=6000,RECFM=FB)
//SPAREIN  DD {NONE}
//SUMMEN   DD {small('HAUPT.D' + day)}
//WAHL     DD *
##0
/*
""", 'D' + day)
def hkopf(first, day):
    a, b = mvt.job('HSPAR', mvt.weg('HAUPT.S' + day) + f"""//LAD      EXEC PGM=IEBGENER
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT2   DD {small('HAUPT.S' + day)}
//SYSUT1   DD *
##0
/*
""", '@').split('@\n'); return f':READ HKOPF JCL A1\n{a}:READ HFUSS JCL A1\n{b}'
def hwoche(old, loans, d, *days):
    text, data = '', []
    for i, x in enumerate(days):
        day, week, *own = x.split(':'); data += [day, (Path(d) / f'{day}.belege').read_text()]
        text += f"""//B{day}  EXEC PGM=HBUCH,COND=(0,NE)
{giro.LIB}//LISTE    DD SYSOUT=A,DCB=(RECFM=FA,LRECL=121,BLKSIZE=121)
//ALT      DD DSN={LEDGER(old)},DISP=SHR
//SUMMEN   DD DSN=HAUPT.G{day},DISP=SHR
//         DD DSN=HAUPT.S{week},DISP=SHR
//         DD DSN=HAUPT.D{own[0] if own else loans},DISP=SHR
//NEU      DD {fresh(day)}
//TAGK     DD *
##{2 * i}
/*
//BELEGE   DD *
##{2 * i + 1}
/*
"""; old = day
    return mvt.job('HWOCHE', text, *data)
LEDGER = lambda day: f'HAUPT.B{day}'
def fresh(day): return f"DSN={LEDGER(day)},DISP=(NEW,CATLG,DELETE),\n//             UNIT=3330,VOL=SER=BANK04,SPACE=(TRK,(1,1)),\n//             DCB=({CARDS})"
def hlad(day, path): return mvt.job('HLAD', f"//LAD      EXEC PGM=IEBGENER\n//SYSPRINT DD SYSOUT=A\n//SYSIN    DD DUMMY\n//SYSUT1   DD *\n##0\n/*\n//SYSUT2   DD {fresh(day)}\n", Path(path).read_text())
def hbuch(day, old, path, copy=''): return mvt.job('HBUCH', f"""//BUCH     EXEC PGM=HBUCH
{giro.LIB}//LISTE    DD SYSOUT=A,DCB=(RECFM=FA,LRECL=121,BLKSIZE=121)
//ALT      DD DSN={LEDGER(old)},DISP=SHR
//SUMMEN   DD DSN=HAUPT.SUMMEN,DISP=SHR
//NEU      DD {f"DUMMY,DCB=({CARDS})" if copy else fresh(day)}
//TAGK     DD *
{day}
/*
//BELEGE   DD *
##0
/*
""", Path(path).read_text())
if __name__ == '__main__': sys.stdout.write(globals()[sys.argv[1]](*sys.argv[2:]))
