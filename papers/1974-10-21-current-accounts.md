# Current accounts: how they get onto the machine

*Added on 3 February 1975: 31 March 1975 is Easter Monday. The conversion takes the four free days from the evening of 27 March; the first evening side by side is 1 April.*

**From:** Chief engineer, Renate Falk, Jochen Adam  **To:** Management Board  **Date:** 21 October 1974

*Counts come from our books of January to September 1974. Working speeds, prices and dates marked (e) are our estimates; there is no quotation yet.*

**We convert on 31 March 1975, right after the quarterly closing, run side by side with the paper from April to September and go live on 1 October 1975. The slips are read by a machine, not punched.**

## The size of it

| | Savings | Current accounts |
|---|---:|---:|
| Accounts | 53,800 | 40,900 |
| Postings on an average day | 2,100 | 30,000 |
| Busiest day | 2,700 | 80,000 |
| Keypunch operators needed at 1,400 cards a day | 2 | 21, on the busiest day 57 |

Punching is therefore out of the question.

## How the postings come in

| Way | What | Share (e) |
|---|---|---:|
| Coding line, read by a document reader | Checks and transfers. The clerk only types the amount and, if it is missing, the account number | 60% |
| Tape | Wages, pensions and direct debits from firms and authorities that have a computer | 25% |
| From our own files | Standing orders, instalments, charges | 10% |
| Punched cards | What the reader refuses, corrections | 5% |

The IBM 1270 reads 500 to 750 slips a minute: 40 to 60 minutes for an average day, under three hours for the busiest.

**Decided:** one reader and six coding machines, rented, from April 1975, about 14,000 DM a month together (e). The order is placed when IBM's quotation is there and is not above 18,000 DM.
New checks and transfer forms with the coding line and the new account numbers are printed from January.

## Why 31 March and not 31 December

At the end of a quarter interest and charges are settled and every balance starts anew. We take over the balance, the limit and the kind of account, and no old postings. In January the yearly interest run of the savings needs everybody.

## The programs, under OS/360

| Program | What |
|---|---|
| Day's posting | Old balances and the sorted postings give new balances, statements and the list of what cannot be paid. The old file stays; after a crash the run starts again |
| Standing orders | Makes postings from our own file |
| Quarterly closing | Interest and charges, day by day; the paper bank counts by months, so the results will differ. That is settled before July |
| Statement | One for every account that moved, sorted by branch for collection or post |
| File with keys | Built every night from the new balances. The inquiry at the screen reads it; from June 1976 the counters post into it, with a journal |

Access to files and to screens stays in subprograms of its own.

## Dates

| When | What |
|---|---|
| November - December 1974 | Day's posting and statement, tested with the postings of a real month |
| December 1974 | Four disk drives, terminals for the head office |
| January - March 1975 | Closing, standing orders; codes on new forms; limits checked by the branches |
| 31 March 1975 | Conversion |
| April - September 1975 | Side by side with the paper |
| 1 October 1975 | Go live, if every account agrees |

## Risks

- **The reader comes late.** Then April starts with one branch and punched cards.
- **Month's end:** 80,000 postings on one evening. It must be tested with a real one before April.
- **Bookkeeping double:** for six months everything is posted twice. Two temporary helpers are planned for that.
