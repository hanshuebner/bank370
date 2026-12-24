#!/usr/bin/env python3
"""The savings programs under OS/360 (user MVS): card decks. Side by side with CMS until they are in charge (decision 84). Usage: mvs.py JOB [ARGUMENTS] > DECK
sidx                    once: the generations of accounts and posted cards, and the pattern they need
sueb [test]             compile the programs into SPAR.LOAD; the sources are the ones CMS uses. test: SPARBUCH pretends a difference
slad YEAR LAST          the accounts from the tape of kasseaus.exec (drive 581) as a new generation; the rates of YEAR; LAST (YYMMDD) is the last evening in them
stab YEAR               only the rates and the branches
sjour FILE N            for a trial: FILE as the savings cards from the counters' journal, KASSE.SPARKn
stag N DIR DAY [LIST] [JOURNAL]   evening N of a week (job STAGN): DIR/DAY-gut.deck is checked, sorted, posted; LIST: with the lists for the branches (or ''); JOURNAL: the data set with the counters' savings cards, after a day at the terminals
ssatz YYYY-MM-DD [RATE]  a new rate from that day (sim/bank/savings-rates.csv; RATE, hundredths of a percent, only for a trial), after the last evening before it
szins YYYY              the year's interest, after the last evening of December; the list is SPAR.ZLISTE
smarke NAME...          after a trial: remove its marks (SPAR.N010777, SPAR.ZINS77), or the real run would be refused
sbest                   the balance lists for the branches
svgl                    every account, all 80 characters, against the tape of kasseaus.exec from the same evening
Accounts (SPAR.STAMM) and posted cards (SPAR.GEBUCHT) become valid in one and the same step (GILT, program SPARGILT), and only when all steps before ended with code 0. So an evening that was cut off is simply run again, and an evening that is posted is refused by TAGPRUEF: its cards are not later than the last ones posted."""
import importlib.util, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
def load(name, p): spec = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
mvt = load('mvt_jobs', HERE.parent / 'mvt/jobs.py')
PROGRAMS = 'sparbuch', 'tagpruef', 'tagliste', 'bestlist', 'hspar', 'satzneu', 'zinsen', 'spargilt'
# under OS/360 a difference ends with code 16, and step GILT (valid) does not run
STOP = [('           STOP RUN.', '           IF DIFFERENZ NOT = ZERO MOVE 16 TO RETURN-CODE.\n           STOP RUN.')]
PACK = 'PERMA0'; FB = 'RECFM=FB,LRECL=80,BLKSIZE=6400'
LIB = '//STEPLIB  DD DSN=SPAR.LOAD,DISP=SHR\n//SYSOUT   DD SYSOUT=A\n//SYSUDUMP DD SYSOUT=A\n'
def new(dsn, cyl, disp='CATLG', dcb=FB): return f"DSN={dsn},DISP=(NEW,{disp},DELETE),\n//             UNIT=3330,VOL=SER={PACK},SPACE=(CYL,({cyl},2),RLSE),\n//             DCB=({dcb})"
def gen(dsn, cyl, disp='CATLG'): return new(f'{dsn}(+1)', cyl, disp, 'SPAR.MODELL,' + FB)
TAPE = "UNIT=581,VOL=(,RETAIN,SER=KASSEI),LABEL=(1,NL),\n//             DISP=(OLD,PASS),DCB=(RECFM=FB,LRECL=80,BLKSIZE=8000)"
def weg(*names):
    """Remove the files of an earlier run: those in the catalogue, then those a run that was cut off left on the pack without an entry (the next run could not make them again)."""
    return mvt.weg(*names) + '//WEG2     EXEC PGM=IEFBR14\n' + ''.join(f"//D{i}       DD DSN={n},DISP=(MOD,DELETE),\n//             UNIT=3330,VOL=SER={PACK},SPACE=(TRK,(1,1))\n" for i, n in enumerate(names))
