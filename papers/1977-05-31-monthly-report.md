# Report for May 1977

**From:** Chief engineer  **To:** The director  **Date:** 1 June 1977

**May is right on every account. The savings programs have posted the whole month under OS/360 as well, with the same result on every account. All 44 terminals of branches and head office can now make inquiries.**

## On the machine

| | Savings | Current accounts | Loans |
|---|---:|---:|---:|
| Evenings | 20 | 20 | one run |
| Cards, orders or instalments, the counters' postings included | 43,711 | 638,793 | 20,784 |
| Accounts compared at the end | 57,060 | 45,942 | 20,784 |
| Different | none | none | none |

- **General ledger:** 20 evenings and 25 accounts equal the books.
- Movements for the counter: 38,680 private and 5,468 business accounts, none different.
- Loans: 7.01 million DM instalments, 471 new, 313.2 million DM at the end.
- Not paid: 4,592 items for lack of cover, 1,089 on blocked accounts, 212 with a blocked receiver, 15 stopped checks. 933 paid after a decision, 373 checks returned.

## Savings under OS/360

| Test on separate files | Result |
|---|---|
| All 20 evenings of May | every total equal; 57,500 accounts equal, closed ones included |
| A pretended difference in the posting program | first try: the wrong accounts became valid. Corrected; now nothing becomes valid |
| OS/360 stopped hard in the fourth evening of a run | three evenings valid, the others repeated, result right |

**OS/360 stood still twice** during these trials, while it read seven evenings in one deck. The cause is still not known ([failures](../docs/10-failures.md), no. 30). From now on one week at most goes in one deck.

**Still to do before June ends:** yearly interest, a new rate, balance lists, tapes, a day played at the terminals.

## Terminals

The program for inquiries had places for 16 fixed terminals, the bank has 44. It now serves all of them.

## Money

| | 29 April | 31 May |
|---|---:|---:|
| Current accounts (million DM) | 167.2 | 170.8 |
| Savings (million DM) | 331.7 | 332.5 |
| Term deposits (million DM) | 140.8 | 141.1 |
| Total assets (million DM) | 786.1 | 791.5 |
| Result of the year before loan losses and tax (million DM) | 2.4 | 3.0 |

## Next: June

The rest of the savings trial, the quarterly closing on 30 June, and before it new places for the files on the packs. Demonstration for the Management Board by 1 July.
