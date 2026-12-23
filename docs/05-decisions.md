# Decisions by the director

| # | Subject | Decision |
|---|---|---|
| 1 | Start | January 1973, with 1968-1972 as background |
| 2 | Country | West Germany, amounts in DM |
| 3 | Money | Accept lower profit now; sell computer services eventually |
| 4 | Period strictness | Period tooling wherever feasible; exceptions are recorded |
| 5 | Data | Every account is simulated |
| 6 | Pace | Variable |
| 7 | Setbacks | Yes |
| 8 | End | No fixed end |
| 9 | Demonstrations | Prepared run, then the director takes over |
| 10 | Bank | Must be of a size and type that would buy its own computer |
| 11 | History | The bank results from a merger of three small banks on 1 January 1973 |
| 12 | Counter | Customer interactions can be played, with an agent as the bank employee |
| 13 | Operations (1 Feb 1973) | Hassel is head, Thole deputy for the conversion |
| 14 | Staff (1 Feb 1973) | Written promise: no dismissals because of the computer before 31 December 1976 |
| 15 | Hiring (1 Feb 1973) | Lead programmer and systems programmer may be hired before the board approves the machine |
| 16 | Kessler (2 Mar 1973) | In charge of business customers for the project |
| 17 | Machine room | Every device is configured individually; any terminal is reachable by tn3270; print history of all printers is kept |
| 18 | Network | Grows with simulated time; all branch terminals and controllers shown on a system page |
| 19 | Storage | Open quarter on 3330 disk, older postings on tape; two copies in two places ([plan](06-storage-and-backup.md)) |
| 20 | Purchase or rental (2 Apr 1973) | Propose purchase of the Model 145 to the board; write-off over five years, not seven |
| 21 | Outside computing centre (2 Apr 1973) | Not an option: association centres are closed to an independent bank. The bank keeps its size |
| 22 | Meetings | Not played by the director; the right answers are assumed and the outcome is reported |
| 23 | Language | All roleplay in German, everything outside it in English |
| 24 | IBM contract (18 Apr 1973) | Signed: purchase of the Model 145, delivery February 1974, knowing that an early exchange could cost about 540,000 DM |
| 25 | Account numbers (18 Apr 1973) | Plain running number of seven digits and a modulus 11 check digit; says nothing about bank, branch or kind of account |
| 26 | Branches (2 May 1973) | Public promise: no branch closes because of the computer before 31 December 1976 ([text](../papers/1973-05-02-branch-promise.md)) |
| 27 | Machine time | The machine runs without a break and lives through every simulated day; its clock is never set, only run faster |
| 28 | Savings rules | 4.5% and daily interest for all savings accounts from 1 January 1974 |
| 29 | Terminals in the browser | DIREKTOR and PROG1 can be used on the page; the VM passwords are our own |
| 30 | Inquiries at the counter | Each one notes staff number and account; only Internal Audit reads the record, by written [agreement with the Works Council](../papers/1973-07-20-works-council-agreement.md), signed 20 July 1973 |
| 31 | Guests at the counter screen | One visitor's number for all, printed next to the terminal; all accounts are invented |
| 32 | Financial questions (3 Sep 1973) | Decided by the chief engineer on the director's behalf; the bank must stay viable |
| 33 | Savings rate (3 Sep 1973) | 5.5% for all from 1 October 1973, business loans and overdrafts one percent dearer ([paper](../papers/1973-08-31-savings-rate.md)). Replaces the rate in 28 |
| 34 | Conversion (12 Oct 1973) | Balances of 31 December 1973 plus every posting since; no interest by hand enters the machine ([plan](../papers/1973-10-12-conversion.md)) |
| 35 | Rights on the screens (16 Nov 1973) | By department; the menu shows only what is allowed. The Management Board has everything except the inquiry record ([paper](../papers/1973-11-16-rights.md)) |
| 36 | Second signature (16 Nov 1973) | Changes of rates, limits, rights and blocked checks need another person's signature, also when the first is the director's |
| 37 | Current accounts from January 1974 | Every posting exists singly, for private and business customers, with checks and foreign payments ([model](09-money-model.md)) |
| 38 | Year 1973 (31 Dec 1973) | Loan losses 2.7 million DM, tax estimated at 2.9; dividend proposed: 1.6 million ([report](../papers/1973-12-31-monthly-report.md)) |
| 39 | People for the machine (Dec 1973) | Supervisor Bender, operators Reuter and Mohr from outside, keypunch operators Kuhn, Schulte, Wicke, Huber from bookkeeping; all from 1 February 1974 |
| 40 | Terminals at the counters (18 Feb 1974) | Wired to the counter program, never to VM: the staff see the sign-on and nothing else, and no key leads to CP. When the program is down the screen stays dark ([how](../system/counter-screen/README.md#terminals-at-the-counters)) |
| 41 | Head office and branch printers (19 Feb 1974) | 14 terminals and 3 small printers for the departments at Marktplatz, December 1974 and July 1975; one small printer in every branch in 1976; savings books stay handwritten for now ([plan](../papers/1974-02-19-terminals-and-printers.md)) |
| 42 | Loans (29 March 1974) | New business loans half a percent cheaper, answer within three days; look again in summer ([report](../papers/1974-03-29-monthly-report.md)) |
| 43 | Demonstrations for the Management Board (30 April 1974) | At least every two months, of the new functions ([plan](../papers/1974-04-30-board-demonstrations.md)) |
| 44 | Overdrafts from May 1974 | Model corrected: firms may use 97% of their limit, not 70%. January to April stay as they were; the price of business loans from decision 42 stays ([report](../papers/1974-04-30-monthly-report.md)) |
| 45 | One machine (July 1974) | The bank has one mainframe, and VM is there to share it. Demonstrations run on their own user ID CMSUSER beside production, not on a second emulated machine. While somebody watches one, the clock is not run faster |
| 46 | Screens (1 August 1974) | Private and business customers apart, business by trade; administration is an entry of its own, not at the counter ([paper](../papers/1974-08-01-screens.md)). Decided on the director's feedback |
| 47 | Operating system for production (August 1974) | CMS has no locks, no keyed files and no job control. Trial first: OS/360 MVT as a guest under VM, DOS/VS as the second choice; CMS stays for development. Correction: there is a COBOL compiler for DOS/VS, contrary to earlier papers |
| 48 | OS/360 MVT is version 1, MVS follows (August 1974) | The trial passed ([paper](../papers/1974-08-01-operating-system.md)). The director decided: production on OS/360 MVT under VM; around 1977/78 MVS on new hardware. Planning outside the story: MVS 3.8 is freely available, HASP becomes JES2, ISAM moves to VSAM, COBOL and job control carry over; hardware a 303x (announced 1977, for example a 3031) or a used 158. The Model 145 is written off until early 1979, so a change in 1977/78 leaves a book value to plan for. File access and screen control live in their own subprograms from now on. We write the screen monitor with its journal ourselves: CICS is not freely available for MVS either |
| 49 | Two more disk drives (August 1974) | Suggested by the director. Two 3330 for OS/360, one for the system and one for its spool, to come in December 1974 with the three already planned: nine in all. Until then OS/360 uses the test drive. Before ordering: price, and whether IBM sells the drives only in pairs (then ten) |
| 50 | Eight disk drives, not nine (October 1974) | Changes decision 49. IBM sells the 3330 in pairs at 52,900 dollars, a single drive at 31,600; one string (3333 with three more units) takes eight drives, a ninth needs a second control at 66,300 dollars ([price list, November 1974](https://ftp.mirrorservice.org/sites/www.bitsavers.org/pdf/datapro/datapro_reports_70s-90s/IBM/70C-491-05_7411_IBM_System_370.pdf)). Two pairs are ordered for December: 105,800 dollars, about 265,000 DM at 2.50 DM (assumption; the German price is not known). Two drives for OS/360, two for the current accounts; written off with the machine |
| 51 | Current accounts (21 October 1974) | Conversion on 31 March 1975 after the quarterly closing, side by side with the paper until September, live on 1 October 1975. A document reader and coding machines are rented from April 1975 ([paper](../papers/1974-10-21-current-accounts.md)). In the evening run money from another customer counts for the cover from the next day on |
| 52 | Result of 1974 (2 January 1975) | Loan losses 3.2 million DM (invented); Model 145 and disk drives written off over five years, the machine room over ten; proposed dividend 0.9 million DM, 0.5 million to the reserves ([report](../papers/1974-12-31-monthly-report.md)) |
| 53 | Savings evenings by the week (from January 1975) | To keep the pace of the simulation, the evenings of a week are posted one after another on its last evening, with one tape a week. Every card is still posted, every account compared at the end of the month |
| 54 | Statements of the current accounts (3 February 1975) | Business customers on every day with a movement; private customers once a month, spread over 18 business days by the account number; at the counter on request. Programs `giroausz`, `girobuch` ([report](../papers/1975-01-31-monthly-report.md)) |
| 55 | Lower rates from 1 April 1975 (28 February 1975) | Savings 5.0% after 5.5%, business loans and overdrafts half a percent less, after the Bundesbank's discount rate fell to 5.5% on 7 February ([list](https://www.bundesbank.de/resource/blob/650692/4c494f43a79b5d3ef351b575017711eb/472B63F073F071307366337C94F8C870/s510ttdiskont-data.pdf)). Our own rates are assumptions. On balance about 0.3 million DM a year better for the bank ([report](../papers/1975-02-28-monthly-report.md)) |
| 56 | Bonds (30 May 1975) | 80 million DM from balances at the Bundesbank and other banks into federal and mortgage bonds on 2 June 1975; 3% a year more than at other banks (assumed) ([report](../papers/1975-05-30-monthly-report.md)) |
| 57 | Lower rates from 1 October 1975 (29 August 1975) | Savings 4.5% after 5.0%, business loans and overdrafts another half percent less. Our own rates are assumptions. About 0.3 million DM a year better for the bank ([report](../papers/1975-08-29-monthly-report.md)) |
| 58 | Loan instalments charged twice (August 1975) | A mistake in the model (`tools/movements.py`) since January 1974: every current account of a borrower paid the instalment. 404 customers got 696,206.35 DM back on 18 August with 7% interest; from August the oldest current account alone pays. The earlier months stay as they were ([report](../papers/1975-08-29-monthly-report.md)) |
| 59 | Simple cost accounting (the director, September 1975) | After the general ledger, from about mid-1976. Once a year: the cost per posting, per account and per branch, against charges and interest margin. The quantities come from the machine; how staff and other costs are spread is an assumption and is marked as one. No continuous accounting by cost centre |
| 60 | MVS: prepared, neither planned in detail nor ordered (the director, October 1975) | (1) From now on measured and noted every month: run time of the evening runs, use of the disks, storage needed. (2) Intended: autumn 1976 derive the need from the work at the counters and ask for offers; early 1977 proposal to Management and Supervisory Board; 1977/78 change with a parallel run. (3) Before that the savings programs move from CMS to OS/360. (4) Smaller extensions (storage, disks) for the counters are decided separately |
| 61 | Proof before the counters go live (the director, October 1975) | No new hardware for it, only our own people. Winter: count the busiest hour, estimate response times and evening run for a real Model 145; the evening run leaves room for one repeat on the worst day. Spring: a load program with 44 imitated terminals. 15 May 1976: dress rehearsal on a copy of the accounts, Works Council asked first, Saturday paid. Limits are fixed beforehand; if missed, better programs first, else later or with less. Then one branch (1 June), three (5 July), all (from 6 September), each stage measured, with the way back to lists, released by Management Board and Internal Audit. Names, dates and limits: [paper](../papers/1975-10-13-before-the-counters-go-live.md) |
| 62 | Movements at the counter screen (31 October 1975) | For every current account the last 24 movements (private) or 64 (business) with the balance after each, at the counter with PF8. OS/360 keeps them up every evening; the counter gets them at the month's end, like the balances. The same rights as the inquiry, and noted like one. Movements of the same day come with the tellers' terminals ([report](../papers/1975-10-31-monthly-report.md)) |

## Assumptions made by the chief engineer

These stand unless the director objects.

- To meet decision 10, the bank is an independent regional bank (AG) with 260 staff
  and 600 million DM in assets, planning a System/370 Model 145.
- Project papers are in English; everything the bank's staff or customers see is in German.
- Transactions are kept as monthly totals until an area goes onto the computer.