def copy(name, out, src): return f"//{name:8} EXEC PGM=IEBGENER,COND=(0,NE)\n//SYSPRINT DD SYSOUT=A\n//SYSIN    DD DUMMY\n//SYSUT2   DD {out}\n//SYSUT1   DD {src}\n"
def sort(name, a, out, fields, after='(OLD,DELETE)'):
    work = ''.join(f'//SORTWK0{i} DD UNIT=2314,VOL=SER=SORTA0,SPACE=(CYL,(8),,CONTIG)\n' for i in (1, 2, 3))
    return f"//{name:8} EXEC PGM=SORT,PARM='MSG=AP',COND=(0,NE)\n//SYSOUT   DD SYSOUT=A\n//SORTLIB  DD DSN=SYS1.SORTLIB,DISP=SHR\n{work}//SORTIN   DD DSN={a},DISP={after}\n//SORTOUT  DD {out}\n//SYSIN    DD *\n SORT FIELDS=({fields})\n END\n/*\n"
def gilt(first, gen1, *marks):
    """The last step: OS/360 catalogues a new generation at once, even with PASS (1 June 1977), so the programs before write plain data sets and SPARGILT makes both generations in one step.
    The cards (or the rates) are catalogued before the accounts: should OS/360 stop just between the two, the evening is refused and not posted twice."""
    return f"""//GILT     EXEC PGM=SPARGILT,COND=(0,NE)
{LIB}""" + ''.join(f'//MARKE    DD {new(m, 1)}\n' for m in marks) + f"""//ALT1     DD DSN={first},DISP=(OLD,DELETE,KEEP)
//ALT2     DD DSN=SPAR.NEU,DISP=(OLD,DELETE,KEEP)
//NEU1     DD {gen(gen1, 1)}
//NEU2     DD {gen('SPAR.STAMM', 22)}
"""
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
 BLDG INDEX=SPAR.SATZ,ENTRIES=3,DELETE
