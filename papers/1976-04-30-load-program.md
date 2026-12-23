# The load program: the counters' program has passed

**From:** Renate Falk, Jochen Adam, chief engineer  **To:** Management Board, Internal Audit  **Date:** 30 April 1976

*Second step of decision 61. All figures are measured on our emulated machine. It is faster than a real Model 145, so its times say nothing about waiting at the counter; for that the [calculation of January](1976-01-30-response-times.md) stands.*

**47 imitated terminals worked at the new program at the same time. Not one pfennig was wrong, also after a stop of the machine at full load. The rehearsal on 15 May can take place. One thing is not ready: the evening run does not yet take over what the counters post. Without that no branch starts.**

## What was tried

All on a copy: 98,511 accounts, 424,439,678.83 DM. Staff numbers and customers' wishes are invented.

| Limit or question of October | Result |
|---|---|
| Every balance right at the end | **Yes.** 6,259 postings in the largest run, calculated a second time: no difference |
| 47 terminals, more than four times the busiest hour (5.3 inquiries and postings a second) | **Yes,** no error |
| 47 terminals as fast as they can (about 190 a second, the start of the program included) | **Yes,** no error. The terminals with the highest addresses then wait longest, up to 7.6 seconds. In normal business there is no queue |
| Two terminals at one account | **Yes.** A third of all transactions went to the same twelve accounts. The program takes one key after the other, nobody can get in between |
| A line breaks in a posting | **Yes.** 12 breaks. The posting is there completely or not at all, and after the next sign-on the screen shows the last posting of this place |
| The machine stops at full load | **Yes,** twice. OS/360 was back after 77 seconds, the counters 7 seconds (8 terminals) or half a minute (47) later. All confirmed postings were there. Limit: 15 minutes |
| The pack with the accounts is lost | **Yes.** Balances of the morning loaded, everything else made again from the journal: 4,877 entries, no difference |
| Stopped checks and blocked accounts, also entered at the same moment | **Yes.** No payment after a block. A block needs a second person of Lending, Internal Audit or the Board |
| Inquiry: 3 disk accesses and 450 characters at most | 2 accesses; about 60 characters for an answer on average, 184 at most |
| Posting: 6 disk accesses at most | 3 |

## What we found and changed

- **A terminal that is switched off stopped all others.** OS/360 asks the operator at the opening and waits. The start now answers by itself, and the terminal can join later.
- **The program did not end** when many terminals were connected. Cured.
- **OS/360 knew only 16 terminals.** A copy of the system now knows 48. The evenings still use the old one; the change comes before the rehearsal, after a trial evening.
- **A break in the line did not always sign the teller off.** Whoever switched the terminal on again within five minutes found the old sign-on.
  *Added on 3 May: cured in the program, on the director's word.* A terminal that was off or lost its picture asks for a new sign-on, whatever key is pressed first; the clear key signs off too. Tried 39 times on idle terminals (every key, three forms, also with an account number typed first) and 50 times in the middle of a posting: a new sign-on every time, 8,915 postings, no difference (`system/kasse/quiet.py`, `load.py`). While the terminal keeps its picture, the five minutes still apply, so PF3 before leaving the counter stays a rule.

## What is missing before 1 June

| What | Responsible | By |
|---|---|---|
| The evening run takes the journal of the day: current accounts and savings | Falk, Sandner | 12 May |
| Savings balances reach OS/360 every morning (they are still kept under CMS) | Adam | 12 May |
| Room for the journal: 30,000 lines now, a full day of all branches needs up to 90,000 (assumed) | Adam | 12 May |
| The blocks of the evening run come from the screen and no longer from cards | Falk | 12 May |
| Rehearsal, with a failure of VM as well | Hassel | 15 May |

If the evening run does not take the journal by 12 May, the rehearsal moves to 29 May and stage 1 to July. The limits do not change.

*Added on 21 May: all of this is done. Results: [dress rehearsal](1976-05-21-rehearsal.md).*
