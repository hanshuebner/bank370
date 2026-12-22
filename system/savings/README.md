# Savings system

So far one program: SPARSUM reads every savings account from a 3330 disk, checks the check digit and
adds up the balances by branch.

**Run at the end of May 1973 on a copy of the machine** with the 3330 packs of 1974 switched on, data of
30 April: 52,300 accounts, 236.999.989,59 DM, no wrong check digit. All 15 branches agree with the books.
Reading and adding took 1.25 seconds of CPU time.

To repeat it on a machine started with `bankctl start --all`:

1. `python3 system/savings/deck.py > DECK` writes the deck; the totals to expect appear on the screen.
2. Log on as `cmsuser`. On the console: `/cp attach 153 to cmsuser as 200`.
3. `format 200 b`, answer `yes`, then the label `SPAR01`. This erases the pack.
4. `./system/bankctl read DECK CMSUSER`, then `readcard *`.
5. `copyfile sparkto daten a = = b`, `erase sparkto daten a`, `cobol sparsum`.
6. `global txtlib cob360r`, `filedef sysout terminal`,
   `filedef sparkto disk sparkto daten b1 (recfm f lrecl 80 block 80`.
7. `load sparsum (clear nomap`, `start`.

## SPARBUCH, the evening posting run

Old balances and the day's sorted postings give new balances, the postings list and the control totals. Refused: wrong check digit, no open
savings account, bad amount or kind, more than the balance, and more than 2,000 DM without notice.
The limit starts again 30 interest days after the first withdrawal. SPARBUCH also carries a running interest figure for
every account, so the yearly run needs no old postings: each posting adds or takes away amount times days to the end of the year (months of 30 days).

**Tested in June 1973** with an invented evening: 1,193 deposits, 772 withdrawals, 26 planted mistakes. All totals agree with the
calculation in `posting_deck.py`. Run it again on CMSUSER with `buchen`; to load it, `posting_deck.py > DECK`, `bankctl read DECK CMSUSER`,
`readcard *`, `cobol sparbuch`.

## ZINSEN, the yearly interest run

Interest = figure x 4.5 / 36,000, rounded to the pfennig. It credits the interest, opens the new year and writes one line per account and totals per branch.
Money paid in earns from the next day, money taken out until the day before.

**Tested in July 1973** with a trial year: 52,500 accounts, balances of 30 June, five evenings with 7,500 invented postings, 708 of them refused.
Interest 10.767.863,26 DM. All 52,500 accounts agree with `interest_deck.py`, which counts day by day. CPU time for everything: 9.5 seconds.

To repeat: `interest_deck.py > DECK`, `bankctl read DECK CMSUSER`, `readcard *`, `cobol sparbuch`, `cobol zinsen`, `jahr`.

Not covered yet: accounts opened or closed during the year, notice periods, interest entered in the savings book, one posting per account and day in the test.
