# Proposal to the Supervisory Board: a computer for the bank

**From:** Management Board  **Prepared by:** Chief engineer  **Date:** 30 March 1973, revised 2 April
**Meeting:** 4 April 1973

*Prices from IBM and the computing centre are invented for the simulation.*

## Proposal

The bank purchases an IBM System/370 Model 145 with the VM/370 control program, for
delivery in February 1974, and builds its own programs.

## Why now

Three banks still keep three sets of books. 37,700 accounts share their number with
another account, and colleagues cannot read each other's ledger cards. The first joint
quarterly closing took three evenings of overtime. We must unify the books in any case,
and doing it once, on a computer, is better than doing it twice.

## The choices

| | Own machine, purchased | Own machine, rented | Outside computing centre |
|---|---:|---:|---:|
| Offer | 3,590,000 DM, maintenance 9,000 a month | 78,000 DM a month | 0.11 DM per posting |
| Yearly cost including staff, average of five years | 1,698,000 | 1,664,000 | 958,000 |
| One-time cost | Machine room 280,000 | Machine room 280,000 | Conversion 250,000 |
| Results | Same day | Same day | Next day by courier |
| Own products and programs | Yes | Yes | No |

**The outside centre is about 740,000 DM a year cheaper.** We recommend our own machine
all the same, for three reasons: we decide what is built and when, results are ready the
same day, and we can later sell services to local firms. The third is a hope and not a plan.

## Purchase or rental

Over five years, which is also the write-off period:

| DM | Purchase | Rental |
|---|---:|---:|
| Rent | | 4,680,000 |
| Price | 3,590,000 | |
| Maintenance | 540,000 | |
| Interest, 8% on the falling balance | 718,000 | |
| **Total** | **4,848,000** | **4,680,000** |

**We recommend purchase.** It costs 168,000 DM more over the five years if the machine is
then worth nothing. If it sells for about 5% of its price, the two are equal. We expect
more than that, but have no quotation. We do not claim a saving.

**We can afford it.** The price is about 9% of our capital and reserves of 42 million DM,
and less than 3% of our cash and bank balances.

**The risk is outgrowing the machine.** The branches are to be connected from 1976. If we
then needed a larger model after two and a half years, this one would still stand in the
books at about 1.8 million DM, and we would lose whatever the sale did not bring. A rented
machine would simply go back. Before signing we will therefore ask IBM in writing how far
this machine can be extended, and what it would allow for it in exchange for a larger one.

## Effect on profit

Profit before tax falls from about 6.0 to 4.3 million DM in an average year at full size.
The first year is about 115,000 DM worse than the average, because interest is highest then.
The dividend is not at risk in a normal year.

## What has been tested

- A COBOL program for savings interest was compiled and run under VM/370. Its total for
  1,000 accounts, 207,607.40 DM, agrees with an independent calculation.
- The DOS/VS operating system starts inside VM and runs a job. Its printer is not working yet.
- We found no COBOL compiler for DOS. We therefore plan to run the bank's production in a
  separate virtual machine under CMS, and not under DOS as first intended.

## Main risks

VM/370 is new and our systems programmer must still learn it. 26,000 postings a day must
be keyed unless large customers deliver them in machine-readable form. If the savings
system is late, interest for 1974 will be calculated by hand.
