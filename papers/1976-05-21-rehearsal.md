# The dress rehearsal: passed at the second attempt, the first branch may start

**From:** the chief engineer, Hassel (Operations)  **To:** Management Board, Internal Audit, Works Council  **Date:** 21 May 1976

*Measured on our emulated machine; it is faster than a real Model 145. Staff numbers and customers' wishes of the trial are invented. The people's part of the day is told, not measured.*

**On Saturday, 15 May, the counters worked for a day on a copy of the accounts, with everything that can go wrong. One fault was found that would have cost customers money. It was put right the same day and the day was repeated without a difference. Management Board and Internal Audit released the first branch, Handwerkerhof, for 1 June.**

## What was still missing on 30 April

| What | Result |
|---|---|
| The evening run takes the journal of the day | **Done.** Current accounts and savings, every branch with its totals |
| Savings balances reach the counters every morning | **Done.** 98,511 accounts, seconds of work; it refuses to start with accounts of the wrong evening |
| Room for the journal | **Done.** 90,000 lines. Never tried full: the largest day so far had 10,396 |
| Blocks come from the screen | **Done.** Entered at the counter, they hold in the same evening's run |
| OS/360 with 48 displays | **In use** since 14 May, after a trial evening. The old packs stay as the way back until the end of the year |

## Three days on copies

| | 1st day | 2nd day | Rehearsal |
|---|---:|---:|---:|
| Terminals | 8 | 47 | 20 |
| Lines in the journal | 10,396 | 8,110 | 1,144 |
| Postings | 3,453 | 2,871 | 402 |
| Orders in the evening, counters included | 24,117 | 24,289 | 23,762 |
| Current accounts compared afterwards / different | 43,758 / 0 | 43,758 / 0 | 43,758 / 0 |
| Savings accounts compared / different | 55,650 / 0 | 55,650 / 0 | 55,650 / 0 |
| Blocks compared / different | 190 / 0 | 201 / 0 | 207 / 0 |

## The fault

- Ten stolen checks were stopped. One of them turned up again and was released. **The program released all ten.** The next stolen check was paid.
- The load program of April could not find this: its second calculation followed the same wrong rule. The staff's case found it.
- Now only the check that is named is released, in the counters' program and in the evening run. The rehearsal was repeated from the morning on: 25 steps with theft, attachment, death, a check without cover and a bankruptcy, all right.

## VM fails

- VM was stopped twice while 16 terminals were posting. Of 837 confirmed postings none was lost, none doubled.
- One command brings everything back: `system/kasse/restart.sh`. The first time it gave up too early and was corrected.

| After | |
|---|---|
| 49 seconds | VM |
| 3 minutes | OS/360 |
| 3½ minutes | lines |
| **4½ minutes** | **counters open again** (limit: 15) |

- Every terminal that is switched off at the opening costs four seconds.
- While VM starts, the terminals at the counters stay closed to it. Before, they were open for a moment.

## Release

| Condition | Who | By |
|---|---|---|
| The savings programs with the counters' journal are put on the disk of the real accounts | Sandner, Falk | 31 May |
| All trial data is erased; blocks of the real evening | Adam | 31 May |
| Printed balance list every morning, as before | Bender | every day |
| Every evening the counters' totals are compared with the cash in the drawer | Office manager | every day |
| Every day of the first week is calculated a second time | Falk | 1 to 4 June |

Signed by the Management Board and by Amsel for Internal Audit on 21 May. For stage 2 on 5 July both sign again.

Overtime for the Saturday: about 5,300 DM, as planned.
