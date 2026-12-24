# System failures 1973 to March 1976: downtime, customers, measures

*Asked for by the director. This is also the failure book: every new failure gets a line in the table.*

State: 23 December 2026, 13:05 (31 March 1976 on the machine). Times are CET. **M** measured from logs and time stamps, **E** estimated, **?** unknown.

## Main findings

*Written after 31 March 1976; no. 12 was added later and is not in the numbers below.*

1. **Eleven incidents in production** since the savings went live (1 October 1974). They cost **about 2 hours** of real time (E, ±15 min). About 1 h 45 min of that is delay of the current accounts' evening run.
2. **VM itself failed twice:** 5 min 12 s on 31 July 1975 and 1 min 46 s today (M). Same fault both times (CP abend PRG001), at the same action: a pack varied offline after the OS/360 guest was forced off.
3. **The July cure did not work, and today's probably will not either.** July put a 4-second wait after the forced logoff; today it is 12. But today VM failed 20 seconds after the logoff, at the tenth pack of twelve. The wait is not what decides. Not taking the packs off at all would avoid the trigger.
4. **The weak spot is the current accounts' evening run since December 1975.** October and November: 42 evenings, no failure found. From 1 December to 1 March: 7 of 63 evenings disturbed. Three times a pack was full, three times OS/360 stood still, once the input was missing.
5. **No customer was found harmed by a system failure.** No wrong statement was printed, no posting lost or doubled, no wrong balance shown. The evenings came right in the same session.
6. **Customers were harmed by program and data mistakes, not by the machine.** The worst: loan instalments charged twice since January 1974, about 400 customers, 696,206.35 DM.
7. **About three quarters of the lost time was avoidable:** waiting until somebody or a time limit noticed, and restarts that could not help.

## Production incidents

"Lost" is the time until the same work was done, less its normal duration.

