# Savings programs under OS/360: the trial is passed

**From:** Chief engineer  **To:** The director, Management Board  **Date:** 1 July 1977

**Everything the trial had to show by the end of June has been shown. From today the savings are posted twice every month, under CMS as before and under OS/360. CMS stays in charge until 3 October.**

| Point | Result |
|---|---|
| A whole month | all 20 evenings of May, every account equal (1 June) |
| A run cut off in the middle | the evenings that were done stay valid, the rest is repeated (1 June) |
| A new rate during the year (test: 4% from 1 July) | all 57,710 records equal an independent calculation; refused the second time |
| The year's interest (test, on that state) | 14,103,243.91 DM; all 57,050 records equal the independent calculation; refused the second time |
| Balance lists for the branches | 57,050 balances, none different |
| Savings postings from the counters' journal | evening of 30 June with 428 of its 2,164 postings from a stand-in journal: every account equal. A journal of the day before is refused |
| Tape | accounts and rates written, read back and compared |

All tests ran on separate files. No customer's account was touched, and the test rate is not a decision about our rate.

"Independent" means: worked out a second time from the rules, by a program that shares nothing with ours.

## An error found: the date of the last withdrawal

- **What:** for each savings account the program keeps the day of the last withdrawal, in three digits. The yearly run takes 360 off. In the fourth year a digit is lost, and an old withdrawal looks as if it were a few days old.
- **Effect:** from January 1978 a few customers who take out more than 2,000 DM could have been charged interest for early withdrawal by mistake.
- **Nobody is affected.** The first withdrawals on the machine are from May 1974; January 1978 would have been the first time.
- **Corrected** in the interest program, tested above. It runs for the first time at the end of this year.

## Not shown yet

- A real day at the terminals with OS/360 posting the savings. The journal of the test was made from cards. One played day belongs to July or August.
- The branches' lists every evening for a whole month.
