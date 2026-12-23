# Checks and blocks: settled before the tellers post at the screen

**From:** the chief engineer  **To:** Management Board, Lending, Payments, Internal Audit, Works Council  **Date:** 31 December 1975

*Marked **(assumed)**: fees, amounts and those rules of law we could not look up; our lawyer or the banking association confirms them by 16 January.*

**From June 1976 a teller's posting changes the account at once. By then the machine must know which check is stopped and which account is blocked. Today it knows neither. What it does with checks today is right.**

## 1. How checks go into the evening run

All checks of October to December 1975 were counted (`tools/check_checks.py`).

| Kind | Number | Amount, DM | Treated as | Right? |
|---|---:|---:|---|---|
| Eurochecks up to 300 DM | 93,390 | 10,002,411.73 | Must be paid | Yes, every one |
| Eurochecks above 300 DM | 0 | | | None came in |
| Checks for account only | 139,020 | 117,061,725.58 | Paid only with cover | Yes |
| The same on an account closed that evening | 7 | 4,284.04 | Must be paid | On purpose: the branch had seen them before it paid out the rest |
| Cash checks | 31,782 | 51,267,050.00 | Paid only with cover | Yes |

**No deviation, but three gaps:**
- The program believes the mark on the slip. It does not check itself that only a eurocheck up to 300 DM carries it. It gets this check.
- An unpaid check stands in a list of the evening run. Nobody has described what happens to it then, there is no fee and no posting as a returned check.
- There is no stop for checks and no block on accounts. The slip has a check number, the machine does not keep it.

## 2. A check without cover

