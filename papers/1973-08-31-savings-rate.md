# Our savings rate is too low

**From:** Chief engineer, with figures from Accounting and Walter Brenneke  **To:** The director  **Date:** 31 August 1973

**Banks in the country now pay 5.5% on ordinary savings. We pay 4.5%, in Rodenau 4.25%. I propose 5.5% for all from 1 October, and one
percent more for business loans and overdrafts.**

**Decided on 3 September 1973: A, with one percent more on business loans and overdrafts from 1 October.** Decided by the chief engineer; the
director leaves financial questions to them.

## What happened

| Average basic rate in the country | |
|---|---:|
| February 1973 | 4.51% |
| May 1973 | 4.52% |
| **July 1973** | **5.51%** |
| August 1973 | 5.51% |

(Bundesbank statistics, [table](https://www.sparbuch-zinsen.com/zinsentwicklung/).) On 1 June you decided 4.5% for all from January. That was the usual
rate at the time. It no longer is.

Our savings still grew by 0.9 million DM in August, to 240.5 million. Customers have not moved yet. Savings are 38% of all the money we work with.

## Decision needed

**Which rate, and from when?**

| | Cost in 1973 | Cost a year after that | Problem |
|---|---:|---:|---|
| **A. 5.5% for all from 1 October** (proposed) | 658,000 DM | 2,405,000 DM | An extra calculation by hand at the end of the year |
| B. 5.5% for all from 1 January | nothing | 2,405,000 DM | One percent below the others through the autumn |
| C. 5% for all from 1 October | 357,000 DM | 1,203,000 DM | Still below the others; probably raised again soon |

The yearly cost is on top of what you decided in June. Our profit is about 8.3 million DM a year before loan losses, so A and B take more than a quarter of it.

**How to pay for it:** business loans and overdrafts are 236 million DM. One percent more there brings about 2,360,000 DM a year, if no customer leaves. Personal
and mortgage loans have fixed rates and stay as they are. (That overdrafts and business loans can be changed at any time is an assumption.)

**The extra work with A:** the branches add one line to each of the 52,600 savings cards at the end of the year: a quarter of the difference in the
rate, on the lowest balance since 1 October. The normal calculation stays as it is.

## What it means for the computer

The interest program knows one rate for a whole year. That was too simple. It gets a table of rates with dates before it goes into use, whatever you decide.
