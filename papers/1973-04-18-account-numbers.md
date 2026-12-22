# New account numbers

**From:** Chief engineer and Renate Falk  **To:** The director  **Date:** 18 April 1973

**We propose eight digits: a running number of seven and a check digit. The number says nothing
about the bank, the branch or the kind of account.**

## Why

109,444 accounts exist today, in three numbering systems, and 37,700 of them shared their number
with another account in January. Every number will be printed on checks and transfer forms, so we can change it only once.

## The choice

| | A. Plain number (proposed) | B. Customer number plus kind of account |
|---|---|---|
| Example | 1000000-3 | 104711-6-01 |
| Customer with three accounts | Three unrelated numbers | One number, three endings |
| Needs a clean customer file first | No | **Yes**; we do not know which customers are at two banks |
| Two customer records turn out to be one person | Nothing changes | New account numbers a second time |
| Customer moves to another branch | Nothing changes | Nothing changes |

B is more convenient at the counter. But it would wait for the customer file, and mistakes in
that file would end up on customers' checks. With A, the computer finds a customer's accounts by name.

## The check digit

We tried two methods on one number for each of the 109,444 accounts, with typing errors in
8,000 of them:

| Errors found | Modulus 10 | Modulus 11 (proposed) |
|---|---:|---:|
| One digit wrong | 100% | 100% |
| Two neighbouring digits swapped | 97% | 100% |
| Two digits swapped over a third | 0% | 100% |

Modulus 11, weights 2 to 8 from the right. One number in eleven has no valid check digit and is
skipped. That still leaves about eight million numbers.

## How it would go

1. A list of old and new numbers for every account, checked by Internal Audit.
2. New forms with the [coding line](../docs/08-machine-readable-forms.md) are ordered.
3. Savings books get the new number when next presented, not before the summer holidays.
4. The old number stays searchable for good.

**Decided on 18 April: A.** All 109,444 open accounts have their new number in
`sim/bank/new-numbers.csv`, the oldest account first. Internal Audit checks the list next.
