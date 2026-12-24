# Demonstrations

The Management Board sees the new functions at least every two months: [plan](../../papers/1974-04-30-board-demonstrations.md).

## With one button

**https://bank370.netmbx.org/demo** opens the terminal DIREKTOR with a panel above it. Each click on **Weiter** types the next step, and the panel explains it in German. You can type yourself at any time; the next click finds the
step that fits the screen. **Von vorn** starts again.

Each demonstration has its own directory, `YYYY-MM`; the page shows the latest one up to the simulated month. The steps are in its `vorfuehrung.json`: `sagt` is the text, `vor` what must be on the last line of the screen (then `|` and the corner), `tippe` what is typed, `bis` what to wait for. The player is `system/vorfuehrung.js`.
The server puts in the password of CMSUSER; the browser never gets it. So everybody who is invited to the page can use CMSUSER through the demonstration, a user without rights over the bank's accounts.
`./system/bankctl demo` says when it was opened last.

## 2 May 1974: an evening of the savings department

By hand it goes like this.

All savings accounts as they stood before the evening of 30 April 1974, that evening's 2,045 cards, three planted mistakes and your own cards. It is a copy on CMSUSER; the real accounts under SPAREN are not touched. You can repeat it as often as you like.

Log on as in the table further down (`logon cmsuser`, password, Enter), then:

| Type | What happens |
|---|---|
| `karte` | The program asks for account, `e` (deposit) or `a` (withdrawal), and the amount in whole DM |
| `10000089`, `e`, `500` | A deposit; the account has 1.468,81 DM |
| `10000089`, `a`, `5000` | More than the account has |
| `10000098`, `e`, `50` | Two digits swapped |
| `ende` | The cards are ready. Nothing has been checked yet, as with punched cards |
| `abend` | The posting run for all accounts: the refused cards, the totals, then your own postings with the new balance |
| `listen` | The lists for the 15 branches go to DRUCK2: [print history](https://bank370.netmbx.org/prints) |
| `cp logoff` | You leave |

Without your cards the new total is 258.840.062,82 DM, as in the books. With `karte` you begin a new set of cards each time. The first time, CMS may say `not found` about a work file; that is all right.

Afterwards the counter screen: type `dial schalter` at a free terminal and sign on with your own staff number. The menu shows what the Board may do.

To prepare it: `python3 system/demo/1974-05/abend_deck.py > DECK`, `./system/bankctl read DECK CMSUSER`, then `readcard *`, `cobol karte`, `cobol meine`, `cobol sparbuch`, `cobol tagliste`.
What an account took out earlier in the month is not in this copy, and interest counts only from that evening.

## 2 July 1974: checking the cards before posting

What two months of parallel run have found, then the 2,089 cards of 27 June as they were punched. Commands: `type ergebnis bericht`, `karten`, `pruefen` (five packs go back), `richtig`, `pruefen`, `abend`. With `karte` you can slip in a card of
your own; `pruefen` finds it in the pack of Eschenhain.

To prepare it: `parallel.py 1974-06 DIR check`, `python3 system/demo/1974-07/deck.py 1974-06-27 DIR > DECK`, read it on CMSUSER, `cobol karte`, `cobol sparbuch`, `cobol tagpruef`.

## 2 September 1974: rehearsal of the yearly interest run

Result of the rehearsal on SPAREN, the run itself for 53,650 accounts, then single accounts. Commands: `type probe bericht`, `zinslauf`, `zinsfrag` (try `10000003` and `10449671`, end with `ende`).

To prepare it: `python3 system/demo/1974-09/deck.py > DECK`, read it on CMSUSER, `cobol zinsen`, `cobol zinsfrag`. The rehearsal on the real accounts: `zinsprob` on SPAREN (writes only to disk C), punch ZINSLIST, `interest_check.py YYYY-MM FILE`.

# An evening of the savings accounts, 1 November 1974 (`1974-11/`)

A copy of all accounts, the punched cards of 30 October with their mistakes, the corrected cards, a crash in mid-run, the restart, the same day a second time, one account before and after.
Commands: `probe`, `karten 1`, `karten 2`, `panne`, `taglauf` (twice), `kontfrag` (try `10354026`, end with `ende`).

To prepare it: `python3 system/demo/1974-11/deck.py DIR > DECK` (DIR from `parallel.py 1974-10 DIR`), read it on CMSUSER, `cobol sparbuch`, `cobol tagpruef`, `cobol kontfrag`. Mount the daily tape of 29 October,
`tape load * * a`, rename `SPARALT` to `SPARBASE` and `LETZTER` to `LETZBASE`, then `probe`.

# Account inquiry, since May 1973

The program KONTO prints a list of 100 real accounts and then answers questions about them
at the terminal. Balances are those of the last month-end. It is a demonstration, not part of the savings system.

It is ready on the user ID CMSUSER. `system/month-end.sh` loads it after every month. To prepare it by hand:

```
python3 system/demo/deck.py > /tmp/demo.deck
./system/bankctl read /tmp/demo.deck CMSUSER
```

then at a terminal, logged on as `cmsuser`: `readcard *`, `cobol konto`.

## 1 July 1977: what does a savings rate cost? (`1977-06/`)

`zinsfrag`, then a rate (`5,00`) or two (`4,50 5,00`: the second for balances from 10,000 DM, on the whole balance). It shows balances and a year's interest today and new, by size, and the difference; `fil` shows the same by branch.
It works with totals only, reckons with unchanged balances and changes nothing. To prepare it: `python3 system/demo/1977-06/deck.py 1977-06 > DECK`, read it on CMSUSER, `cobol zinsfrag`. The deck stops if its total differs from the books.

## At the terminal

In the browser: https://bank370.netmbx.org/terminal/DIREKTOR. On the server: `./system/bankctl terminal DIREKTOR`.

| Type | What happens |
|---|---|
| Enter, with nothing typed | The VM/370 picture goes away; the corner says `CP READ` |
| `logon cmsuser`, then the password | `LOGON AT ...` appears; the corner says `VM READ` |
| Enter, with nothing typed | A welcome text, then `Ready;` |
| `auskunft` | The list goes to DRUCK1, and the program asks for an account number |
| `10000089` | A savings account at Mühlenstraße |
| `10000098` | Two digits swapped: the check digit catches it |
| `10762221` | A current account in Rodenau |
| `ende` | The program stops |
| `cp logoff` | You leave |

Anything typed while the picture is still there is lost. An empty screen with `CP READ`, or the answer
`restart`, means that you are not logged on yet: type the logon again.

When the corner says `MORE...`, press Clear (Esc in the browser, Ctrl-C in c3270). More numbers are on the list:
[Print history](https://bank370.netmbx.org/prints), DRUCK1, latest job.

# The interest of 1974 and the first statements, 2 January 1975 (`1975-01/`)

A copy of all savings accounts of 31 December before the interest, the year-end run, the same run a second time (refused), single accounts, two statements from the test of the current accounts.
Commands: `type jahr bericht`, `anfang`, `jahrzins 74` (twice), `zinsfrag` (try `10000003` and `10354026`, end with `ende`), `type auszug muster`.
To prepare it: `python3 system/demo/1975-01/deck.py > DECK`, read it on CMSUSER, `cobol zinsen`, `cobol zinsfrag`.

# The closing of a quarter for the current accounts, 3 March 1975 (`1975-03/`)

The fourth quarter of 1974 by hand and by machine, the closing for the 3,957 accounts of Bahnhofstraße with the programs written for OS/360, single settlements.
Commands: `type quartal bericht`, `quartal`, `abfrag` (try `10341684` and `10835806`, end with `ende`).
To prepare it: `python3 system/demo/1975-03/deck.py > DECK`, read it on CMSUSER, `cobol girodat`, `giroabsl`, `quartlad`, `abfrag`.

# The statements of the current accounts, 2 May 1975 (`1975-05/`)

The first month of the current accounts side by side with the paper, and statements of the evening of 18 April as OS/360 printed them (job `qdruck`): business customers every day with a movement, private customers once a month.
Commands: `type april bericht`, `auszug` (the numbers are in `vorfuehrung.json`; end with `ende`), `cp logoff`.
To prepare it: `extract.py LISTING > auszuege.txt`, `python3 system/demo/1975-05/deck.py > DECK`, read it on CMSUSER, `cobol abfrag`.

# The first quarterly closing on the machine, 1 July 1975 (`1975-07/`)

Totals of the second quarter beside the first one by hand, and single settlements of 30 June as OS/360 printed them (job `qabr`).
Commands: `type quartal bericht`, `abrech` (try `10019200`, `10000607`, `10015515`; end with `ende`), `cp logoff`.
To prepare it: `extract.py LISTING > auszuege.txt`, `python3 system/demo/1975-07/deck.py > DECK`, read it on CMSUSER, `cobol abfrag`.

# The first programs for the loans, 1 September 1975 (`1975-09/`)

All loans of one branch: loaded, the instalments of August, inquiry for one loan; before that the instalments charged twice. The programs are those of `system/darlehen/`, run under CMS.
To prepare it: `python3 system/demo/1975-09/deck.py > DECK` (needs the closed month August), read it on CMSUSER, `cobol darlneu`, `cobol darlrate`, `cobol darlausk`, `cobol girodat`.

# The last movements at the counter, 1 November 1975 (`1975-11/`)

At the counter's own screen, not under CMSUSER: `dial schalter`, visitor's number, account `10461817` (private) and `10019200` (business), PF8 for the movements. Nothing to prepare besides the month-end.
New in `vorfuehrung.json`: `taste` names a key instead of Enter, and a pattern beginning with `~` is looked for on the whole screen.

# The year in figures and the busiest hour, 1 January 1976 (`1976-01/`)

`deck.py COUNT` makes two reports for CMSUSER from the books (`JAHR BERICHT`, `STUNDE BERICHT`; COUNT is the output of `tools/peak.py`); read them in with `readcard *`. The demonstration shows both, logs off and goes to the counter's screen: account `10019200`, PF8, the quarterly closing.

# Returned checks, blocks and the counters' new program, 1 May 1976 (`1976-05/`)

`deck.py [LOADTEST]` makes two reports for CMSUSER: what was not paid in April (`SPERREN BERICHT`, from `sim/bank/unpaid.csv`) and the result of the load program (`KASSE BERICHT`, a text of at most 79 columns). Read them in with `readcard *`. Then the counter's screen as before.

# The first week at the counters, 1 July 1976 (`1976-07/`)

`deck.py WORK` makes two texts for CMSUSER: the first four days at Handwerkerhof (`WOCHE BERICHT`, from the work files of `system/kasse/week.sh`) and one screen of the counters' program with an unknown customer (`KASSE BILD`). Read them in with `readcard *`. Then the counter's screen as before: account `10019200` with the settlement of the second quarter.

# The beginning of the general ledger, 1 September 1976 (`1976-09/`)

`deck.py LISTING` makes two reports for CMSUSER from the listing of job `hsum` (`system/hauptbuch/`): the totals of the three ledgers (`HAUPTBU BERICHT`) and by branch (`STELLEN BERICHT`). Read them in with `readcard *`, then the counter's screen as before.

# What does a posting cost? 1 March 1977 (`1977-02/`)

The cost accounting of 1976 as a COBOL program. `kosten stellen` shows the branches, `kosten arten` the kinds of account; it asks for the interest rate inside the bank (`500` = 5.00%, `000` ends).
To prepare it: `python3 system/demo/1977-02/deck.py > DECK`, read it on CMSUSER, `cobol kosten`.

# The general ledger on the screen, 1 May 1977 (`1977-04/`)

An inquiry into the general ledger of April as OS/360 printed it: `hkonto`, then `akt`, `pas`, `erg` or the number of an account (its last 14 evenings), `end` ends.
To prepare it: `python3 system/demo/1977-04/deck.py LISTING > DECK` (LISTING of job `hwoche`), read it on CMSUSER, `cobol hkonto`.

## 1 September 1977: a day at the counters (`1977-08/`)

What the counters paid in and out on 1 August, by branch: current accounts, savings, or both. `kasstag` reads totals only, no account and no name.
To prepare it: `python3 system/demo/1977-08/deck.py DAY-DIRECTORY GIRO-FILE SAVINGS-FILE > DECK`, read it on CMSUSER, `cobol kasstag`. The deck stops if its sums differ from the books.