| # | Date in the story | Real time | What failed | Cause | Noticed by | Lost | Customers |
|---|---|---|---|---|---|---|---|
| 1 | 1 Oct 1974, evening | 22 Dec, about 22:05 | First live savings evening held up | The new guard against double posting listed every card on the screen (program) | Looking at the run | ~2 min (E) | None |
| 2 | 31 July 1975, 18:30 | 23 Dec, 05:28:43 | **VM failed, PRG001** | Second pack varied offline, 3 s after the forced logoff | Counter test failed (20 right, 74 wrong); looked into 4 min later | **5 min 12 s** down (M); 11 min until month-end was repeated and the clock right | None: after hours. The 74 were test inquiries |
| 3 | 3 Nov 1975, 07:46 | 23 Dec, 07:15 | Counter program not up after month-end | Movements file 15 MB, a CMS file holds about 12.8 | Load script stopped | ~5 min (E) | None known: before opening, head office screens only |
| 4 | 1 Dec 1975, evening | 23 Dec, 08:18 | **OS/360 stood still** | Lost disk interrupt while cards were read beside a running job | Time limit of 7 min | ~10 min | None |
| 5 | 8 Dec 1975, evening | 23 Dec, 08:29 | **OS/360 stood still again,** then S804 at every restart | The same. Then half-written files in no catalogue; our first clean-up made it worse | The control script had been ended by its own 30-min limit | **~31 min** (10 standing still, 21 cleaning up) | None |
| 6 | 31 Dec 1975, evening | 23 Dec, 09:06 | **Pack BANK03 full,** S804 twice | Waiting lines and counter movements on one pack at the quarter's end | Abend message | ~9 min | None |
| 7 | 2 Jan 1976, evening | 23 Dec, 10:52 | **OS/360: posting job never started** | ? Not looked into, in no paper | Time limit of 5½ min | ~8 min | None |
| 8 | 6 Jan 1976, evening | 23 Dec, 11:02 | **Pack BANK05 full** (IEF257I), then the initiator died | New statement archive on the same pack. Accounts saved, waiting lines not; our check called the evening good | Statement check on 7 January: 69 did not add up | ~13 min | None: the 69 were stopped before printing. Evening of the 6th repeated |
| 9 | 2 Feb 1976, evening | 23 Dec, 11:54 | Run stood without input | Planning script failed on six accounts opened on 28/29 Feb; its error was not passed on. The guest was restarted for nothing | **The director's question,** 12:04:54 | ~14 min | None |
| 10 | 1 Mar 1976, evening | 23 Dec, 12:42 | **Pack BANK03 full,** SB37 and S804, three attempts | Files of the December catch-up (`NACH.STAMM`, four generations, and `NACH.DAUER`) never deleted: 94 cylinders free, 121 needed | Abend message, then the end of the background job | **~21 min** with no. 11. Evenings 1-5 March valid by 13:04:46 | None |
| 11 | 31 Mar 1976, 18:17 (clock) | 23 Dec, 12:57:28 | **VM failed, PRG001** | Tenth pack (155) varied offline, 20 s after the forced logoff | Script asked for the time and got no answer | **1 min 46 s** down (M), inside no. 10 | None: after hours |
| 12 | 5 Apr 1976, evening | 23 Dec, 13:47:17 | **OS/360: the first job of the week was chosen but never ran,** like no. 7 | Not proved. At the same moment the chief engineer had cards read for a trial compile at another VM user, and the savings run beside it read its own. The guest waited, no command brought it back | Looked at it after 3 min; time limit of 5½ min | ~6 min | None |
| 13 | 3 May 1976, 07:50 | 23 Dec, 15:53 | **The disk of the counter program was full at the month-end load.** Balances and movements of April did not go in, and nobody was told | Old movements, accounts twice and the new files together needed all 53,580 blocks. `month-end.sh` did not recognise the message (severity T instead of E) | The rehearsal of the demonstration stopped at the list of movements | No stop: the counters showed the right balances, only the list of movements was empty, **about 6 minutes** (07:50 to 07:56 by the clock) | Nobody had asked for movements yet |
| 14 | 10 May 1976, evening | 23 Dec, 18:03 | **The card reader of OS/360 stood still** at the second of six decks; the jobs behind it never came, nothing ran. The restart failed as well | Most likely an interrupt lost while one deck after another arrived, as in nos. 4 and 5 (not proved). After the restart the old decks were still in VM and were read again | `sub.sh` gave up after 90 seconds without a message; the second attempt ended by itself | **~12 min** (4 until the end of the retry, 8 until looked at and repaired) | None: before the first posting |
| 15 | 1 June 1976, 07:30 | 23 Dec, 18:26 | **The month-end load of the inquiry screen stopped** although everything had arrived | The check added after no. 13 looked for a word CMS cuts to eight characters, and only after the screen had been cleared | The test after the load got no form | **about 7 minutes** without the inquiry screen (07:30 to 07:37 by the clock) | None: before opening |
| 16 | 1 June 1976, 07:47 | 23 Dec, 18:43 | **The counters could not open on their first day.** The accounts were there, their file for the counters was not | Pack WORK02 had 137 cylinders free, but no 58 in one piece (IEF257I). The step did not run at all, so it had no return code, and the morning's check looked only at return codes | The counters' program ended with a JCL error | about 7 minutes by the clock (07:47 to 07:54), before opening. The file is on WORKA0 now; a step that did not run stops the morning | None |
| 17 | 1 June 1976, evening | 23 Dec, 18:51 | **The evening run posted without the counters' journal.** 1,160 current accounts wrong | The plan of the evening lacked the word `journal`: in the trials another program had written the plan, the real one (`evenings.py`) never did. Trials and rehearsal could not find it | The comparison of every account, in the same evening; everything after it stopped | about 2 minutes. The new generations were taken out, the evening before was untouched, the run repeated: 43,931 accounts, none different | None: nothing printed or sent |
| 18 | 18 June 1976, evening | 23 Dec, 19:19 | **Two runs wrote to the same tape, B00211:** the statement archive of the current accounts and the savings copy | `bankctl tape free` named a free tape but did not reserve it; the savings run asked a moment later and got the same one. Two evening runs side by side since December | The archive reads its tape back and compares it (S214, wrong block length) | about 4 minutes. The archive was written again on B00213; the savings copy is complete, all 40,122 blocks. A tape is reserved now as soon as it is named | None |
| 19 | 30 June 1976, evening | 23 Dec, 19:30 | **Pack WORK02 too full for the quarterly closing,** S804 three times at the same step (SORT5) | Since June the counters' files stand on WORK02 as well. Before the evening 168 cylinders were free, but the closing puts its lines there twice; 41 were left and 60 asked for. The check of the room knows only ordinary evenings | Abend message. `parallel.sh` started the guest again twice although that could not help (measure 4) | about 15 minutes. The sorted lines of the closing go to PERMA0 now, with 312 cylinders free; the evening was run again | None: no figure was saved before |
| 20 | 11 August 1976, evening | 23 Dec, 21:12 | **OS/360 stood still** in the evening's third job of the week, like nos. 4 and 12 | Not known. After the automatic restart the month stopped for a second reason: the room on BANK03 was measured before the half-written files had been cleared away, and looked too small (70 cylinders instead of 163) | No message for 90 seconds; then the check of the room | about 8 minutes. The packs are read again after the clearing | None |
| 21 | 6 September 1976, morning | 23 Dec, 21:58 | **The counters' program did not open** on the first morning with 14 counters | OS/360 asks the operator about every terminal that is still dark, one after another. With 15 places that took longer than Lending's terminal waited (60 s) and longer than our script allowed (90 s) | Sign-on not possible, seen at once | about 4 minutes, before opening hours. All places are switched on first now; the waiting times are longer. The next start took 15 terminals without a question | None: nothing had been posted |
| 22 | October 1976, evenings; seen on the 29th | 23 Dec, 23:14 | **Savings totals did not reach the general ledger,** and the final comparison of the savings found no figures | New programs put into the regular run without a trial: a variable of the script was written over, an EXEC called itself, and the punch of SPAREN stayed on hold, so the file with all balances waited there | Told every evening in the log, but nobody was woken | about 30 minutes later than usual: file released, 56,360 accounts compared, none different; hand-over corrected and tried with the last evening. **Rule:** a new step is tried on one evening before it goes into a month | None |
| 23 | 12 November 1976, evening | 23 Dec, 23:43 | **Pack BANK03 just below the reserve:** 145 free cylinders, wanted 145.2; an evening needs 121 | More accounts and movements every month; three generations of the accounts, two of the movements stand there | The check of the room stopped the run before anything could go wrong | about 3 minutes. The movements of the business customers (UMSGES) stand on PERMA0 now | None |
| 24 | November 1976; seen on the 30th | 24 Dec, 0:14 | **Savings totals for the general ledger lost:** five of seven card decks were gone, the ledger did not run | They waited in the reader of OS/360, and every start of OS/360 clears that reader. No. 22's trial had been without a start in between | The ledger job named the missing files | about 15 minutes. Totals punched again from the printed lists of the same runs; all 21 evenings then equal to the books. Waiting decks have a class of their own now, which the start leaves alone; tried with a start in between | None |
| 25 | 8 December 1976, evening | 24 Dec, about 0:45 | **OS/360 stood still** in the third evening of the week, like nos. 4, 12 and 20 | Not known. Seventh time since December 1975 | No message for 90 seconds; the script started the guest again by itself and went on with that evening | about 5 minutes | None |
| 26 | 31 December 1976, night | 24 Dec, 0:59 and 1:08 | **The year's end stopped twice:** the check of the room refused after the closing, and the year-end tape found its drive taken by OS/360 | (1) The check wanted the room of a closing although the closing was over. (2) The year-end run was made for a night without OS/360. The check of the tape also read the tape of the week before | Stop with a message; the taken drive was seen only after 7 minutes | about 20 minutes. Room asked for only before a closing; own drive for the year-end tape; restore check takes the month-end tape. The interest was credited once: the program refuses a closed year | None |
| 27 | 3 January 1977, evening | 24 Dec, 1:42 and 1:45 | **No room for the waiting lines** (lines kept for the next statement): the first evening run of the year stopped twice in the same step, pack WORK02 | The first evening after a quarter's end has the most lines, 396,035 this time (375,663 in October), 130 cylinders. The day's lines stood on the same pack, with a file left from the restore check. The check of the room did not know this file | The script stopped after the second equal abend, as made in June. No new balances had been written | about 15 minutes. The day's lines are on WORKA0, the restore check clears up, and the check of the room now counts the waiting lines (`room.py`) | None |
| 28 | 1 March 1977, before 7:30 | 24 Dec, 2:45 | **VM showed 29 February 1977;** the change of date stopped, the new balances were not loaded | VM fixes the length of February when it starts. It had been up since October 1976, a leap year (concluded: after the restart the date was right) | The script stopped; seen at once in the tests of the screen (66 wrong answers, all old balances) | about 7 minutes. Restarted, balances loaded, tests repeated: 95 right. `bankctl` now recognizes the false day. After every leap year VM is restarted in January | None: the branches were closed |
| 29 | 31 March 1977, night | 24 Dec, 3:22 | **OS/360 stood still** when it read the first card deck after the month's evenings (loan instalments), like nos. 4, 12, 20 and 25; eighth time since December 1975 | Not known; again while a deck was read. **The rest was my script's fault:** it sent all further jobs into the system that stood still and reported 23 ledger evenings and 43,950 accounts as different, though nothing had been compared | None; seen only when the run was over, half an hour later | about 1 hour with the backup of the night. The loan job had not begun, nothing was posted twice. Everything repeated: 0 different. `after-evenings.sh` now starts OS/360 again once, repeats only a job that had not begun, and stops otherwise (tried only without a standstill); a start no longer clears the savings' totals | None |
| 30 | 1 June 1977, morning, trial on own data sets | 24 Dec, 6:03 and 6:09 | **OS/360 stood still twice** while it read one deck with seven savings evenings (16,000 cards); ninth and tenth time | Not known. HASP still answered; the reader showed the fifth of seven jobs and the first job did not get on. Signalling the disks and the reader again (`cp ready`) did not help. Ten evenings in one deck had gone well before. Found on the way: `sub.sh` waited 20 seconds at most for the last deck and then started the jobs beside the reader | Seen after 24 seconds; both times a trial | about 10 min. `sub.sh` now waits until the last deck is read; savings decks hold one week at most. Afterwards four and three evenings without trouble. That proves nothing about the cause | None |
| 31 | 29 July 1977, evening (week from 18 July) | 24 Dec, 7:43 | **The card reader of OS/360 stood still** after the fourth of seven decks; eleventh time since December 1975 | Not known. **One explanation ruled out:** at the same moment a file of the savings arrived in the same reader, as on 31 May. In a trial about 450 files arrived while the reader worked, and it read everything. **Two faults of ours made it worse.** (1) The new wait of 1 June gave up after 200 seconds and started the jobs all the same; by then nobody put the tape on any more. (2) The first job had just made `GIRO.AUFTR1` on BANK04, in no catalogue; the clean-up looked only for files with a generation number, so two restarts ended with S804 at the same step | Message of the script; then it stopped by itself: twice the same step | about 35 minutes with the search and the trials. Now: a minute without progress counts as a standstill and no job is started; the clean-up finds plain files too; at every standstill the state of OS/360 (spool space, units, jobs, PSW) is saved in `system/work/standstill/` for the next search | None: no figure was saved before |
| 32 | 1 August 1977, 10:14 to 12:00 | 24 Dec, 9:49 to 9:51 | **Three of 30 counters took no more customers.** The program that sends the customers read the clock file at the moment it was written and found half a file | 224 of 11,060 postings due by noon were missing; made up while the clock was paused, nothing lost or posted twice | The clock file is now replaced in one step, a reader tries again, a counter that stands still is reported at once | - | - |
| 33 | 1 September 1977, opening | 24 Dec, from 11:00, **open** | **The counters did not open; five attempts** | Likely cause, not proved yet: the program needs OS/360's time to open its terminals (about 1.4 s for each) and got too little of it at 100 times speed or in the director's pause. The one attempt at normal speed stopped at the 13th terminal, which was just being switched on. The clock was to stand at 12:00; the attempts and a restart of VM moved it to 12:05. From now on the program opens only when every terminal is on, and waits while the clock is paused | The third attempt from the dump, the others by the time limit of 180 s | No posting made or lost: the journal is empty, the accounts are those of the books. 11,044 of 19,408 were due by noon | None served yet |
| 34 | 1 September 1977 | 24 Dec, 11:14 to 11:35 | **A memory dump with the counter staff's sign-on numbers was printed on DRUCK3** and could be read on the page of the bank | The dump of the counters' program, taken by the chief engineer for no. 33, went to the normal printer. It now goes to a class no printer takes, and a printout with such numbers is locked away and replaced by a note (from the next start of the machine) | The check for secrets before the commit; it never reached git | 21 minutes on the page; whether anybody opened it is not known. The numbers have not been changed yet | None known |

