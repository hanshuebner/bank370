#!/usr/bin/env python3
"""Card decks for the trial of OS/360 MVT as a guest under VM (user MVS): job control and data.
Usage: jobs.py JOB   writes the deck to standard output. Jobs: laden, ueberset, buchen (savings, evening run);
girolad, giroueb, girotag [ORDER A|M] (keyed file: transfers one by one, with a crash at an order), giropru;
bildueb, bild [UNIT] (account inquiry at a screen).
The accounts are those of the test in system/savings/posting_deck.py; its postings are invented."""
import subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; SAV = HERE.parent / 'savings'
def job(name, text, *data):
    """JCL in capitals, 71 columns at most; a line ##N is replaced by the Nth piece of data."""
    out = [f"//{name:8} JOB 1,'EBERSBR. BANK',CLASS=A,MSGCLASS=A,",'//             MSGLEVEL=(1,1),REGION=1024K,TIME=1440']
    for l in text.strip('\n').splitlines():
        if l.startswith('##'): out += data[int(l[2:])].splitlines(); continue
        assert len(l) <= 71, l; out.append(l)
    return '\n'.join(out + ['//']) + '\n'
def pieces():
    """The deck of posting_deck.py, cut at its :READ cards."""
    d = {}
    for part in subprocess.run([sys.executable, SAV / 'posting_deck.py'], capture_output=True, text=True, check=True).stdout.split(':READ ')[1:]:
        head, body = part.split('\n', 1); d[head.split()[0]] = body
    return d
def cobol(p, replace=()):
    """Our program for this system: the block length comes from the data set."""
    t = Path(p).read_text().replace('RECORDING MODE IS F ', 'BLOCK CONTAINS 0 RECORDS RECORDING MODE IS F\n          ')
    for a, b in replace: assert a in t, a; t = t.replace(a, b)
    return t
FB = 'DCB=(RECFM=FB,LRECL=80,BLKSIZE=6400)'
def new(dsn, cyl): return f"""DSN={dsn},DISP=(NEW,CATLG),
//             UNIT=3330,VOL=SER=WORKA0,SPACE=(CYL,({cyl},2)),
//             {FB}"""
def weg(*names):
    """A step that removes data sets of an earlier run, if there are any."""
    return '//WEG      EXEC PGM=IEFBR14\n' + ''.join(f'''//D{i}       DD DSN={n},DISP=(MOD,DELETE),
//             UNIT=3330,SPACE=(TRK,(1,1))
''' for i, n in enumerate(names))
def laden():
    d = pieces(); steps = weg('BANK.SPARALT', 'BANK.POSTEN', 'BANK.ZINSSATZ')
    for i, (n, k) in enumerate((('SPARALT', 'SPARALT'), ('POSTEN', 'POSTEN'), ('ZINSSATZ', 'ZINSSATZ'))):
        steps += f"""//L{i}       EXEC PGM=IEBGENER
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT2   DD {new('BANK.' + n, 25 if i == 0 else 1)}
//SYSUT1   DD *
##{i}
/*
"""
    return job('SPARLAD', steps, d['SPARALT'], d['POSTEN'], d['ZINSSATZ'])
