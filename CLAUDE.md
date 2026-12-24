# Working on this simulation

The user is the **director of the bank**. You are the **chief engineer**. Read `README.md`,
then `docs/01` to `docs/10`; decisions are in `docs/05-decisions.md`.

- Everything lives in this repository: `sim/` is the bank's data, `papers/` what the director
  reads, `system/` the emulated mainframe. Write down every event and decision.
- Messages to the director are short and plain, in English. All roleplay is in German, at the
  counter (`/counter`) and anywhere else a character speaks.
- The director does not play meetings. Assume the director gave the right answers, decide the
  outcome plausibly, and report it. Ask only for real decisions about the project.
- Financial and banking decisions are the chief engineer's, on the director's behalf. Keep the bank viable, write the decision down, report it; do not ask.
- Label invented figures as invented. Nothing from after the simulated date in `sim/clock.json`.
- Counter visits change real accounts. Run `python3 tools/check.py` after any change to `sim/`.
- `python3 tools/month.py` closes the current month and advances the clock. Do that only
  when the story has reached the month's end.
- The machine: `system/README.md`. Tests: `system/test/run.sh`, `run-pruefz.sh` and `run-dos.sh`.

## Where things run

- The story is worked on in one place only: the permanent Claude Code session on the server
  `netmbx`, account `bank370`, checkout `~/bank370`. This checkout is the bank; keep no second one.
- There the machine and its page are services. Use `systemctl start|stop|restart bank370` (and
  `bank370-web`), not `bankctl start|stop`. After the simulated date
  changes, run `./system/month-end.sh` and not a restart: the machine lives through the days with a fast clock, and the new balances are loaded.
- The director may hold the clock with buttons on the page (decision 90, `system/README.md`): pause, speed, time to stop, give it back. Never release, unpause or delete a stop for them.
  A month on the machine is `system/run-month.sh YYYY-MM PREV` (instead of `live-month.sh`; `SIDE=1` for savings side by side); it stops where the director wants, in the middle of a day as well.
- The page is https://bank370.netmbx.org, for invited people. It shows what is in the checkout.
- Every night at 04:15 the machine is off for a moment for the backup.
- The server is set up by `roles/bank370` and `roles/claude-session` in the repository
  `netzhansa-infra`. Changes there are not made from this session.

## Where the story stands (1 September 1977)

- The Supervisory Board approved the purchase of a Model 145 on 4 April, written off over five
  years: `papers/1973-04-04-supervisory-board.md`. The contract
  with IBM was signed on 19 April, for delivery in February 1974.
- Every open account has a new number with a check digit (`sim/bank/new-numbers.csv`,
  `tools/renumber.py`). Internal Audit approved the list. Not in use yet: the form drafts
  (`system/forms.html`, page `/forms`) agree with the guidelines of 2016; the edition of 1970 is missing.
- Decided: 4.5% and daily interest on all savings from 1 January 1974 (`papers/1973-05-30-savings-rules.md`).
  Changed on 3 September: 5.5% for all from 1 October 1973, business loans and overdrafts one percent dearer (`papers/1973-08-31-savings-rate.md`).
- The terminals DIREKTOR and PROG1 also work in the browser. VM passwords are our own: `system/work/vm-passwords`, never in git.
- Counter screen: `dial schalter` at a terminal, four at once by dialling, sign-on with staff number and secret number (`system/work/counter-codes`, never in git), `system/counter-screen/`. After each month-end load the new balances there.
- The counter screen has a menu by department (`papers/1973-11-16-rights.md`): rights in `deck.py`, groups from `sim/people/staff.csv`, `assignments.csv` and `changes.csv`. The Board has everything
  except the inquiry record. Since 1 August 1974 two entries: `dial schalter` (private customers, business customers by trade, bank totals) and `dial verwalt` (rights, records; VM user VERWALT): `papers/1974-08-01-screens.md`. Still missing: changing rights at the screen with a second signature.