Notes:

- The December and January evenings ran in one go after the month's savings, so the machine's clock showed the month's end. The table gives the evening being posted.
- After today's failure VM had no warm start data and used its checkpoint. No lost print or card file was found; not every file was checked.

## Sums (production)

| Kind | Incidents | Lost, real time |
|---|---:|---:|
| VM failed | 2 | 7 min (M), of it 2 inside no. 10 |
| Pack full | 3 | 43 min (E), with the 2 min above |
| OS/360 stood still or did not start a job | 4 | 55 min (E) |
| Input missing | 1 | 14 min (E) |
| Counter load, savings procedure | 2 | 7 min (E) |
| **All** | **12** | **about 2 hours, ±15 min** |

- **No production boot failure of VM found.** The only one was on 2 May 1973, before we had our own machine.
- **Guest restarts:** 16 because of failures between 1 December and today, each about 2½ minutes: roughly 40 minutes, a third of the total. In nos. 9 and 10 at least three could not help, because nothing had been changed.
- **Waiting unnoticed** in nos. 4, 5, 7, 8, 9: about 35 minutes.

## What it would mean for the bank

- **On the machine's clock** the same minutes: an evening ends 10 to 30 minutes later, far from the midnight limit.
- **With real operators in 1976 it would be longer (E):** one to three hours for no. 4 or 7, and most of a night for nos. 5, 8 and 10, because someone must find the cause and an evening on a real 145 takes hours. The branches might then get lists and statements late, perhaps a day. The limit "a repeat finished by 5:00" could be missed at a quarter's end.
- **From June 1976 the risk changes.** Tellers will post at the screen. A failure like no. 2 in opening hours would stop every counter. The limit is 15 minutes; the restart itself fits, a late alarm does not.

