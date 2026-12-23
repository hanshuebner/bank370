# Framework and draft plan

Follows the decisions in [05-decisions.md](05-decisions.md).

## How simulated time works

- The simulation has one current date. It only moves forward. The pace
  varies: months in quiet times, single days around cutovers and incidents. The chief
  engineer proposes each step and the director can change it.
- Each step ends with a report to the director: what happened, money spent,
  problems and decisions needed.
- Program work is real. A program counts as finished in the simulation only when
  it really compiles and runs on the emulated machine.
- People, prices, breakdowns and customer behaviour are simulated. Random events
  come from a recorded seed, so a period can be replayed.
- Setbacks are real: staff quit, machines fail, estimates turn out wrong.
- Nobody in the simulation knows the future. Products appear on their historical dates.

## What is recorded

Everything lives in this repository as text. Proposed layout, created as needed:

| Path | Contents |
|---|---|
| `sim/clock.json` | Current simulated date and random seed |
| `sim/journal/` | Append-only log of events and decisions, one file per month |
| `sim/people/` | Staff: role, salary, skill, hire and leave dates |
| `sim/finance/` | Project budget, bank general ledger |
| `sim/bank/` | Customers, accounts and their movements |
| `sim/world/` | What is true but the bank does not know, such as which records are the same person |
| `tools/` | The programs that run the simulation (modern) |
| `papers/` | Memos, minutes, contracts, specifications, forms |
| `system/` | Program source, job decks, VM directory, build and start scripts |
| `runs/` | Listings and control totals from real runs on the machine |

Rules:

- The journal is never rewritten. Corrections are new entries.
- Before cutover, `sim/bank/` is the bank's official record. After cutover, the
  files on the mainframe are, and they are exported here after each simulated period.
- Period facts and our own invention are marked as such.
- Each completed period is one commit whose message begins with the simulated month.
- `tools/check.py` must report that the books balance before a period is committed.
- Large disk images stay out of git. They must be rebuildable from `system/`.

## At the counter

Anyone can walk into the bank. An agent plays the employee, following
`.claude/skills/counter/SKILL.md`, and books through `tools/counter.py`. Vouchers go
into `sim/bank/counter/` and are part of the month's books. When an area is converted,
the same transactions will go to the mainframe instead of the paper ledger.

## Volume and language

- Every customer and account exists individually from the start. Before the savings
  cutover, transactions are kept as monthly totals per account; from January 1974 those of current accounts come from single postings ([model](09-money-model.md)). From then on, every
  transaction in a converted area is generated and processed.
- Money is in DM and pfennigs, with German number and date formats.
- Project papers are in English. Forms, screens and listings that bank staff or
  customers see are in German.

## Period tooling

On the mainframe we use only tools and methods of the time. If that proves
infeasible, the exception and its reason go into the journal. Modern tools are
used for the simulation itself and for running the emulator.

## Technical direction

| Area | Direction |
|---|---|
| Machine | System/370 Model 145, disks, tapes, line printer, card reader and punch |
| Control program | VM/370 |
| Production | A separate CMS virtual machine running the bank's batch work; DOS/VS is possible but has no COBOL compiler |
| Test | A second CMS virtual machine with copied data |
| Development | CMS for editing and submitting programs |
| Languages | COBOL for applications, assembler where needed |
| Terminals | A few for programmers first; tellers only in the last phase |

Three points to prove early (state in March 1973):

1. **Done.** A COBOL compiler runs under VM/CMS: `system/test/run.sh`.
2. **Partly done.** DOS/VS runs a job under VM: `system/test/run-dos.sh`. Its printer is open.
3. **Partly done.** Teller terminals without IBM's CICS, which we do not expect to be able to use.
   A full-screen inquiry of our own serves four terminals, with sign-on and record: `system/counter-screen/`.

The freely available VM/370 is a later release than the one of 1973. We would run
it and avoid features that did not exist yet.

The emulated machine is described in [system/README.md](../system/README.md). It exists
already for our tests; in the story it is IBM's data centre until our own is delivered.

## Phases

This is a rolling plan with no fixed end. Near phases are firm, later ones are intentions.

