# The screen at the counter

Full-screen account inquiry and department reports on a 3270, written as it was done without CICS. It shows balances of the last month-end and changes nothing.

**To use it:** at a terminal ([DIREKTOR](https://bank370.netmbx.org/terminal/DIREKTOR) or PROG1) press Enter until the corner says `CP READ`,
then `dial schalter`. Sign on with staff number and secret number, then type an account number and Enter. After four digits the
cursor jumps to the secret number by itself. PF3 frees the terminal; closing the page does it too. Three wrong secret numbers also free it.

| File | What it is |
|---|---|
| `bild.assemble` | The form, the terminal's channel programs, and reading one record from disk |
| `schalter.cobol` | Sign-on, check digit, search, record; keeps the state of each terminal |
| `bericht.cobol`, `bericht.exec` | Makes the reports from the accounts after each loading: `STELLEN`, `ARTEN`, `BRANCHEN`, `UEBERZOG`; `BERICHT 7307` also erases the record of that month |
| `profile.exec` | Starts the program when the user SCHALTER starts |
| `deck.py` | Card deck: programs and all open accounts, in two files because CMS allows 65,535 records |
| `staff.py` | Imitated staff at the terminals of branches and head office, see below |
| `verwalt.py` | Gave VERWALT, the entry for administration, its place in the VM directory (done on 31 July 1974) |
| `directory.py` | Gave SCHALTER its place in the VM directory (done; same steps as for passwords in `system/README.md`) |

It serves 48 places from one program: four for callers (`dial`, a fifth hears that the line is busy) and 44 for fixed terminals (sixteen until 1 June 1977).

**Secret numbers** are in `system/work/counter-codes` (never in git); `deck.py` gives one to every new member of staff. On the machine they
stand unencrypted in `PERSONAL DATEN` on SCHALTER's disk.

Guests of the page use the visitor's number 9999, secret number 197300. It is public on purpose; the record cannot tell guests apart.

## The menu

From 1 August 1974 there are two entries ([paper](../../papers/1974-08-01-screens.md)):

- **`dial schalter`** for the banking business: private customers, business customers (with their trade, by trade, large overdrafts), totals of the bank. Function 1 shows no business account and function 2 no private one. The trade is the letter behind the kind of account in `KONTEN1` and `KONTEN2`; `ZWEIGE DATEN` has the names.
- **`dial verwalt`** for administration: rights, the counter's inquiry record, its own record. It is the same program on a user of its own, with only the people of `ADMIN` in `deck.py`. It reads SCHALTER's disk (`LINK SCHALTER 191 192 RR`, never writing) and does `ACCESS` again before each page, because CMS sees changes only then.

Tested on 31 July 1974 on VERWALT with 13 invented people, one of each group, before SCHALTER got it: every function opened or refused as planned, 120 inquiries, all 20 trades and 164 overdrafts equal the books. Afterwards 125 inquiries on SCHALTER, none wrong.

After the sign-on everybody sees only the functions of their own group; who may only make inquiries goes straight to the form. PF3 goes back to the menu, PF7 and PF8 turn the pages of a report,
and a number typed in a report opens another function. A number that is not allowed is refused and recorded (`VERWEIGERT 06`); opening a report is recorded too (`BERICHT 04`).

Groups and rights are in `deck.py` (`today_groups`, `RIGHTS`) and go to `RECHTE DATEN` and to the letter after each number in `PERSONAL DATEN`. Rules: [the paper](../../papers/1973-11-16-rights.md).
A new report needs a file with a heading in its first record, a line in `RIGHTS` or `ADMIN`, and its name in `LIES` in `bild.assemble`.

Tested in November 1973 on a copy: twelve people from eleven groups, each with every number from 1 to 7, all as planned. Two callers made 255 inquiries, none wrong, while Audit read the record.

## Terminals at the counters

The branches get their terminals from June 1976 (`system/config/machine.conf`). They do not dial: the terminal is attached to SCHALTER as one of its places, so VM never listens to it.

- `bankctl start` closes every terminal whose description begins with `Counter` or `Head office` (VM opens all of them by itself). Closed, it shows no VM screen and takes no logon. For about two seconds at each start it is still open.
- `bankctl places` attaches every installed one, as places 5 to 48 (addresses `0c4` to `0ef`), oldest first; `bankctl start` and `month-end.sh` do it by themselves. If SCHALTER stops, VM takes the terminals back, and they are still closed.
- PF3 at the end shows the sign-on again instead of giving the terminal back.

Tested in February 1974 on a copy with the terminal E1K1: every key and button of the browser terminal, `logon` and `#cp` typed; CP never appeared. After a restart it was closed.

**The first five, in the head office, work since 2 December 1974** (VORST1, RECHN1, RECHN2, SPAR1, REV1). Tested that morning, all five at once: 140 inquiries, none wrong; `logon maint` typed at each, CP never appeared; PF3 brings the sign-on back. The four
dialled lines at the same time: 42 inquiries, none wrong. In 1976 there will be 44 fixed terminals; by then the counter runs under OS/360.

PF12 signs off at once from anywhere. The page presses it when somebody closes the browser; from 23 November to 18 February it did not recognise the new forms, and the next person could have found
the old one signed on for up to five minutes.

## The last movements of a current account

From the account form PF8 shows the last movements, the newest first, with the balance after each: 24 for private customers, 64 for business customers. PF7 and PF8 turn the page, PF3 goes back to the account.
Whoever may see the account may see its movements; each look is recorded (`UMSAETZE`).

- OS/360 keeps them (`system/giro/giroums.cobol`), one record per account, every evening after posting.
- After the last evening `system/giro/save.sh counter` writes them to tape B00100; `month-end.sh` mounts it for SCHALTER, and `umsatz.exec` copies it to `UMSPRIV1`, `UMSPRIV2` (by `umslad.cobol`: a CMS file holds 12.8 MB at most) and `UMSGESCH DATEN`, together 20 MB of the 43 on its disk.
- So they show the state of the last month-end, like the balances. Daily figures come when the counter runs under OS/360.

## The record

Every sign-on, wrong sign-on, inquiry and sign-off adds one line to a file of the month (`PROTOKOL P7308` for August 1973) on SCHALTER's disk: date (month/day/year), time,
place (1-4 dialled, all others fixed, signs in `KENNUNGEN` in `schalter.cobol`; A = VORST1, B = RECHN1, C = RECHN2, D = SPAR1, E = REV1), staff number, account. If the line cannot be written, there is no answer. Only Internal Audit reads it
([agreement](../../papers/1973-07-20-works-council-agreement.md)), so never print it on DRUCK1: the print history is visible on the page.
The entries of 2 July are tests with other people's numbers.  Those of the visitor on 1 August are tests too.

Who does nothing for five minutes is signed off (`ABMELDUNG PAUSE`).
A terminal that is switched off and on again shows the sign-on form by itself; tried on 3 May 1976 at three head-office terminals, six times, with the visitor's number.

`month-end.sh` erases the file that is a year old, first July 1973 on 1 August 1974. Still to do: the name of the terminal instead of the line; blocking a staff number after many wrong attempts.

## New balances after a month-end

`system/month-end.sh` does all of this by itself, together with the change of the date. By hand:

1. `python3 system/counter-screen/deck.py data > DECK`, then `./system/bankctl read DECK SCHALTER`.
2. `./system/bankctl console /force schalter`. At a terminal: `logon schalter noipl` with its password, `ipl cms`, then
   `access (noprof` as the first line (otherwise the program starts), and `readcard *`, then `bericht` for the reports.
3. `cp logoff`. As MAINT: `cp autolog schalter PASSWORD`. After any restart of the machine it starts by itself.

## Tested in August 1973

- Three people, two of them idle: both are signed off after 309 seconds, the third stays on. After a new sign-on everything goes on.
- Counter and the savings trial year at the same time: 186 inquiries, none wrong. On the machine: 166, none wrong.

## Tested in July 1973

- On a copy, four terminals at full speed for 25 seconds: 225 inquiries, none wrong, no key lost. On the machine, two terminals: 134, none wrong.
- No account is shown without a sign-on, the secret number never appears, and a caller after a closed page must sign on again.

## Tested in June 1973, first version, on a copy and then on the machine

100 accounts compared with the books, among them the first and last of both files: all right, 0.1 seconds each. Wrong check digits, letters,
short numbers and empty input are refused. A caller who hangs up leaves nothing for the next one to see.

## Balances from OS/360

From October 1975 the current accounts are kept under OS/360. After the last evening run `system/giro/handover.sh` lets OS/360 punch their balances (job `qausk`, program `giroausk`, four accounts on a card), and VM puts the cards into SCHALTER's reader. `SALDEN EXEC` enters them in `KONTEN1` and `KONTEN2` and makes the reports again. The new files count only if number and total on the last card agree. It needs room for a second copy of both files.

Tried on SPTEST with 30 June 1975: 41,871 balances, the whole file equal to the books. OS/360 puts a separator card in front, CMS keeps it as `READCARD CMSUT1`; harmless.

## Imitated staff

Since 1 June 1977 `staff.py` puts imitated staff at 42 terminals, so that the page shows a bank at work (wish of the director). They sign on, look up accounts and movements, and sign off; they post nothing. The counters' postings still come from `tools/movements.py`.

- **When:** Monday to Friday, branches 8:15 to 12:30 and 14:00 to 16:00, head office 7:45 to 16:30, by the machine's clock. Never while OS/360 is up: the evening runs begin after closing time. While `month.sh` lets the days of a month run by, they stay (since July 1977, `STAFF=stay`); a day then takes four seconds, so they cannot do a day's number of inquiries. `month.sh` and `month-end.sh` send them home before the evening. Nobody has to wait for them: `bankctl status` calls them `imitated staff`, not `in use`.
- **A real person goes first:** the page asks them to leave the terminal (0.1 seconds), for ten minutes.
- **Numbers 8001 to 8044,** secret numbers in `system/work/staff-codes` (never in git). In the inquiry record a number that begins with 8 is always imitated. At most 25,000 inquiries a month, because the record ends at 65,535 lines.
- **By hand:** `bankctl staff who|home|come`. `bankctl places` starts them. `PACE=.05 staff.py run` works twenty times as fast, for tests; every balance is compared with the books.

**Tested on 1 June 1977,** first on VERWALT with 4,000 accounts: 395 inquiries, no balance different from the books. The emulator needed 2 to 4% of one core with 41 terminals and the same with none. The entries in VERWALT's record of June with numbers from 8001 are this test.