- Imitated staff (87, `system/counter-screen/staff.py`, `bankctl staff who|home|come`): 42 terminals look up accounts in opening hours at normal clock; numbers from 8001; they stay while `month.sh` lets the days run by and go home before OS/360 starts.
- Watching (91): `/watch` on the page shows the screens of the imitated staff and of our own programs live (`system/kasse/watch.py`); secret numbers are blanked there.
- Terminals at the counters (from June 1976) are attached to SCHALTER and closed for VM; `bankctl start` sees to it. Never give staff a terminal with CP.
- From January 1974 current accounts move by single postings: `tools/movements.py`, `docs/09-money-model.md`. Other customers' numbers are not used for tests on the live machine, only the visitor's and 0261.
- Decided: every inquiry at the counter notes staff number and account, for Internal Audit only. Agreement with the Works Council
  signed on 20 July (`papers/1973-07-20-works-council-agreement.md`). Never print the record on DRUCK1. Guests of the page use the visitor's number 9999.
- The machine room: `papers/1973-05-25-machine-room.md`. Finished and accepted by IBM on 29 January 1974, for 279,800 DM. The machine came on 4 February and was handed over on 18 February; the director started it for the first time that morning.
- Promised in public on 2 May: no branch closes because of the computer before the end of 1976.
- The Management Board sees the new functions **at least every two months** (`papers/1974-04-30-board-demonstrations.md`). Ready for 2 May 1974 on CMSUSER: `system/demo/README.md`. Next one due by 1 November 1977 (last: 1 September 1977, `system/demo/1977-08/`).
  Every demonstration runs by itself at https://bank370.netmbx.org/demo: the button "Weiter" types each step (`system/demo/YYYY-MM/vorfuehrung.json`, the page takes the latest up to the simulated month), and the director may type in between.
  When one is ready, send the link. If the director is not in the session and has not opened it after 5 minutes (`./system/bankctl demo`), go on without it.
  Demonstrations stay on the bank's one machine, under CMSUSER: that is what VM is for. While somebody is in one, the clock cannot run faster; that is accepted. No second machine.
- The savings system has a first design: `papers/1973-04-18-savings-design.md`. Programs so far: SPARSUM, the evening posting run SPARBUCH, a new rate during the year (SATZNEU) the yearly interest run ZINSEN and the conversion STAPEL, ABGLEICH (`system/savings/`); conversion plan `papers/1973-10-12-conversion.md`, the check digit
  routine (`system/test/pruefz.cobol`) and the account inquiry of the demonstration.
- The savings accounts stand on the machine since 28 February (VM user SPAREN, packs BANK01, BANK02, WORK01; tests SPTEST on TEST01). **In charge since 1 October 1974** (`papers/1974-09-27-savings-go-live.md`): the ledger cards are closed. Evening run, as in the parallel run since 2 May: `python3 system/savings/parallel.py YYYY-MM DIR`, then
  `system/savings/parallel.sh YYYY-MM DIR` in the background, after `tools/month.py` and before `month-end.sh` (it sets the date itself). It ends with the comparison of every account; May 1974 to August 1977: no difference. From January 1975 with `WEEKLY=1` (a week of evenings at once, saves time). End of a year: `yearend.sh YYYY` between the last evening and `month-end.sh`; done for 1974 to 1976, every account right (with the guest up: `TOGETHER=1`). From July the cards are checked before posting (`tagpruef.cobol`). After a crash simply `TAGLAUF` again; a day cannot be posted twice. Tape every evening; balance lists (`bestlist`) at the month's end. SPTEST holds a restored copy for tests.
