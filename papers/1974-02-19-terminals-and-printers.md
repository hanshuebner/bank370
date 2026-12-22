# Terminals for the head office, printers for the branches

**From:** the chief engineer  **To:** Management Board  **Date:** 19 February 1974

*Rents are my estimates, not IBM's offer.*

**The network plan had two gaps. It showed no terminals for the departments in the building at Marktplatz, where about 150 people do the bookkeeping, lending and foreign business, and no printers in
the branches. Both are now in the plan.**

## Head office

| From | Who | Terminals | Printer |
|---|---|---:|---|
| 2 December 1974 | Accounting 2, savings ledger 1, Internal Audit 1, Management Board 1 | 5 | Accounting |
| 1 July 1975 | Lending 3, foreign department 2, payments 2, secretary to the Board 1, personnel 1 | 9 | Lending, foreign department |

The first five come after the savings cutover in October, when there is something on the machine they can use every day. The programmers' terminals and the director's are there already.
A second cluster controller in the machine room serves them over cable in the building.

They show the bank's menu and nothing else, like those at the counters: no way into VM.

## Branches

Every branch gets one small printer (IBM 3284, about 40 characters a second) beside its two terminals, installed on the same day.

- **For:** receipts, a statement on request, an answer the customer can take home.
- **Not for:** the statements of all customers. Those stay on the fast printers in the machine room and go out by post or messenger.
- **Not for savings books:** the 3284 cannot print into a book. IBM announced a system for banks in August 1973 (the 3600) that has a printer for savings books. We look at it in 1975, before the
  branch terminals are ordered. Until then the teller writes in the book by hand, as today.

## Cost

About 5,000 DM a month for the head office from July 1975, and 8,000 DM for the fifteen branch printers from the end of 1976.

## What has to be done first

- Our counter program serves four terminals. It needs places for all of them, the first nine by December.
- It cannot print on such a printer yet, and the printers are only drawn on the system page, not emulated.