## Trials and side-by-side runs (not in the sums)

| Date in the story | What | Effect |
|---|---|---|
| 2 May 1973 | VM did not start; second attempt worked. Cause unknown | ~2 min, before our own machine |
| 1 Oct 1973 | Spool space full of daily measurement files, a card deck lost, counter screen down | A quarter of an hour (monthly report). Now purged every month |
| Aug 1974 | OS/360 trial: console and timer standstills, S804, S522. Two crashes were on purpose | Trial only |
| Nov 1974 | First tests of the current accounts' evening: S0C7, S804 | Test only |
| Feb 1975 | Rehearsal: too little disk room, console full, guest hung after a compile error | Test; four empty packs taken into use |
| Apr 1975 | Side by side: waiting lines file full on 30 April (SB37); leftover sort files then blocked every start (S804); work pack formatted again | About 65 min real time (E). Month run again; paper was in charge |
| June 1975 | Run cut off by hand before the 04:15 backup, then refused evenings; test disk full in a restore test | Minutes |

The console shows "TAPE 48x BAD SENSE" 52 times since this morning, about once per tape taken off. No failed tape was found with it: noise, but it can hide a real fault.

## Program and data mistakes that touched customers (for comparison)

- **Loan instalments charged twice,** January 1974 to July 1975: 696,206.35 DM paid back on 18 August 1975 with 40,647.34 DM interest. The report says 404 customers in one place and 406 accounts in another.
- **Caught before customers saw them:** statements without the 30 June settlement (36,610 customers, 1 July 1975); statements showing only the new balance (April 1975).