def schritte(name, i, opt='APOST,LOAD,SXREF', n=''):
    """Compile piece i of the data and link it into BANK.LOAD(name)."""
    work = ''.join(f"//SYSUT{u}   DD UNIT=SYSDA,SPACE=(460,(700,100))\n" for u in range(1, 5))
    return f"""//COB{n:5} EXEC PGM=IKFCBL00,PARM='{opt}'
//SYSPRINT DD SYSOUT=A
//SYSPUNCH DD DUMMY
{work}//SYSLIN   DD DSN=&&OBJ{n},DISP=(MOD,PASS),UNIT=SYSDA,
//             SPACE=(TRK,(10,5))
//SYSIN    DD *
##{i}
/*
//LKED{n:4} EXEC PGM=IEWL,PARM='LIST,XREF,LET',COND=(5,LT)
//SYSLIB   DD DSN=SYS1.COBLIB,DISP=SHR
//SYSPRINT DD SYSOUT=A
//SYSUT1   DD UNIT=SYSDA,SPACE=(1024,(50,20))
//SYSLMOD  DD DSN=BANK.LOAD({name}),DISP=OLD
//SYSLIN   DD DSN=&&OBJ{n},DISP=(OLD,DELETE)
"""
def ueberset():
    return job('SPARUEB', weg('BANK.LOAD') + """//LIB      EXEC PGM=IEFBR14
//LOAD     DD DSN=BANK.LOAD,DISP=(NEW,CATLG),UNIT=3330,
//             VOL=SER=WORKA0,SPACE=(CYL,(5,1,20)),
//             DCB=(RECFM=U,BLKSIZE=7294)
""" + schritte('SPARBUCH', 0), cobol(SAV / 'sparbuch.cobol'))
def buchen():
    return job('SPARTAG', weg('BANK.SPARNEU') + f"""//BUCHEN   EXEC PGM=SPARBUCH,REGION=256K
//STEPLIB  DD DSN=BANK.LOAD,DISP=SHR
//SYSOUT   DD SYSOUT=A
//SYSUDUMP DD SYSOUT=A
//ALTDAT   DD DSN=BANK.SPARALT,DISP=SHR
//POSTEN   DD DSN=BANK.POSTEN,DISP=SHR
//SATZDAT  DD DSN=BANK.ZINSSATZ,DISP=SHR
//NEUDAT   DD {new('BANK.SPARNEU', 25)}
//LISTE    DD SYSOUT=A,DCB=(RECFM=FA,LRECL=133,BLKSIZE=133)
""")
# ---- current accounts in a keyed file (ISAM), posted one by one with a journal ----
def signed(v, n):
    s = f'{abs(v):0{n}d}'; return s if v >= 0 else s[:-1] + '}JKLMNOPQR'[int(s[-1])]
def giro():
    """Accounts (number, balance, limit), 2,500 invented transfers, and the balances that must come out."""
    import random; sys.path.insert(0, str(HERE.parent.parent / 'tools')); import books as b
    acc, gone, num = b.accounts(), b.closed(), {x['account']: x['new_number'] for x in b.read(b.BANK / 'new-numbers.csv')}
    bal = {x['account']: int(x['closing_pf']) for x in b.read(b.months()[-1])}
    rows = sorted((num[k], bal[k], int(acc[k]['limit_pf'] or 0)) for k in bal if k in num and k not in gone and acc[k]['product'] in ('GP', 'GB'))
    r = random.Random('giro'); now, lim, orders, no = {n: v for n, v, _ in rows}, {n: l for n, _, l in rows}, [], 0
    names = list(now); few = r.sample(names, 60)                    # sixty busy accounts, so that the order matters
    for _ in range(2500):
        a, c = (r.choice(few if r.random() < .5 else names) for _ in 'ab'); v = round(r.lognormvariate(5, 1.2) * 100)
        if r.random() < .01: c = '99999999'
        orders.append((a, c, v))
        if c not in now or a == c or v > now[a] + lim[a]: no += 1; continue
        now[a] -= v; now[c] += v
    return rows, orders, sorted(now.items()), no
