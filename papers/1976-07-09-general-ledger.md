# The general ledger on the machine

**From:** Falk, chief engineer  **To:** Management Board, Accounting, Internal Audit  **Date:** 9 July 1976

*Dates are intentions; Internal Audit decides about the last step.*

**From January 1977 the machine should make the bank's daily balance sheet. The three large ledgers are already on it: current accounts, savings, loans. What is missing is the rest, about thirty accounts that Accounting keeps by hand, and one place where everything comes together.**

## What it does

1. Every evening each ledger hands over its totals: old balance, money in, money out, new balance, by branch.
2. Accounting enters its own vouchers on cards: cash, Bundesbank, other banks, securities, term deposits, premises, costs and income. Each voucher has two sides, and a card without its other side is refused.
3. The program posts the ledger accounts and prints one page: the balance sheet of the evening, and every place where the two sides are not equal.
4. At the month's end: result, and the figures for the Bundesbank's monthly return.

## Rules

| Rule | Why |
|---|---|
| Totals come only from the evening runs, never typed | A typed total can hide a mistake |
| Money between ledgers goes through a clearing account that must be zero every evening | Shows at once when a run has left something out, as on 1 June the counters' journal |
| A closed day is never changed; a correction is a new voucher | Internal Audit |
| Two signatures for vouchers above 100,000 DM *(assumed)* | As on paper |

## When

| When | What |
|---|---|
| August 1976 | List of ledger accounts with Accounting; totals of the three ledgers on a file |
| September, October | Posting program, balance sheet, cards of Accounting |
| 1 November to 31 December | Side by side with the paper, every evening |
| 3 January 1977 | In charge, if two months are without a difference and Internal Audit signs |

The counters go first. If stage 3 in September needs the same people, the ledger waits by a month. The cost accounting (decision 59) follows after the ledger, early 1977.