## Patterns

1. **Disk room is never checked before the run.** The figures were there: BANK03 went from 209 used cylinders in December to 296 in January and 310 in February, of 404 (`sim/machine/measurements.csv`). Nobody compared them with what an evening needs.
2. **Each new file caused the next full pack:** counter movements, statement archive, catch-up files.
3. **Retries without a diagnosis.** `parallel.sh` restarts the guest whatever the cause.
4. **Cures without proof of the cause** (PRG001).
5. **Silence is not an alarm.** Standstills end by a time limit of 5 to 10 minutes or by chance.
6. **Not everything is reported.** I found the standstills of 1 and 8 December only in technical notes, and 2 January nowhere.

## Measures, by benefit

| # | Measure | Effect | Effort | State |
|---|---|---|---|---|
| 1 | Do not vary the packs offline when the guest goes down; leave them online, at least for restarts. Try it on a copy first | Removes the known trigger of both VM failures; shortens each restart | Small | **In place** since 23 December, 13:07: `mvsdown.sh` leaves them on. Not proved yet: one good shutdown says little |
| 2 | Before every evening: free room on each pack against what the job needs, plus reserve; do not start if short | Would have prevented nos. 6, 8 and 10 | Small to medium | **In place:** `system/giro/room.py`, before the month, after every week and after every restart, for six packs |
| 3 | Alarm after 60 to 90 s without progress, and at once if a script fails | Saves most of the ~35 min of waiting | Small | **In place** since no. 12: after 90 s without a message OS/360 is started again (`sub.sh`); a missing plan stops the run |
| 4 | Restart only for a standstill. For B37 or "no space": stop and report | Saves 2½ min per useless restart | Small | **Mostly in place:** after a restart the room is checked, and too little ends the run. No. 19 showed the gap: the same abend at the same step twice must end the run |
| 5 | If VM does not answer, every script stops, and one tested command restarts VM, counters and guest | Restart in about 2 min, also by an operator | Small | **In place** since the rehearsal of 15 May: `system/kasse/restart.sh`, counters open after 4½ minutes |
| 6 | Accounts and waiting lines valid only together | Would have prevented no. 8's follow-up | - | **In place** since 6 January |
| 7 | All cards read before the first job starts | No standstill of that kind found since 8 December; no. 7 was different | - | **In place;** since no. 14 all jobs of a week in one deck |
| 8 | Half-written files removed after a restart; sort disk cleared first | Would have shortened no. 5 by up to 20 min | - | **In place** |
| 9 | Temporary files get an expiry date and are deleted at month-end | Would have prevented no. 10 | Small | **Missing.** The old files were deleted by hand today |
| 10 | Read the VM dump of the next PRG001 before restarting | The real cause | Medium | **Missing** |
| 11 | Failure book: every stop with time, cause, duration, for the monthly report | Shows repeats early | Small | **In place:** this file |
| 12 | Before 1 June: a VM failure during opening hours in the rehearsal of 15 May, with the way back to paper lists | Proves the 15-minute limit | Medium | **Done** on 15 May 1976 ([paper](../papers/1976-05-21-rehearsal.md)) |

