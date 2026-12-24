# Report for July 1977

**From:** Chief engineer  **To:** The director  **Date:** 1 August 1977

**July is right on every account. The savings were posted under both systems for a whole month for the first time, with the same result. OS/360 stood still once; two faults of ours made it take longer than necessary, and both are corrected.**

## On the machine

| | Savings | Current accounts | Loans |
|---|---:|---:|---:|
| Evenings | 21 | 21 | one run |
| Cards, orders or instalments, the counters' postings included | 46,286 | 646,785 | 20,762 |
| Accounts compared at the end | 57,260 | 46,278 | 20,762 |
| Different | none | none | none |

- **Savings a second time under OS/360:** 21 evenings, every total equal; 57,920 accounts equal, closed ones included.
- **General ledger:** 21 evenings and 25 accounts equal the books.
- Movements for the counter: 38,860 private and 5,486 business accounts, none different.
- Loans: 6.92 million DM instalments, 471 new, 314.7 million DM at the end.
- Not paid: 5,810 items for lack of cover, 1,232 on blocked accounts, 221 with a blocked receiver, 15 stopped checks. 1,288 paid after a decision, 358 checks returned.

## What went wrong

**OS/360 stood still** on the evening of 29 July while it read a deck, the eleventh time since December 1975. Then our own script started jobs although the deck was only partly read, and a half-written file stopped two restarts. No figure was lost ([failures](../docs/10-failures.md), no. 31).

The cause is still not known. One explanation is ruled out by a trial: files that arrive in the reader at the same moment do no harm. From now on the state of the system is saved at every standstill.

**For October this matters:** when OS/360 is in charge of the savings too, a standstill stops both evening runs. The way back is the same as now: start again and go on with the first evening that is missing.

## Money

| | 30 June | 29 July |
|---|---:|---:|
| Current accounts (million DM) | 171.2 | 168.9 |
| Savings (million DM) | 333.3 | 334.2 |
| Term deposits (million DM) | 142.0 | 142.3 |
| Total assets (million DM) | 794.3 | 793.8 |
| Result of the year before loan losses and tax (million DM) | 3.7 | 4.3 |

## People

Ilse Wicke, bookkeeper, leaves on 30 September. The post is not filled again.

## Next: August

1 August is played at the terminals of all fifteen branches: the counters' savings postings go straight to the savings programs under OS/360 for the first time. Next demonstration for the Management Board by 1 September.
