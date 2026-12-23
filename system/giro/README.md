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
| `giroums.cobol` | after posting: the last 24 or 64 movements of every account for the counter screen; old balance and movements must give the new balance. `umsatz.py` works them out from the books and compares |
| `girodruc.cobol` | prints the statements by branch |
| `giroabsl.cobol` | end of a quarter: interest from the figures of `girobuch`, charges, a settlement for every account |
| `giroabsa.cobol` | after it: the settlements of the private customers become lines of their next monthly statement (July 1975; before that they were missing there, and `giroausz` stopped) |
| `girodaue.cobol` | standing orders due since the last evening |
| `giroaend.cobol` | new and closed accounts, limits, names; refuses what does not fit |
| `quarter.py` | several evenings with the end of a quarter in the middle, and what must come out |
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

- **Generations:** the master file is `GIRO.STAMM(0)`, every evening makes `(+1)` with the changes, `(+2)` with the postings and at the quarter's end `(+3)`. Four are kept. Needed once: job `gidx` (index and a pattern, else IEF218I).
- Sorted input is deleted after each sort; otherwise WORKA0 is too small on the last evening of a quarter.

**Test in January 1975 over the end of a quarter,** 27 and 30 September, 1 and 2 October 1974: 157,000 orders, 14,440 standing orders for 6,638,295.00 DM, 20 new accounts, 4 closed, 20 limits, 7 wrong cards refused.
Settlement on 30 September: 7,831.40 DM credit interest, 43,383.15 DM debit interest, 181,023.60 DM charges. At the end **40,608 accounts compared, none different.** An evening takes six to ten seconds.
To repeat: `quarter.py DIR 1974-09-30 1974-09-27 1974-09-30 1974-10-01 1974-10-02`, `tape.py` with stamm, dauer, soll, auftrag1, aender1 and so on, jobs `gidx` (once), `qlad DIR`, `qtag DIR 1` to `4`, `qpruf`.

## Side by side with the paper, from 1 April 1975

- **One rule for both.** From April 1975 `tools/movements.py` posts by the machine's rule (`settle_machine`), and from June the quarterly closing of the books counts day by day (`figures.py`, `machine_quarter` in `tools/month.py`). By hand it was the average of the month-ends: for the last quarter of 1974 that gave 993,914.57 DM debit interest, day by day it is 1,063,861.83.
- `evenings.py YYYY-MM DIR` makes a month as branches and document reader deliver it: a directory per week with orders, changes, standing orders, plan, and at the end every balance to expect. Job `wlad` loads a week from tape, `qtag DIR n` runs an evening, `qpruf` compares.
- Accounts to be closed get card kind `S` on the last evening: what is left is paid out and `girobuch` closes them.
- Private customers' lines wait in `GIRO.SAMMEL`; `giroausz` takes out those whose day it is (decision 54).

**January 1975 as a rehearsal, a whole month:** 22 evenings, 608,506 orders and 14,657 standing orders, `parallel.sh DIR`. Every evening's totals agree, and at the end 41,445 accounts, none different. About ten seconds an evening, half of it for sorting the statements.

What the rehearsal showed, and what was changed:
- **An evening is valid only with its last two steps.** All programs write to work files; `SICH1` makes the new generation of the master file, `SICH2` the one of the waiting lines. Until then a failed job simply runs again from the start; between the two it goes on with `RESTART=SICH2`. Before, a job that failed late would have posted the evening twice.
- **No evening twice, none left out.** Every account carries the day of its last posting (`K-BUCHTAG`). `giroaend` stops when the newest one in the file is not the evening before.
- A program that finds an error now ends with code 16; the following steps do not run.
- The disks: master file, movements and standing orders on BANK03, orders and statements on BANK04, waiting lines alone on BANK05, sorting on WORK02; the archive of the week on WORKA0, the waiting lines of a closing on PERMA0.
- SORT cannot merge two files here (abend 0C1); `giroausz` does it itself.
- `week_check.py` compares the listing with the plan.

