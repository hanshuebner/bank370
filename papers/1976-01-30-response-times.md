# How long does a teller wait on a real Model 145?

**From:** Renate Falk, Jochen Adam, chief engineer  **To:** Management Board, Internal Audit  **Date:** 2 February 1976 (due 30 January)

*Second part of the estimate of decision 61. **M** measured, **C** calculated, **A** assumed. A calculation, not a measurement on a real machine: nobody has our programs on one.*

**The counters can keep the limits, but not with the program we have today. It reads the disk 30 times for one inquiry; on a real disk that alone takes half a second to more than a second, and in the busiest hour a queue forms. The new screen program must do three things
differently, and all three are cheap now: find an account with three disk accesses, send only what changes on the screen, and use faster lines.**

## The limits

Nine of ten inquiries within 3 seconds, nine of ten postings within 5, none longer than 15 (confirmed 28 November).

## Result, for the busiest hour of the worst day (1.14 transactions a second)

Seconds, lowest to highest estimate.

| | Inquiry, 9 of 10 | Posting, 9 of 10 | Longest | Limit kept? |
|---|---:|---:|---:|---|
| Program as today, line 4,800 bits a second | 5.3 - queue without end | 6.1 - queue without end | - | **No** |
| New program, whole screen every time, 2,400 | 10.4 - queue without end | 10.3 - queue without end | - | **No** |
| the same, 4,800 | 2.9 - 11.8 | 3.0 - 13.3 | 35 | Only at the low value |
| New program, only changed fields, 4,800 | 1.2 - 4.0 | 1.3 - 5.1 | 11 | Nearly: inquiries a second too slow at the high value |
| **New program, only changed fields, 9,600** | **0.7 - 2.9** | **0.9 - 4.1** | **9** | **Yes** |

- **How busy,** last line: branch line 11-27%, processor 19-62%, disk 5-13%.
- **Twice the load** (2 a second): the low value holds, at the high value the processor is full. We had wanted to calculate with 3 a second for safety. The machine does not have that at the high value.

## Where the figures come from

- **M:** 981 inquiries at the counter program on 2 February, all answers right. Each needs 30 disk accesses and 2.0 to 3.1 thousandths of a second of our emulated machine, VM included. That is 60,000 to 135,000 instructions; more than half of it goes into the disk accesses, not into the
  answer (C).
- **C:** disk and processor as in the [paper on run times](1976-01-02-run-times.md); the customers from the [busiest hour](1975-12-19-busiest-hour.md), three branches on a line as in the network plan. Marktplatz has no line, it is in the building.
- **A:** length of a full screen 700 to 1,200 characters, of the changed fields 250 to 450; a tenth to half a second until the line has asked a terminal and turned round; what a posting needs. Programs: `tools/response.py`.

## What follows

| What | Responsible | By |
|---|---|---|
| New screen program: index of the accounts in storage, one read for the account; form stays on the screen, only fields are sent | Falk | with the load program, 15 March |
| Lines of 9,600 bits a second asked for; if the post office has only 4,800, two branches on a line instead of three | Adam | 27 February |
| Load program counts characters and disk accesses for each transaction: at most 450 and 3 for an inquiry, 6 for a posting | Falk | 15 March |
| Stage 1 in June: the first real answer times with one branch on the line | Hassel | June |
| Nothing else runs beside the counters in the busiest hour: no compiling, no lists | Bender | 1 June |

**For MVS:** at the counters the processor is what runs out next, not the disks. It is measured from June.
