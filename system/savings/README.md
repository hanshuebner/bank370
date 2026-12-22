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
The limit counts withdrawals since the file began; resetting it after 30 days is still to be written.

**Tested in June 1973** with an invented evening: 1,193 deposits, 772 withdrawals, 26 planted mistakes. All totals agree with the
calculation in `posting_deck.py`. Run it again on CMSUSER with `buchen`; to load it, `posting_deck.py > DECK`, `bankctl read DECK CMSUSER`,
`readcard *`, `cobol sparbuch`.