**A real stop, April 1975:** the evening of 1 April cancelled while `girobuch` was writing. After the restart the job ran again from the start and posted once; a third start was refused ("DER STAMM STEHT AUF DEM ABEND 750401, ERWARTET 750327").
After a cancelled job the initiator does not come back by itself: `mvsdown.sh`, `mvsup.sh`, `warm.sh`.

## Still missing
The keyed file for the screen, correction of the system's year.
- `giroausz` checks every statement of a private customer (old balance and items give the new balance) and ends with RC 16 if one is wrong. The largest day of the waiting lines (`GIRO.WARTEN`) is the last evening of the month.
- Tapes: `save.sh` writes accounts, waiting lines and standing orders to a tape of the library, reads it back and compares; `save.sh check VOLUME` restores the accounts and compares them with the books. `TAPES=1 parallel.sh` does it every week.
- `handover.sh` leaves the balances in the reader of SCHALTER; `system/month-end.sh` enters them there when they wait (from October 1975 every month).
- A test of a closing includes the evening after it: only then the statements show whether the settlement has arrived.
- `parallel.sh` starts the guest again by itself when an evening was not made valid, at most twice a week, and goes on with that evening.
- On the evening an account is closed, its last orders are marked as promised by the branch: the rest is paid out before ordinary orders.

## Second copies (decision 63, `papers/1975-12-31-second-copies.md`)

- **Archive.** From January 1976 step `ARCHIV` (`giroarch`) of the evening run keeps every printed line of the evening in `GIRO.ARCH1` to `5`; after the last evening of a week `save.sh archive WEEK-DIRECTORY` writes them to a tape of their own, reads it back and compares. `parallel.sh` does it
  before anything else is saved and stops if it fails. `week_check.py` compares the lines printed with the lines kept.
- **Orders.** The tape the document reader wrote (`giro.aws`) goes into the library before the next week is written.
- **Second copy.** `jobs.py qzwei CARD VOLUME...` with the tapes in the order of their days, program `girozwei`. The card: account 8, from and to JJMMTT, request 8, date 8. Drive 581, the operator puts on one tape after the other. Script: `zweitschrift.sh ACCOUNT FROM TO REQUEST`.
- **Check.** `zweit.py ACCOUNT LISTING DIR YYYY-MM ...` works out every line from the orders and the books alone.
- **October to December 1975** were made again: `save.sh start B00018`, then `NACHLAUF=1 parallel.sh DIRECTORY` for every month and `save.sh compare VOLUME` against its month-end tape. Everything stands in data sets `NACH.*`; the accounts of the bank are only read. The orders come from
  `system/work/orders` (checksums in `SHA256SUMS`; in the nightly backup, not in git).

## Accounts and waiting lines belong together (January 1976)

- On 6 January `SICH2` found no room on BANK05, the master file already had its generation, and the next evening ran without the lines of that day. `giroausz` noticed it (RC 16).
- `SICH1` now takes the room for the waiting lines too (`PLATZ`): without it no new state, and the next evening refuses to run.
- After a stop between the two steps `parallel.sh` runs `qsammel` before anything else. It sees from the generation numbers that the lines are missing: STAMM minus SAMMEL is `system/work/giro.distance`. After a restore of only one of them write the new distance there.
- By hand: `jobs.py qweg NAME=VOLUME ...` takes generations out of the catalogue and off the pack.

## Morning list (decision 64)

Last steps of every evening from February 1976, after the copies: `giromorg` (what was not paid, with balance, limit, who decides, how often in twelve months), a sort by branch, `giromdru`. History `GIRO.NICHTB`, one record per item; items of the same day are dropped first, so an evening may run again.
A payment refused at the counter is only counted. `week_check.py` compares number and sum with the plan. By itself for tests: `jobs.py qmorg TTMMJJ`. Once: `midx`.

Loans to a tape at the month's end: `save.sh loans YYYY-MM-DD`.
