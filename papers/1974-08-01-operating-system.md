# An operating system for production: result of the trial

1 August 1974. From: EDV. For: the director.

**Recommendation:** production moves to OS/360 MVT, as a guest under VM. VM and CMS stay for development, tests and demonstrations.
**Decided** by the director the same day.

## Why
CMS is made for one person at a terminal. It has no locks between users, no files with keys and no job control. A bank needs all three.

## What we tried
All of it ran beside the counters, on our one machine, under its own user ID.

| Test | Result |
|---|---|
| Start under VM | works, about 20 seconds |
| Our savings posting program, only the block length changed | 53,610 accounts, 1,962 postings, 26 cards refused: equal to the pfennig |
| Files with keys (ISAM) | 40,782 current accounts, read and changed one by one |
| Program error in the middle of a transfer | 57.88 DM missing; the next run took the half transfer back and went on with order 1500; every account right |
| Machine off in the middle of a transfer | 23.70 DM missing; after the start the system asked by itself whether to repeat the job; every account right |
| Printer | lists come out as before |
| Screen | inquiry works, also while a job posts to the same file |

The transfers are invented; the balances are those of 31 July.

## What it does not have
- No finished program for screens with transactions. We write our own monitor, with a journal as in the trial.
- The dates of the system are wrong by 40 years until we change one place in it.
- It needs packs of its own: at least three 3330. We have four in all; with the three planned for December it fits only narrowly. Two more drives are therefore planned for December.
- The inquiry in the trial serves one screen. Several screens, locks for accounts and a lost line are still to be written.

## How we go on
1. Savings go live in October under CMS, as planned. They move later, when the new system has run for some months.
2. Current accounts, from January 1975, are written for the new system from the start.
3. Access to files and to screens goes into subprograms of its own. When the system changes, only these change.
4. The new system is version 1. Around 1977/78 we look at a larger machine and the successor of this system. Our Model 145 is written off by early 1979; whoever changes earlier has to plan for the rest of its book value.
