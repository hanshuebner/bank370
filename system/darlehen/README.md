# The loans under OS/360

About 17,500 personal, business and mortgage loans. In preparation since August 1975; on the machine by May 1976.

| Program | What it does |
|---|---|
| `darlneu` | New loans into the master file, changes of the paying account; repaid loans leave the file. The conversion is the same run with an empty file |
| `darlrate` | The instalments of a month: every loan gets smaller, and an order for the evening run of the current accounts is written. A month cannot be run twice |
| `darlpruf` | Compares every loan with the books: balance, instalment, paying account |
| `darlausk` | Inquiry for one loan (so far under CMS, for demonstrations) |

- The file is read and written only by `giro/girodat.cobol`, like the current accounts. The record is `darlkto.copy`, 120 characters. It names exactly one current account for the instalment.
- `loans.py YYYY-MM DIR [conv]` writes cards and expected results from the books; `jobs.py` makes the decks: `lueb` (compile), `lkonv` (conversion), `lmon` (a month).
- Rule for the paying account: the customer's oldest current account of the right kind, private or business. Without one, the customer pays at the counter.
- Until July 1975 the bookkeeping charged every current account of a borrower. The money went back in August (decision 58, `sim/bank/refunds.csv`).
