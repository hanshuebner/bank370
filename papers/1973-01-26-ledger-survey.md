# Survey of the three ledgers

**From:** Chief engineer  **To:** Steering committee  **Date:** 26 January 1973

**Result: the three sets of books cannot be put on a computer as they are. We need
one new account number for every account and a clean customer file first.**

## Account numbers

| Former bank | Numbering | Problem |
|---|---|---|
| Ebeling & Cie. | Five digits, restarting at 10001 in each ledger | The same number is used in up to seven ledgers |
| Gewerbebank | Five digits, one series for all ledgers | Overlaps with Ebeling |
| Rodenauer Bank | Office, stroke, five digits (4/01234) | Fits neither of the others |

11,000 numbers are in use more than once, affecting 37,700 of our 108,300 accounts.

## Customers

We hold 74,000 customer records. Some customers were with two or all three banks,
but names are spelled differently (Müller, Mueller), addresses are outdated, and 586
private customers have no birth date on file. How many customers are shared is unknown.

## Volume in January

| Area | Postings |
|---|---:|
| Private current accounts | 271,845 |
| Business current accounts | 303,966 |
| Savings | 43,887 |

Over 22 working days that is about 26,200 current-account postings a day. The 5,000
business accounts cause more than half of them.

## Recommendations

1. Give every account a new number with a check digit, the same scheme for all
   products, before anything is converted.
2. Build one customer file and find the shared customers. This is a good first
   program: useful, and harmless if it is wrong.
3. Ask the largest business customers about machine-readable input early. They are
   the key to the data entry problem.