| Phase | Simulated time | Work | Demonstration to the director |
|---|---|---|---|
| 0. Study | Jan-Jul 1973 | Survey procedures, build the paper bank's data, board proposal, order machine, begin hiring | Paper bank: any customer's ledger card |
| 1. Preparation | Aug 1973-Jan 1974 | Machine room, training, account numbers and forms, first programs on rented machine time | First program compiles and prints |
| 2. Installation | Feb-Apr 1974 | VM, production and test guests, operating procedures, backup | Start the machine; test runs beside production |
| 3. Savings | May-Dec 1974 | Conversion, parallel run, cutover in October, year-end interest | Interest for 52,000 accounts, compared with a hand-checked sample |
| 4. Current accounts | Jan-Sep 1975 | Transfers, standing orders, direct debits, overdrafts, statements | A month-end day: 52,000 postings to finished statements |
| 5. Loans and ledger | Oct 1975-end of 1976 | Personal loans, mortgages (in charge May 1976), customer file; general ledger from July 1976 (decision 66) | One customer, all accounts; daily balance sheet |
| 5a. Cost accounting | Early 1977, after the general ledger (decision 66) | Once a year: cost per posting, account and branch against charges and interest margin (decision 59). Quantities from the machine, the spreading of costs assumed and marked; no continuous cost centres | One branch: what it costs and what it earns |
| 5b. Proof before the counters | Nov 1975-May 1976 | Limits, count and estimate for a real Model 145 (January), load program with 44 terminals (April), dress rehearsal on 15 May ([decision 61](../papers/1975-10-13-before-the-counters-go-live.md)) | The load program at work: 44 terminals, right balances after a stop |
| 5c. Checks and blocks | Jan-May 1976 | Morning list and return of unpaid checks (2 February), stops and blocks in the evening run (31 March) and at the screen (30 April) ([decision 64](../papers/1975-12-31-checks-and-blocks.md)); second copies of statements ([decision 63](../papers/1975-12-31-second-copies.md)) | A stopped check is refused, a guaranteed one paid |
| 6. Tellers online | From Jun 1976 | Balance inquiry, then posting, at the counter; one branch in June, three in July, all from September, each stage released by Management Board and Internal Audit | You sit at a teller's terminal |
| 7. Services | When capacity allows | Payroll and billing for local firms | A local firm's payroll run |
| 8. Savings to OS/360 | Before the change to MVS, at the latest 1977 | The savings programs move from CMS to OS/360, side by side for a while | An evening of savings under OS/360, equal to the one under CMS |
| 9. MVS on new hardware | Intention, nothing ordered (decision 60): autumn 1976 need and offers, early 1977 proposal to both boards, 1977/78 change | Conversion with a parallel run; until then run times, disks and storage are measured every month | The monthly measurements |

Savings comes first because its daily volume is low and it removes the December
crisis. Its deadline is hard: if the October cutover fails, the staff calculates
by hand for one more year.

A cutover needs a parallel run that balances to the pfennig, a tested way back and
Internal Audit's signature.

Each demonstration is a prepared run with listings. Then you take over the terminal.
From 2 May 1974 the Management Board sees the new functions at least every two months: [plan](../papers/1974-04-30-board-demonstrations.md).

**From paper to balance.** Paper is collected by day and posted in one run in the evening; the branches see the new balance the next morning. A transfer to or from another bank
takes at least one more day.

**When the machine keeps the books.** Until May 1974 the month's transactions exist only as totals per account (`tools/month.py`); the machine gets the finished
balances. From the parallel run on, every business day has its single savings postings as cards, the machine posts them each evening, and it must agree
with the paper books at the month-end. From the cutover in October 1974 its result is the savings ledger. Current accounts follow the same way in 1975.

## Main risks

| Risk | Response |
|---|---|
| Cost takes about 1.7 million DM a year | Stepwise hiring; monthly budget report; sell services later |
| Keying 26,000 postings a day becomes the bottleneck | Data entry pool; study machine-readable forms and wage tapes early |
| Works Council objects | Early consultation, no-layoff policy |
| VM/370 is barely a year old at installation | DOS can run on the bare machine if VM fails |
| Only two systems programmers | Written procedures; neither works alone on anything |
| One machine, no spare | Daily backup; standby agreement with another installation |
| Rivalry between the three former banks | One procedure for all; posts shared fairly |
| Dirty paper records | Clean up names and account numbers before conversion |
| Period software missing or unusable | Prove the three points above first |