| When | Who | What |
|---|---|---|
| 7:00 | Computer centre | List of all unpaid items by branch: account, name, check number, amount, balance, limit, whether it happened before |
| until 10:00 | Branch manager up to 500 DM over the limit, Lending above that (up to 5,000 DM Siebert or Meier, beyond Prior) *(amounts assumed)* | Pay or not. The decision is signed on the list. Silence means no |
| until 12:00 | Payments (Thole's group) | Paid: posting tonight as "must be paid". Not paid: note on the check with the day it was presented, date and signature (Art. 40 of the Check Act), back to the bank it came from the same day, at the latest the next business day *(period assumed)* |
| same day | Payments | From 1,000 DM the other bank is told by telephone or telex *(amount assumed)* |
| same day | Branch | Letter to our customer. The third time in a year Lending talks to the customer about check forms and card |
| evening | Evening run | If a customer of ours had handed the check in: taken back as RUECKSCHECK. Fee 5 DM to the drawer *(assumed)*, none if we made the mistake |

- The holder must present a check within eight days in Germany, twenty from the rest of Europe (Art. 29). Whoever had to take it back tells the drawer and the one before within four working days (Art. 42). Therefore nothing stays with us overnight without a decision.
- Standing orders and direct debits without cover follow the same list, without the note on the check.
- **A eurocheck up to 300 DM never appears on this list.** It is paid. If the account is overdrawn by it, it stands on the list of overdrafts for Lending.

## 3. Stopping a check

- A customer can stop one check, a range of numbers, or all checks still out. By telephone it holds until the evening of the next business day; until then it must be there in writing *(assumed)*.
- By law a stop counts only after the period for presenting (Art. 32). We promise more: we observe it at once, for every check that is not guaranteed.
- **A guaranteed eurocheck is paid in spite of a stop** if card number, signature and account agree, it is not above 300 DM and was presented in time. The guarantee binds us towards the shop, whatever our customer tells us.
- **Lost or stolen eurochecks:** a stopped number does not go through by itself. It goes to Payments the next morning; there signature and card number are looked at. Genuine: pay. Forged: back in time, with the reason. Customers are told: keep card and checks apart.
- A stop ends after six months, or when it is lifted *(assumed)*. The slip readers deliver the check number from now on; the machine keeps it.

## 4. Blocking an account

| Kind | Reason | Evening run and screen |
|---|---|---|
| D: no debits | Attachment, loss, death until the heirs are known | Money comes in, nothing goes out except guaranteed eurochecks and what Lending releases singly |
| K: whole account | Bankruptcy, court order | Nothing in, nothing out by itself; every item goes to the morning list |

- **Attachment:** counts from the moment it is served on us; the hour is written down. If the creditor asks for it, we answer within two weeks (§ 840 of the Code of Civil Procedure). Lending does this.
- **Death:** we report the balances to the tax office within a month (§ 33 of the Inheritance Tax Act).
- **Bankruptcy:** the customer's orders lapse with the opening (§ 23 of the Bankruptcy Act); only the receiver disposes.
- Kept for every block: kind, reason, amount if limited, from when, who asked, who entered it, who signed second. The teller sees "GESPERRT" and whom to ask. The reason is seen by Lending, Payments and Audit only.
- At the screen a posting on a blocked account is refused before anything is written.

## 5. Two people

- Setting and lifting is a right of its own: Payments for checks, Lending for accounts, not for tellers. One enters, another one releases. Until released a **new block already works**, a **lifting does not**.
- In a hurry (theft) the branch telephones; Payments enters.
- Every step goes into a record for Internal Audit, which only Audit reads. Works Council: same rules as the agreement of 20 July 1973.

## 6. Tests

1. Evening run with test accounts: every line of the tables above once, on a copy.
2. Load program: 44 terminals post on accounts that are being blocked at the same moment; a stopped check at two counters at once; blocks after a restart from the journal.
3. Dress rehearsal, 15 May: a theft, an attachment, a death, a check without cover, played through by the staff.
4. No branch posts at the screen before all of this has passed.

## Who, and by when

| What | Responsible | By |
|---|---|---|
| Legal points and fees confirmed | Prior (Lending), with our lawyer | 16 January 1976 |
| Morning list and procedure of part 2, at all branches | Hassel; Thole for Payments, Brenneke for the branches | 2 February 1976 |
| Fee and returned check as postings; check of the 300 DM in the program | Falk | 27 February 1976 |
| Works Council and Internal Audit have agreed to the record | Hassel, Amsel, Rahn | 27 February 1976 |
| Stops and blocks in the evening run | Falk | 31 March 1976 |
| Stops and blocks at the screen, two signatures | Falk, Adam | 30 April 1976 |
| Passed in the load program | Falk, Adam | 30 April 1976 |
| Passed in the dress rehearsal | Hassel; Amsel looks on | 15 May 1976 |
| Release for stage 1 | Management Board and Internal Audit | before 1 June 1976 |

## Added on 2 February 1976

- **The morning list runs** from the evening of 2 February (`giromorg`, `giromdru`, last step of the evening run). Tested with the evening of 30 January: 397 unpaid items, 363 of them withdrawals and cash checks the teller had already refused; those are only counted. The other 34 agree with the books in
  balance, limit and branch.
- **29 of the 34 are covered in the morning,** because credits from other customers count only from the next day. They carry a G and are to be paid the next evening without a question; the program for it comes with the returned checks, 27 February. Five need a decision. *(February showed that this was the last evening of a month and not typical: of 2,910 items on the lists 127 were covered, about 140 a day need a decision.)*
- "Before" counts items of twelve months. The history begins with 30 January 1976.
- The check number is still missing on the list; it comes with the stops, 31 March.
- Legal points and fees: confirmed on 16 January without a change *(invented)*.

## Added on 31 March 1976: ready for the evening of 1 April

- **How it works:** Payments and Lending keep a deck of cards with everything that is blocked tonight, sorted by account: stopped checks (number from, to), accounts without debits, whole accounts. The evening run reads it before it pays anything (`girodisp`). What it holds back stands on the morning
  list, with the check number: S goes to Lending, V to Payments.
- **The decision of the morning comes back as a voucher** the same evening: "pay" (must be paid), "released" (goes in spite of a block), or the fee of 5 DM. This also holds for items marked G, about six a day. *(We had planned a program for these. A voucher does the same and leaves a signature.)*
- **A check of our customer drawn on us never needs to be taken back:** the money is credited only when the check is paid. RUECKSCHECK is only needed for checks on other banks that come back to us.
- **What the bank itself is owed goes through a block:** loan instalment, returned check, fee *(assumed; our general terms give us a lien on the account)*.
- Interest and charges of the quarter are still booked on a blocked account.
- **An account that is blocked is not closed.**
- Still to come by 30 April: the deck is replaced by the screen, with two signatures and the record for Internal Audit. Until then two people sign the list of the cards.

## Trial before 1 April 1976

The new programs posted the evenings of 1 and 2 April in data sets of their own, starting from the tape of 31 March. Both evenings came out as planned, to the pfennig:
85,639 orders, 562 not paid, 113 held by a blocked account, 6 for a third party with a claim, 1 stopped check, 31 fees. The real accounts were not touched. The programs are in use from 1 April.
The morning list was not part of the trial; it is checked in the first real run.

## Added on 30 April 1976

The first month in the evening run is without a difference (figures in the [monthly report](1976-04-30-monthly-report.md)). Stops and blocks at the screen, with a second signature, passed in the [load program](1976-04-30-load-program.md). The deck of cards stays until the evening run takes the journal of the counters (12 May).

## Added on 21 May 1976

- **Stops and blocks from the screen reach the evening run of the same day.** One can enter ten checks at once (C10), release a single check (G), block debits (V) or the whole account (K), and lift a block (F). Always with a second person of Lending, Internal Audit or the Board.
- **Released is only the check that is named.** The rehearsal showed that the whole range came free; corrected on 15 May.
- All cases of the rehearsal passed: [paper](1976-05-21-rehearsal.md).
