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

### Cards

Account 8, kind 1, amount 9, voucher 6, date 6 (TTMMJJ); for a new account also branch 2 and customer 6.

| Kind | Meaning |
|---|---|
| `E`, `A` | Deposit, withdrawal |
| `N` | New account with first deposit |
| `V` | Early withdrawal beyond notice and 2,000 DM: a quarter of the rate for 90 days is taken off the interest (assumption) |
| `K` | Notice for an amount; due after 90 interest days; one at a time |
| `L` | Close the account: balance and interest up to the day before are paid. The amount on the card is ignored |
| `S`, `R` | Take back a wrong deposit or withdrawal. The card carries day and amount of the wrong posting, so the interest is right again |

A withdrawal uses a due notice first; the rest counts towards the 2,000 DM.

## ZINSEN, the yearly interest run

Interest = figure / 36,000, rounded to the pfennig, never below zero. The figure is amount times rate times days. It credits the interest, drops closed accounts, opens the new year and writes one line
per account and totals per branch. Money paid in earns from the next day, money taken out until the day before.

**Tested in August 1973**, still with one rate of 4.5%, with a trial year: 52,600 accounts, balances of 31 July, seven evenings with all kinds of invented postings, 4,609 of them refused, 360
new and 572 closed accounts. Interest at the year's end 10.809.930,12 DM, at closing 12.372,70 DM. **Every single account agrees** with `interest_deck.py`,
which adds up movements and counts day by day. CPU time for the year: about 23 seconds.

To repeat: `interest_deck.py > DECK`, `bankctl read DECK CMSUSER`, `readcard *`, `cobol sparbuch`, `cobol zinsen`, `jahr`.

## A real month of the bank

`tools/daily.py` splits the paper bank's totals of a month into single postings per business day; `month_deck.py YYYY-MM > DECK` makes the cards; `monat` posts
them evening by evening.

**October 1973, run in November 1973 on a copy:** 52,800 accounts, 46,580 postings, 23 evenings. Total 242.413.454,37 DM, and **all 53,010 accounts equal the paper books**.
CPU time 66 seconds for the month, about 3 for an evening. Interest paid out at closing is not in the paper books and is left out of the comparison.

## TAGLISTE, the daily list for the branches

After the posting run, `tagliste` sorts the postings list by branch and prints it on DRUCK2, each branch on its own pages with its totals. Refused cards without a branch come on a page of their own, `UNKLAR, NICHT GEBUCHT`.
**Run on 30 April 1974:** 2,045 items on 46 pages, 225.728,49 DM in and 222.114,67 DM out, equal to the posting run.

## The parallel run, since 2 May 1974

`parallel.py YYYY-MM DIR` makes the cards of every evening, with invented punching mistakes and their correction the next evening; `parallel.sh YYYY-MM DIR` posts them on the bank's machine at 18:00 of each day with `taglauf`,
prints the branch lists, writes a tape every Friday, and compares every account after the last evening. Records: `sim/bank/parallel/`.

**May 1974:** 21 evenings, 43,131 cards, 42 mistakes. All 53,710 accounts equal the books of 31 May, 259.733.049,88 DM.

**TAGPRUEF, from July:** the cards come in packs by branch behind a head card with number and totals of the vouchers. The program compares before anything is posted and says what is wrong: check digit, card missing, card twice, digits of an amount
swapped (the difference can be divided by 9). Tested with the cards of 6 May: all four mistakes found. `pruefen`, then `taglauf`.

## In charge since 1 October 1974

- **Restart:** after posting, `taglauf` renames the day's cards `TAG DATEN` to `LETZTER DATEN`; without `TAG` nothing is posted, so no day can be posted twice. TAGPRUEF also refuses cards that are not dated after the last posted ones.
  After a crash enter `taglauf` again: it starts from the beginning or finishes the renaming. Tested on SPTEST with `force` during posting and with every half-done renaming.
  A first version compared the two files with CMS `COMPARE`; that types every different card on the terminal and cost a minute on 1 October.
- **BESTLIST** (`bestlist`): balance list per branch, three accounts per line, on DRUCK2 after the last evening of a month. It replaces the ledger cards.
- `parallel.sh` stays the evening run. From October it writes a tape every evening. Its comparison with the books at the month's end is a check of the simulation, not of the bank: the bank has no second books any more.

## Conversion: from the ledger cards into the machine

1. **STAPEL** reads the punched cards in batches of 200. Each batch has a head card with number of cards and the total added up by hand at the branch. A batch with
   any mistake goes back whole.
2. The good cards are sorted by account (CMS `SORT`; needs `cp define storage 12m`, then `ipl cms`).
3. **ABGLEICH** compares them with the list of all open accounts: missing, twice, unknown, wrong branch or customer. The rest becomes the file for SPARBUCH.

**Rehearsed in October 1973** with 52,800 accounts, 271 batches and 40 planted mistakes: 25 batches sent back, the other 15 mistakes found in the second run, every
branch total right. CPU time 20 seconds. To repeat: `conversion_deck.py > DECK`, read it on CMSUSER, `cobol stapel`, `cobol abgleich`, `uebern`.

**Done on the bank's machine on 28 February 1974** under the user SPAREN: 53,100 accounts, 255.424.647,71 DM, all 15 branches equal the books of 31 December 1973. The accounts are in `SPARALT DATEN` on SPAREN's 191.
`directory.py` made the users; `profile.exec` is SPAREN's; the deck was `conversion_deck.py 1973-12 clean`, and without `clean` the one with the mistakes.

