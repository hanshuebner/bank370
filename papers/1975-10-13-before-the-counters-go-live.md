# Before the counters go live: are programs and machine good enough?

**From:** the chief engineer  **To:** Management Board, Internal Audit, Works Council  **Date:** 13 October 1975

*Limits, hours and costs are our own assumptions. Nothing here is IBM's figure.*

**From June 1976 the tellers work at the screen. Before that we want to be reasonably sure that programs and machine can carry it. The director decided how: with the machine and the people we have, no
new hardware is bought for it.**

## Who does what, and by when

| Step | What | Responsible | Ready by |
|---|---|---|---|
| 0. Limits | The table below is confirmed or changed before anything is measured | Chief engineer; Hassel for Operations, Amsel for Internal Audit | 28 November 1975 |
| 1a. Count | Inquiries and postings in the busiest hour, branch by branch, from the vouchers and by counting at the counter | Thole, with the office managers | 19 December 1975 |
| 1b. Calculate | Response times and evening run on a real Model 145, from disk accesses, computing and time on the lines. Marked as an estimate | Falk (programs), Adam (machine and lines) | 30 January 1976 |
| 2. Load program | 44 imitated terminals (30 in the branches, 14 in the head office) with a realistic day and its peaks | Adam builds it, Falk checks the results | first run 15 March, passed by 30 April 1976 |
| 3. Dress rehearsal | A Saturday, on a copy of the accounts, with staff at the terminals already in place | Hassel leads, Bender runs the machine room, Amsel watches | 15 May 1976; repeat, if needed, 29 May |
| 4. Stages | One branch, three, all | Hassel; release by Management Board and Internal Audit | from 1 June 1976 |

## 1. The calculation

- The evening run is calculated for the worst day we can think of: a quarter's end that is also a payday, with everything on it: savings, current accounts, loans, closing, statements, tapes.
- It must be finished by the morning even if it has to be repeated once from the beginning.
- Our emulated machine is faster than a real Model 145. Its times are therefore converted, never shown as the answer.

## 2. What the load program must show

- Every balance is right at the end: start plus all postings, compared by a second calculation.
- Two terminals at one account at the same moment: one waits, nothing is lost, nothing is posted twice.
- A line breaks in the middle of a posting: afterwards it is either there completely or not at all, and the teller can see which.
- The machine stops at the busiest moment: after the restart from the journal all confirmed postings are there.
- Added in December: stopped checks and blocked accounts hold at every terminal, also when the block is entered at the same moment ([paper](1975-12-31-checks-and-blocks.md)).

## 3. The rehearsal

- Terminals: the 14 of the head office and six at Handwerkerhof, Marktplatz and Bahnhofstraße. For this the three branches get theirs by 10 May; they stay closed for customers' business until released.
- About 40 people for a day. Saturday work is paid as overtime: about 5,300 DM (assumed: 8 hours at 11 DM and half as much again).
- The Works Council must agree to overtime. Günter Rahn is asked by 27 February 1976, not in May. We measure the machine, not people: no times by name.
- Played through as well: a theft of checks, an attachment, a death, a check without cover.
- A copy of the accounts on packs of its own. After the rehearsal it is erased.

## 4. Limits

| What | Limit |
|---|---|
| Inquiry, busiest hour | 9 of 10 answers within 3 seconds |
| Posting, busiest hour | 9 of 10 within 5 seconds; none longer than 15 |
| Evening run, worst day | Start 19:00, finished by midnight; a complete repeat finished by 5:00 |
| Balances | No difference, not one pfennig; no posting lost or doubled |
| Restart after a stop | Back at the counters within 15 minutes |
| Stops in opening hours | Not more than one a week in each stage |

**If a limit is missed,** programs and procedures are improved first. If that is not enough, we start later or with less: inquiry only, posting from the vouchers as today. The limits are not moved to fit the result.

## 5. The stages

| Stage | From | Branches | At least |
|---|---|---|---|
| 1 | 1 June 1976 | Handwerkerhof | 4 weeks, over the half-year's end |
| 2 | 5 July 1976 | and Marktplatz, Bahnhofstraße | 8 weeks |
| 3 | 6 September 1976 | all others, one after the other as their lines are ready, the last on 22 November | |

- Every stage is measured against the limits. The Management Board and Internal Audit release the next one in writing; without both signatures it does not begin.
- **The way back:** every morning each branch gets its printed balance list, as today, until stage 3 has run for a month. When the screen fails, the tellers work from the list and with vouchers, and the
  vouchers are posted in the evening.
- This changes the network plan: Mühlenstraße, Neustadt, Nordring and Villenviertel get their terminals at the end of August instead of June and July.
