# Current accounts, under OS/360 MVT

Plan: `papers/1974-10-21-current-accounts.md`. Guest: `system/mvt/README.md`.

| File | What |
|---|---|
| `girokto.copy` | the account record, 120 characters |
| `girodat.cobol` | the only program that knows the master file; the others call it |
| `girolade.cobol` | builds the master file at the conversion |
| `giroteil.cobol` | gives every order to the account that decides about it |
| `girodisp.cobol` | decides what is paid; changes no account |
| `girobuch.cobol` | old master and postings give new master and statements; adds up the figures for the interest |
| `girodruc.cobol` | prints the statements by branch |
| `giropruf.cobol` | compares every account with the books |
| `data.py` `tape.py` `jobs.py` | a real day of `tools/movements.py` with the results to expect; the tape as the document reader writes it; the jobs |

**The evening run** `gabend`: divide, sort, decide, sort, post, sort, print. Per account first the money from outside, then what must be paid, then the rest by voucher number. Money from another customer counts for the cover from the next day on.
The old master is never changed. After a stop the job simply runs again; HASP asks for it at the warm start.

**Test in November 1974 with 31 October,** the busiest kind of day: 56,768 orders, 65,033 postings, 417 not paid for lack of cover (126,372.71 DM), 32,692 statements with 163,109 lines. All 40,911 accounts agree with `data.py`, which counts for itself. Ten seconds and
eight more for sorting the statements. The machine was stopped in the middle of posting, started again, the job repeated: 0 accounts different.

To repeat: `data.py 1974-10-31 DIR`, `tape.py system/work/tapes/giro.aws DIR/stamm DIR/auftrag DIR/soll`, mount it on 480 (`devinit`), attach 480 to MVS as 580, `V 580,ONLINE`, jobs `gueb`, `glad`, `gabend DIR`, `gpruf`. When MVT asks for the tape, mount it once more.

## What one has to know
- After WRITE the record area belongs to the system. Build the record in WORKING-STORAGE and `WRITE ... FROM`.
- SORT of 21.8F works only with the older 2314 disks as work space (pack SORTA0), 64 cylinders each for the statements.
- Many cards through the reader take minutes; a tape takes a second.
- Make the line console the master right after the start (`V 009,MSTCONS`); the 3270 console can stand still, and then the whole system does.
- 163,000 lines are 2.5 hours on one 1403 (1,100 a minute). Not every customer needs a statement every day; to be decided before April.

## Still missing
Interest and charges at the quarter's end, standing orders, openings and closings, changes of limits, the keyed file for the screen, correction of the system's year.
