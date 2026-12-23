# OS/360 MVT as a guest under VM: the trial of 1 August 1974

VM user MVS, 8 MB, OS/360 MVT 21.8F with HASP (Kevin Leonard's package from ibiblio; packs in `system/work/mvt`, not in git).
CMS stays for development. Result and recommendation: `papers/1974-08-01-operating-system.md`.

| File | What |
|---|---|
| `jobs.py` | builds the jobs: savings posting run, keyed file, inquiry |
| `girolad.cobol` `giropru.cobol` | load 40,782 current accounts into an ISAM file; compare every account |
| `girobu.cobol` | posts transfers one by one; journal first, restart by itself |
| `schirm.assemble` | the only program that knows the 3277; COBOL calls it with 22 lines and gets 8 characters back |
| `auskunft.cobol` | inquiry at the screen while a job posts to the same file |
| `guest/` | shell helpers used from outside the machine: `mvsup.sh` log on and attach, `mvtipl.sh warm\|cold`, `sub.sh JOB...` |

## What one has to know
- The guest needs `SET TIMER REAL` (else HASP and the console stand still while it waits) and `SET ISAM ON` (else IKF111I on the first keyed read).
  In the directory: OPTION REALTIMER ISAM. ECMODE does no harm.
- Console 010 must be a real 3270 at IPL. Afterwards `V 009,MSTCONS` makes the line console the master; replies then go there.
- Reply `DATE=yy.ddd,CLOCK=hh.mm.ss,AUTO=N`. Cold start: also `Q=(,F)`, HASP options `FORMAT,NOREQ`.
- MVT counts the clock from 1960, VM from 1900: dates show as 34.212 instead of 74.213. To be patched in NIP: `LA R7,SIXTY(R7)` to displacement 0, first year 365 days.
  Until then our programs take the date from a card.
- `TIME=1440` on the JOB card, or long waits end with S522. `REGION` of 256K or more. A JCL error leaves the job on HOLD: `C job`.
- `BLOCK CONTAINS 0 RECORDS` in every sequential FD. EXCP needs an IOB of 40 bytes, with the seek address.
- An attention at the VM console while the card reader runs can lose the reader's interrupt; start over with a warm start.
- A terminal is dialled in before the job starts; a lost line is not handled yet.
- The screen console fills up, and then every message waits for it. `warm.sh` takes it out of service after the start (`V 010,OFFLINE`); from then on the line console on OPER is the only one.
- HASP asks once per job that was running at the last stop, and does nothing until every question is answered. With old jobs in the way: `warm.sh cold`.
- Three initiators are defined; two are drained at the start, since our jobs depend on each other. REGION=512K; with 1024K a second one waits for storage without a word.
- The packs BANK03, BANK04, BANK05 (private) and WORK02 (public) were built with `dasdload` (IEHDASDR is refused by the drives here) and stand in `SYS1.PARMLIB(PRESRES)`.
- All decks are read before the first job starts (`sub.sh` holds the initiator). With a job running beside the card reader the guest lost a disk interrupt twice in December 1975: no message, `D A` shows the step, PSW in enabled wait.
- An evening that is cut off can leave a half-written generation on a pack that is in no catalogue. The next run then ends with S804 at the step that wants to make it. `parallel.sh` compares catalogue and packs after such a restart and scratches only what is in no catalogue (`qkat`, `qrest` in `system/giro/jobs.py`).
  Never clean up a generation with `(+1),DISP=(MOD,DELETE)`: it catalogues an empty one and pushes out the oldest.
- Never stop the guest while a job runs (first `C job`, or wait), and leave no decks in its reader (`/purge mvs rdr NUMBER`): they run at the next start.
  A job cut off while it sorts leaves its sort files on SORTA0. Then there is no room for new ones, and the initiator ends with S804 at the next sort step, every time. The evening job of the current accounts clears SORTA0 first (step SORTFREI: `IEHPROGM`, `SCRATCH VTOC,VOL=2314=SORTA0,PURGE,SYS`).