/*
""")
def sueb(test=''):
    progs = PROGRAMS[:1] if test else PROGRAMS; stop = [(STOP[0][0], STOP[0][1].replace('NOT = ', '= '))] if test else STOP
    steps = ''.join(mvt.schritte(p.upper(), i, n=str(i)) for i, p in enumerate(progs)).replace('BANK.LOAD', 'SPAR.LOAD')
    lib = f"//LIB      EXEC PGM=IEFBR14\n//LOAD     DD DSN=SPAR.LOAD,DISP=(NEW,CATLG),UNIT=3330,\n//             VOL=SER={PACK},SPACE=(CYL,(3,1,20)),\n//             DCB=(RECFM=U,BLKSIZE=7294)\n"
    return mvt.job('SUEB', ('' if test else mvt.weg('SPAR.LOAD') + lib) + steps, *(mvt.cobol(HERE / f'{p}.cobol', stop if p in ('sparbuch', 'zinsen') else ()) for p in progs))
def rates(year):
    """The cards of ZINSSATZ DATEN: the rate on 1 January and every change in the year."""
    sys.path.insert(0, str(ROOT / 'tools')); from books import read, BANK
    r = [(x['from'], int(x['rate'])) for x in read(BANK / 'savings-rates.csv')]; first = [v for d, v in r if d <= f'{year}-01-01'][-1]
    return '\n'.join([f'0101{first:04d}'] + [f'{d[8:]}{d[5:7]}{v:04d}' for d, v in r if d[:4] == str(year) and d[5:] != '01-01'])
def tables(year): return mvt.weg('SPAR.STELLEN') + copy('SATZ', gen('SPAR.SATZ', 1), '*\n##0\n/*') + copy('STELLEN', new('SPAR.STELLEN', 1), '*\n##1\n/*'), rates(year), (HERE / 'stellen.daten').read_text().rstrip('\n')
def stab(year): t = tables(year); return mvt.job('STAB', *t)
def slad(year, last):
    card = f'{"0" * 24}{last[4:]}{last[2:4]}{last[:2]}'
    t, *cards = tables(year); return mvt.job('SLAD', t + copy('KONTEN', gen('SPAR.STAMM', 22), TAPE) + copy('KARTEN', gen('SPAR.GEBUCHT', 1), '*\n##2\n/*'), *cards, card)
def sjour(file, n):
    # the cards of FILE as the counters' journal of evening N would leave them
    return mvt.job('SJOUR', weg(f'KASSE.SPARK{n}') + copy('JOURNAL', new(f'KASSE.SPARK{n}', 1), '*\n##0\n/*'), Path(file).read_text().rstrip('\n'))
def stag(n, d, day, lists='', journal=''):
    cards = (Path(d) / f'{day}-gut.deck').read_text().split('\n', 1)[1].rstrip('\n'); assert journal or not (Path(d) / f'{day}.kasse').exists(), 'a day at the counters: give the data set of their cards'
    text = weg('SPAR.GUT', 'SPAR.TAG', 'SPAR.NEU', 'SPAR.LISTE', 'SPAR.LISTS', 'SPAR.SUMMEN', *(['SPAR.KARTEN'] if journal else [])) + (copy('KARTEN', new('SPAR.KARTEN', 2), '*\n##0\n/*') + copy('JOURNAL', 'DSN=SPAR.KARTEN,DISP=(MOD,KEEP)', f'DSN={journal},DISP=SHR') if journal else '') + f"""//PRUEFEN  EXEC PGM=TAGPRUEF,COND=(0,NE)
{LIB}//STELLDAT DD DSN=SPAR.STELLEN,DISP=SHR
//LETZTER  DD DSN=SPAR.GEBUCHT(0),DISP=SHR
//GUTDAT   DD {new('SPAR.GUT', 1)}
//KARTEN   DD {'DSN=SPAR.KARTEN,DISP=(OLD,DELETE,KEEP)' if journal else '*' + chr(10) + '##0' + chr(10) + '/*'}
""" + sort('SORT1', 'SPAR.GUT', new('SPAR.TAG', 1), '1,8,CH,A,19,6,CH,A') + f"""//BUCHEN   EXEC PGM=SPARBUCH,COND=(0,NE)
{LIB}//ALTDAT   DD DSN=SPAR.STAMM(0),DISP=SHR
//SATZDAT  DD DSN=SPAR.SATZ(0),DISP=SHR
//LISTE    DD {new('SPAR.LISTE', 4, dcb='RECFM=FB,LRECL=133,BLKSIZE=6384')}
//POSTEN   DD DSN=SPAR.TAG,DISP=SHR
//NEUDAT   DD {new('SPAR.NEU', 22)}
{gilt('SPAR.TAG', 'SPAR.GEBUCHT')}//SUMMEN   EXEC PGM=HSPAR,COND=(0,NE)
{LIB}//SPARKTO  DD DSN=SPAR.STAMM(+1),DISP=OLD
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
def rechnen(job, pgm, marke, extra, *cards):
    # accounts and table of rates become valid together; the mark is a data set that can exist only once, so step GILT is refused the second time
    return mvt.job(job, weg('SPAR.NEU', 'SPAR.SATZNEU', 'SPAR.ZLISTE') + f'''//RECHNEN  EXEC PGM={pgm}
{LIB}//ALTDAT   DD DSN=SPAR.STAMM(0),DISP=SHR
//SATZDAT  DD DSN=SPAR.SATZ(0),DISP=SHR
//NEUDAT   DD {new('SPAR.NEU', 22)}
//SATZNEU  DD {new('SPAR.SATZNEU', 1)}
//{extra}
''' + gilt('SPAR.SATZNEU', 'SPAR.SATZ', marke), *cards)
def ssatz(date, trial=''):
    y, m, d = date.split('-'); sys.path.insert(0, str(ROOT / 'tools')); from books import read, BANK
    rate, = [int(trial)] if trial else [int(r['rate']) for r in read(BANK / 'savings-rates.csv') if r['from'] == date]; marke = f'SPAR.N{d}{m}{y[2:]}'
    return rechnen('SSATZ', 'SATZNEU', marke, 'AENDER   DD *\n##0\n/*', f'{d}{m}{rate:04d}')
def szins(year): return rechnen('SZINS', 'ZINSEN', f'SPAR.ZINS{year[2:]}', f'ZLISTE   DD {new("SPAR.ZLISTE", 6)}')
def smarke(*names): assert all(n.startswith(('SPAR.N', 'SPAR.ZINS')) and n[-6:].lstrip('ZINS').isdigit() for n in names), names; return mvt.job('SMARKE', weg(*names))
def sbest(): return mvt.job('SBEST', f'''//BESTLIST EXEC PGM=BESTLIST
{LIB}//ALTDAT   DD DSN=SPAR.STAMM(0),DISP=SHR
//STELLDAT DD DSN=SPAR.STELLEN,DISP=SHR
//LETZTER  DD DSN=SPAR.GEBUCHT(0),DISP=SHR
//DRUCK    DD SYSOUT=A,DCB=(RECFM=FA,LRECL=133,BLKSIZE=133)
''')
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