def girolad():
    rows, orders, soll, no = giro(); print(len(rows), 'accounts', len(orders), 'orders', no, 'to be refused, total', sum(v for _, v in soll), file=sys.stderr)
    return job('GIROLAD', weg('BANK.GIRO', 'BANK.PROTOK', 'BANK.AUFTRAG', 'BANK.SOLL') + f"""//LADEN    EXEC PGM=GIROLAD
//STEPLIB  DD DSN=BANK.LOAD,DISP=SHR
//SYSOUT   DD SYSOUT=A
//SYSUDUMP DD SYSOUT=A
//GIRO     DD DSN=BANK.GIRO,DISP=(NEW,CATLG),UNIT=3330,
//             VOL=SER=WORKA0,SPACE=(CYL,(30),,CONTIG),
//             DCB=(DSORG=IS,CYLOFL=2,OPTCD=WYLR)
//PROTOK   DD DSN=BANK.PROTOK,DISP=(NEW,CATLG),UNIT=3330,
//             VOL=SER=WORKA0,SPACE=(CYL,(4)),DCB=DSORG=DA
//KARTEN   DD *
##0
/*
//A        EXEC PGM=IEBGENER
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT2   DD {new('BANK.AUFTRAG', 1)}
//SYSUT1   DD *
##1
/*
//S        EXEC PGM=IEBGENER
//SYSPRINT DD SYSOUT=A
//SYSIN    DD DUMMY
//SYSUT2   DD {new('BANK.SOLL', 20)}
//SYSUT1   DD *
##2
/*
""", *('\n'.join(x) for x in ([f'{n}{signed(v, 13)}{l:011d}' for n, v, l in rows], [f'{a}{c}{v:011d}' for a, c, v in orders], [f'{n}{signed(v, 13)}' for n, v in soll])))
def giroueb():
    p = ('girolad', 'girobu', 'giropru')
    return job('GIROUEB', ''.join(schritte(n.upper(), i, n=str(i)) for i, n in enumerate(p)), *((HERE / f'{n}.cobol').read_text() for n in p))
def girotag(at='0', how='A'):
    return job('GIROTAG', """//BUCHEN   EXEC PGM=GIROBU
//STEPLIB  DD DSN=BANK.LOAD,DISP=SHR
//SYSOUT   DD SYSOUT=A
//GIRO     DD DSN=BANK.GIRO,DISP=SHR
//PROTOK   DD DSN=BANK.PROTOK,DISP=OLD
//AUFTRAG  DD DSN=BANK.AUFTRAG,DISP=SHR
//STURZ    DD *
##0
/*
""", f'{int(at):05d}{how}')
def giropru():
    return job('GIROPRU', """//PRUEFEN  EXEC PGM=GIROPRU
//STEPLIB  DD DSN=BANK.LOAD,DISP=SHR
//SYSOUT   DD SYSOUT=A
//GIRO     DD DSN=BANK.GIRO,DISP=SHR
//SOLL     DD DSN=BANK.SOLL,DISP=SHR
""")
def bildueb():
    return job('BILDUEB', """//ASM      EXEC PGM=IFOX00,PARM='NODECK,LOAD'
//SYSLIB   DD DSN=SYS1.MACLIB,DISP=SHR
//SYSUT1   DD UNIT=SYSDA,SPACE=(CYL,(5,2))
//SYSUT2   DD UNIT=SYSDA,SPACE=(CYL,(5,2))
//SYSUT3   DD UNIT=SYSDA,SPACE=(CYL,(5,2))
//SYSPRINT DD SYSOUT=A
//SYSGO    DD DSN=&&OBJ,DISP=(MOD,PASS),UNIT=SYSDA,
//             SPACE=(TRK,(10,5)),
//             DCB=(RECFM=FB,LRECL=80,BLKSIZE=400)
//SYSIN    DD *
##0
/*
""" + schritte('AUSKUNFT', 1), (HERE / 'schirm.assemble').read_text(), (HERE / 'auskunft.cobol').read_text())
def bild(unit='0C1'):
    return job('BILD', f"""//AUSK     EXEC PGM=AUSKUNFT
//STEPLIB  DD DSN=BANK.LOAD,DISP=SHR
//SYSOUT   DD SYSOUT=A
//SYSUDUMP DD SYSOUT=A
//SCHIRM   DD UNIT={unit}
//GIRO     DD DSN=BANK.GIRO,DISP=SHR
""")
if __name__ == '__main__': sys.stdout.write(globals()[sys.argv[1]](*sys.argv[2:]))