**Next: 9, 10.**

**1 April 1976, a trial wrote over a tape.** The trial of the blocks used the same work tape as the evening runs. The orders of 29 to 31 March were on it and had not
yet been given a number in the library. Nothing was lost: the orders are kept as files (`system/work/orders`, checksums right), the tape was written again from them, and the same
method gives B00138 back character for character. No downtime, no customer affected. It was against decision 63 all the same. From now on a trial has a tape of its own (`parallel.sh`, `TEST=1`).

## What I could not find out

- **Why CP fails.** No dump was read. In the current log one of about 260 vary-offline commands failed, so a few good runs prove nothing.
- **Why the job of 2 January did not start,** and the cause of the failed start in May 1973.
- **Anything only in older machine logs.** The logs kept begin on 23 December, 05:38. Before that I had the session record, the papers and git. Short stops may be missing. The service journal was not readable.
- **Whether head office staff missed the screens** in nos. 2, 3 and 11. The story says nothing.
- **Exact lost minutes in nos. 1 and 3 to 10:** worked out from card, list and logon times, ±1 to 3 minutes each.

The server's `/tmp` was 88% full; old working copies were deleted, now 64%.

**Since no. 13:** the old movements are deleted before the new balances come (`salden.exec`), and `month-end.sh` stops with a message when balances or movements do not arrive.