**January 1974, on the bank's machine in March:** `month_deck.py 1974-01 postings FILE > DECK` (only the evenings, FILE gets the balances to expect), `readcard *`, `cobol sparbuch`, `monat`. 45,951 postings, 22 evenings, no refusal, all 53,310
accounts equal the books, 256.320.203,56 DM. To compare, punch `SPARALT DATEN` and empty `STANZER1.punched` afterwards.

**February to April 1974, on the bank's machine in April:** all accounts equal the books: 257.090.542,97, 257.992.416,45 and 258.840.062,82 DM. The machine refused four withdrawals in February: more than 2,000 DM within 30 days, counted together with January.
They were posted again as kind `V`. `tools/daily.py` looks back over the month's end from March on.

What it cannot find: an amount that is wrong on the ledger card itself and in the hand total too.

## SATZNEU, a new rate in the middle of a year

`ZINSSATZ DATEN` holds the rates of the year, one card each: day, month, rate (`01010550` = 5.50% from 1 January). SATZNEU takes a card with the
new rate, recalculates every account and adds the card to the table. It must run after the last postings before that day and before the first ones after it.

**Tested in September 1973:** the trial year with 5.5%, 6% from 1 April and 5.25% from 1 October, balances of 31 August. All 52,470 open and 590 closed accounts agree,
interest 13.711.530,68 DM. The test found a flaw in the rule: money paid in and fetched on the same day cost a day's interest. Now nobody pays interest on savings.

**On the real accounts** `neusatz TTMMJJ` runs it: it reads the card from `AENDER DATEN`, can be started again after a crash, refuses a rate that is already in and cards that are waiting. `parallel.sh` starts it by itself
before the first evening of the month, when `sim/bank/savings-rates.csv` has a rate from its first day. `interest_check.py` takes the rates from the same file. `taglauf` refuses to work while `neusatz` or `jahrzins` is unfinished.

Tested on SPTEST in March 1975: stopped at five points and started again, always the same result; refused the second time and without the table of old rates.

Also open: whether a correction card fits an earlier posting is not checked; when a notice lapses; corrections for the year before; whether the interest in advance is right
(a quarter of the rate, 90 days); taking back an early withdrawal; entry in the savings book.

## The end of the year

`yearend.sh YYYY`, after the last evening run of December and before `month-end.sh`. It starts `jahrzins JJ` on SPAREN, compares interest and balance of every account and writes a tape for ten years.

- `jahrzins` runs ZINSEN and then only renames: `SPARVOR DATEN` is the state before the interest, `ZSATZ74 DATEN` the rates of the closed year. After a crash enter the same command again. It refuses a year that is closed, waiting cards and an unfinished evening run.
  Tested on SPTEST in December 1974: forced off in mid-run, stopped at two points between the renames.
- **31 December 1974:** 54,050 accounts, 14.301.996,18 DM interest, new total 280.204.614,68 DM. Every account equals `interest_check.py`, which counts day by day from all postings.
- `tools/month.py` takes the interest for its books from the same calculation (until 1973 it was worked out by hand, from the balances of the months).

**From January 1975** `WEEKLY=1 parallel.sh ...` posts the evenings of a week one after another on the last one and writes one tape a week. That saves the simulation's time; every card is still posted and every account compared.

## Under OS/360 (decision 84, side by side with CMS)

`mvs.py` makes the decks, `mvs.sh` runs them with the guest up (`tape`, `job`, `week`; usage at the top of both files). The programs are the same sources as under CMS. Accounts `SPAR.STAMM`, posted cards `SPAR.GEBUCHT`, both with three generations, library `SPAR.LOAD`, on pack PERMA0.

- One job per evening (`STAGn`): check, sort, post, GILT, totals for the ledger, lists. The programs write plain files; only step GILT (`spargilt.cobol`) makes accounts and posted cards new generations, both in one step and only if everything before ended with code 0. OS/360 catalogues a new generation at once, even with `PASS`: found on 1 June with a pretended difference (`sueb test`).
- An evening that is posted is refused by TAGPRUEF. A run that was cut off is simply started again from the first evening that is missing; the first two steps clear what it left behind. At most one week in one deck (failures, no. 30).
- `mvs.sh tape SPARALT`, then `mvs.sh job svgl`: every account against SPAREN.
- **2 May 1977:** evening of 29 April: 57,290 accounts equal; second time refused.
- **1 June 1977:** all 20 evenings of May: every total and all 57,500 accounts equal. OS/360 thrown out in the fourth evening of a run: three evenings were valid, the rest was repeated.
- **1 July 1977, trial passed** ([paper](../../papers/1977-07-01-savings-trial.md)): `ssatz`, `szins`, `sbest`, the counters' journal and the tape. `mvs_expect.py` works out every record of a new rate or of the interest without the COBOL programs and writes them as a tape for `svgl` (`TAPE=NAME`). After a trial `smarke` removes its marks, or the real run would be refused; then `slad` brings the accounts back.
- After a day at the terminals: the counters' cards in a data set, last argument of `stag` (`sjour` makes one for a trial). KABEND still sends them to SPAREN's reader; that has to change before October.
- Tape: `system/giro/save.sh savings DATE` (accounts and rates).
- **ZINSEN was changed on 30 June 1977** (days older than a year stay as they are, three digits). User SPAREN still has the old program: compile it there if CMS were to do the interest of 1977 after all.