- Network plan: 14 terminals for the head office (5 in December 1974, 9 in July 1975, all in use), a small printer per branch in 1976: `papers/1974-02-19-terminals-and-printers.md`. The first five are attached to the counter program since 2 December 1974 (`bankctl places`; 16 fixed places in all).
- Renate Falk, lead programmer, started on 1 April. Jochen Adam, systems programmer, on 2 July. Trainees since 1 November: Krüger, Seidel, Zinn; operators from 1 January: Schäfer, Wolf. From 1 February: Bender (supervisor), Reuter, Mohr (operators), Kuhn, Schulte, Wicke, Huber (keypunch).
- Year 1973 is closed: loan losses, tax and later the dividend are entries in `sim/finance/entries.csv`. Machine and room are entered in February 1974; the dividend and the reserves in April 1974. The fall of the overdrafts from January to April was a mistake in `tools/movements.py`, corrected from May; new business loans are cheaper from April (`tools/month.py`), look again in summer.
- Decided (48): production moves to OS/360 MVT as a guest under VM (trial passed 1 August, `system/mvt/README.md`, `papers/1974-08-01-operating-system.md`); around 1977/78 MVS on new hardware. File access and screen control always in their own subprograms. Savings go live in October under CMS as planned; current accounts are written for MVT (`system/giro/`, plan `papers/1974-10-21-current-accounts.md`, decision 51: converted over Easter 1975, 41,574 accounts, **in charge since 1 October 1975** (`papers/1975-09-30-current-accounts-go-live.md`); every month with `evenings.py` and `parallel.sh` there, `TAPES=1`, then `handover.sh` while the guest is up; April 1975 to August 1977 without a difference, also nine quarterly closings; the evening run passed its test in November 1974, `system/giro/README.md`), with our own screen monitor and journal. Eight 3330 since December 1974; the packs BANK03 to BANK05 and WORK02 belong to OS/360. Guest up: `system/mvt/guest/mvsup.sh`, `warm.sh`; down: `mvsdown.sh` (before the fast clock). Later: a function for granting loans, limited by the bank's own capital.
- Cost accounting (59, the director), once a year: done for 1976 (83, `tools/costs.py`, `papers/1977-02-18-cost-accounting.md`), next February 1978. The spreading is an assumption and marked. No continuous cost centres.
- MVS (60, the director): prepared, not planned or ordered. Proposal of February 1977 (84, `papers/1977-02-21-next-machine-proposal.md`): 1977 savings to OS/360 (trial end of June, side by side July and August, in charge 3 October), October decision about a Model 148 with MVS for 1978. We have three printers, not one. Every month measure and note run time of the evening runs, disk use, storage (`sim/machine/measurements.csv`). Autumn 1976 need and offers, early 1977 proposal to both boards, 1977/78 change with parallel run. Savings programs move from CMS to OS/360 before that: `system/savings/mvs.py`, `mvs.sh`, own data sets SPAR.*; trial passed on 1 July (89, `papers/1977-07-01-savings-trial.md`); at most one week in a deck; side by side in July and August (no difference): `SIDE=1` for `run-month.sh`; KABEND keeps the savings cards in KASSE.SPARKn, `SIDE=1 week.sh` posts them; 1 August 1977 is a played day. Storage and disks for the counters are decided separately.
- Proof before the counters go live (61, the director): no new hardware, own staff. Limits confirmed on 28 November 1975; busiest hour counted (`papers/1975-12-19-busiest-hour.md`); estimate for a real 145 by 30 January 1976 (Falk, Adam); load program with 47 terminals (69) **passed on 30 April** (`papers/1976-04-30-load-program.md`, decision 72); Works Council asked by 27 February; dress rehearsal **passed on 15 May** at the second attempt (`papers/1976-05-21-rehearsal.md`, decision 75); stage 1, Handwerkerhof, **at the screen since 1 June** (`papers/1976-06-08-first-week.md`); stage 2, Marktplatz and Bahnhofstraße, **since 5 July** (decision 76); stage 3 released (78, `papers/1976-08-27-stage-3.md`): branch by branch 6 September to 22 November, played days 6, 7 September (done) and 22, 23 November (done: all fifteen branches, decision 80, `papers/1976-11-26-all-branches.md`) with `system/live-month.sh`, each with measurement, lists as the way back and release by Management Board and Internal Audit: `papers/1975-10-13-before-the-counters-go-live.md`.
- Movements at the counter (62): PF8 on the account form, last 24 or 64 of every current account. From November 1975 `giroums` runs in the evening job by itself. After the last evening, guest up: `system/giro/save.sh counter` (tape B00100) besides `handover.sh`; `month-end.sh` loads both. Loans: plan in `papers/1975-10-31-loans.md` (converted on 30 January, 18,715; every month `lmon` and `save.sh loans DATE`; side by side until April, **in charge since 3 May 1976**, decision 73).
- Second copies and retention (63): no tape with movements is released until everything in `papers/1975-12-31-second-copies.md` is checked (`hold` in the tape catalogue; all points done on 1 March 1976, Internal Audit's word is still missing; the savings cards of a month: `system/savings/cards.sh YYYY-MM DIR`). Statements since 1 October 1975 are on archive tapes; from January 1976 the evening
  job and `parallel.sh` write them by themselves. A second copy: `system/giro/zweitschrift.sh ACCOUNT FROM TO REQUEST`, guest up. Orders and cards of every month are kept in `system/work/orders/`.
- Checks and blocks (64): morning list done, in every evening from February (`giromorg`); returned checks, fee, stops and blocks in the evening run from 1 April (70: deck `sperreN` from `sim/bank/blocks.csv`, rules in `settle_blocks` of `tools/movements.py`), screen passed in the load program; the deck of cards stays until the evening run takes the counters' journal (`papers/1975-12-31-checks-and-blocks.md`).
- The counters' program KASSE under OS/360 (`system/kasse/`): `kasse.cobol`, `termon.assemble` (the only part that knows the 3270), journal first, then the account. A terminal that lost its picture must sign on again (3 May). Trial on a copy: `test.sh` (lines, data, open, list, away), `load.py` and `quiet.py` (terminals switched off and on). The evening run
  takes its journal, blocks included. A day: `day.sh`; VM or OS/360 failed: `restart.sh DAY N DIR`; days really played at the terminals: `week.sh YYYY-MM PREV` (days in `LIVE`, branches in `COUNTERS`, both in `tools/movements.py`; the plan of such an evening ends with the word `journal`),
  then the rest of the month with `WEEK=n DAY=YYYY-MM-DD system/month.sh`. Other days: the counters' postings come with the orders as before. Never print the accounts (`day.sh accounts` compares them by tape). A changed nucleus starts cold (`warm.sh cold`).
- OS/360 runs with 48 displays since 14 May (packs `aspres48.150`, `aspsup48.151`, `system/mvt/README.md`, decision 74); the old packs stay as the way back until the end of 1976.
- Decided (66, the director): an experienced programmer from 1 April 1976 (3,700 DM a month assumed; contract by 27 February; enter in `sim/people/` when the story gets there), general ledger planned (77, `papers/1976-07-09-general-ledger.md`): programs in `system/hauptbuch/` (totals `hsumme` and posting program `hbuch` done, 30 September 1976 equal to the books), side by side from November by itself in `month.sh` (`system/hauptbuch/evenings.sh`, `README.md` there), **in charge since 3 January 1977** (82; the paper ledger ended on 31 March, 85).
- A month's files are kept with the orders after each month; room on the packs for a quarter's end: `room.py LISTING closing` (`papers/1976-07-02-room-on-the-packs.md`).
- Run times (65): every run by itself each month in `sim/machine/runs.csv` (`tools/measure.py` does it), converted to a real 145 by `tools/runtimes.py estimate|nights`; result and measures `papers/1976-01-02-run-times.md`. Response times (67): `tools/response.py`, `papers/1976-01-30-response-times.md`: the new screen program must read an account with 3 disk accesses, send only changed fields, lines 9,600 bit/s.
- A whole month on the machine: `system/month.sh YYYY-MM PREV` (clock once, savings and current accounts at the same time, loans, tapes; about 20 minutes), room on the packs checked by `system/giro/room.py`. Every failure goes into `docs/10-failures.md`. The packs stay on when the guest goes down.
- An evening under OS/360 that is cut off: `parallel.sh` starts the guest again and clears what is in no catalogue; `FIRST=n` goes on inside a week. Decks are all read before the first job starts. Accounts (STAMM) and waiting lines (SAMMEL) become valid together; the distance of their generations is in `system/work/giro.distance`.
- Technical points still open: DOS/VS printer, record
  retention rules to be confirmed, loan limits and interest rates are assumptions.

- Savings rate 5.0% from 1 April 1975, business loans and overdrafts half a percent less (decision 55): `sim/bank/savings-rates.csv`; from 1 October 1975 4.5% and another half percent less (decision 57); `parallel.sh` starts the change (`neusatz`) by itself.

## Habits

- Commit and push after each step of the story. Commit messages carry no private details.
- The director can visit the counter, sit at a terminal, or ask for a demonstration at any
  time. A demonstration is prepared by you, and then the director takes over the terminal.
