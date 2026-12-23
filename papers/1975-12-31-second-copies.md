# When a customer has lost the statements: second copies, and how long we keep what

**From:** the chief engineer  **To:** Management Board, Internal Audit, Works Council  **Date:** 31 December 1975

*Costs, fees and times are our own assumptions. What the law says is marked with its paragraph.*

**A customer who has lost the papers must be able to get a complete statement of the account for an earlier time. The director asked on 24 December whether our tapes would allow it. The answer was no: we kept
the states of the accounts, but not the lines of the statements. This is now being put right, back to 1 October 1975, and no tape goes round again until it is done and checked.**

## What we found

| What | On tape until now | Enough? |
|---|---|---|
| State of the current accounts, every month's end since 29 August | Yes | Yes, but only the balances |
| Lines of the statements, private and business, quarterly closing | On no tape. They stood on disk until the next evening | **No** |
| Orders of the week | One tape, written over every week | **No** |
| Lines waiting for the monthly statement | On the Friday copy, five weeks | **No** |
| Current accounts before 1 October 1975 | Ledger cards, in the archive | Yes: they are copied |
| Savings, state at the month's end | All since November 1974; October 1974 was written over | Printed lists fill the gap |
| Savings, single postings | Cards and printed daily lists | Yes, but slow; see below |

- **One tape was lost after the stop.** On 24 December the evening run of the savings accounts took B00014 (current accounts of 14 November) minutes before the stop reached the catalogue, and wrote over it.
  Nothing is missing because of it: its lines are made again with all the others.
- **The vouchers are all there.** The original vouchers since 1 October 1975 lie complete in the cellar of the head office at Marktplatz *(invented)*. They are read once more by the document reader.

## How long we keep what

The law in force: § 44b of the Commercial Code as amended in 1965. Books, inventories and balance sheets ten years; letters and vouchers seven; both counted from the end of the year.

| What | Kept | From 1975 until | Where |
|---|---|---|---|
| Tapes with statements | 10 years | 31 December 1985 | Vault, Bahnhofstraße |
| Tapes with the orders of a week | 10 years | 31 December 1985 | Vault, Bahnhofstraße |
| Tapes of the month's end and of the year's end | 10 years | 31 December 1985 | Vault, Bahnhofstraße |
| Original vouchers | 10 years; the law asks for 7 | 31 December 1985 | Cellar, Marktplatz: not the building of the tapes |
| Ledger cards, printed balance and daily lists | 10 years | 31 December 1985 | Archive, Marktplatz |
| Friday copies | 5 weeks, once the archive is checked | | Vault, Bahnhofstraße |

- **Paper remains the book.** The Code as it stands does not mention tapes, and does not allow film for books. The printed lists are therefore kept in full; the tapes are there to find things quickly.
- We treat the statements as books, because they have taken the place of the ledger cards. That is the careful reading; our auditors are asked to confirm it by 30 January.
- A customer's claim to a balance ends only after thirty years (§ 195 of the Civil Code). The balance list of every year's end is therefore kept for thirty years, on paper.
- The date stands in the tape catalogue. A tape gets no write ring before it, and no tape can be taken for writing by hand or by program while it is on hold.
- Archive tapes are copied every three years.

## The programs

1. `GIROARCH`, last step before an evening becomes valid: every line printed goes into the archive, with day and kind. Once a week to a tape, read back and compared.
2. `GIROZWEI`, "second copy from the archive": account, from, to. Prints every statement as it was, marked ZWEITSCHRIFT. It checks that every old balance is the new balance of the statement before; if a tape is missing, it says so.
3. **Once, for October to December 1975:** the evening runs are repeated from the state of 30 September (tape B00018), in data sets of their own. The real accounts are not touched. Every evening's totals and every account at each month's end must
   agree with what was there; not one pfennig of difference is accepted. The tapes are marked "nachträglich erstellt".
4. Before October 1975: the ledger card is copied, under its old number.

## How a customer gets one

1. At the branch, in writing: account, time, reason, signature. The teller checks identity card and signature.
2. The form goes to the head office by the internal post. Payments (Thole's group) finds tapes or ledger cards. Nobody prints a second copy without a form.
3. The computer centre fetches the tapes and prints. A second person compares account number, name and period.
4. By post to the address in our books, or at the branch against signature. Never to anybody else. Five working days.
5. Fee: 3 DM for each statement, at least 5 and at most 50 DM. Free if the mistake was ours.
6. Every second copy is entered in a list for Internal Audit: number of the form, account, period, who asked, who worked on it. Like the record of inquiries it is for Internal Audit only.

## Who, and by when

| What | Responsible | By |
|---|---|---|
| Stop: no tape with movements written over | Chief engineer | 24 December 1975, done |
| Vouchers since October counted, sealed, retention marked on the boxes | Thole | 9 January 1976 |
| Statements of October to December made again, compared, on archive tapes | Falk (programs), Adam (machine) | 9 January 1976 |
| Archive as a fixed step of the evening run | Falk | with the first evening of 1976, 2 January |
| Second copy of a test account compared with the original statement | Falk; Amsel looks on | 16 January 1976 |
| Retention periods confirmed by the auditors | Hassel | 30 January 1976 |
| Works Council told about the list | Hassel, with Rahn | 30 January 1976 |
| Form, fee and procedure at all branches | Hassel | 1 March 1976 |
| Savings: the postings of each day on tape too; design | Falk | 27 February 1976 |
| Stop ended, Friday copies go round again | Management Board after Internal Audit's word (Amsel) | not before all of the above is checked |

Cost: about 60 more tapes a year at 45 DM, 2,700 DM *(assumed)*.

## Result, added on 2 January 1976

**October to December 1975 are complete on 14 archive tapes, and nothing differs.**

- **63 evenings** made again in files of their own. Every total of every evening as in the books, the fourth quarterly closing too.
- **Every month's end record by record** against the tapes B00036, B00019 and B00052: 42,750, 42,918 and 43,086 accounts, and all lines waiting for the next statement. No difference. The real accounts were not touched.
- **3,690,278 lines** on 14 tapes, B00054 to B00075, each read back and compared, marked "nachträglich erstellt", on hold until the end of 1985. The order tapes of October and November, once written over, exist again as well.
- **Test account 10461817 (private):** four statements in the second copy. The one of 12 December is identical with the original print, line by line; so is the settlement of 31 December.
- **Test account 10019200 (business):** 63 statements, 246 postings. Statement 186 and the settlement of 31 December are identical with the originals.
- **A second calculation** from orders and books alone gives the same postings and the same last balance for both.
- A private customer's postings since the last statement come with the next one: his 9 postings after 12 December therefore come in January.
- The original prints before December were not kept in full. The comparison with an original is therefore from December, the comparison with the books from all three months.

Still open before the stop can end: Internal Audit repeats the test (Amsel, 16 January), auditors and Works Council (30 January). Until then no tape is released.

**Added on 2 February 1976:** Internal Audit's test (16 January), the auditors on ten years and the Works Council (30 January) are done *(outcomes invented)*. January is on five archive tapes; a second copy of 10461817 from December to January agrees with the second calculation. The stop stays: the savings postings on tape (27 February) and the form (1 March) are still open.

**Added on 1 March 1976:** the savings cards of every month since October 1975 are on tapes of their own (`system/savings/cards.sh`), ten years. Form, fee and procedure are at all branches since 1 March *(invented)*. All points of the table are done; Internal Audit has the list.
