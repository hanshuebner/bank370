# The screen at the counter

Full-screen account inquiry on a 3270, written as it was done without CICS. It shows balances of the last month-end and changes nothing.

**To use it:** at a terminal ([DIREKTOR](https://bank370.netmbx.org/terminal/DIREKTOR) or PROG1) press Enter until the corner says `CP READ`,
then `dial schalter`. Type an account number and Enter. PF3 frees the terminal; closing the page does it too. No logon is needed, so everybody
who may see the page can look at every (invented) account.

| File | What it is |
|---|---|
| `bild.assemble` | The form, the terminal's channel programs, and reading one record from disk |
| `schalter.cobol` | Checks the number, searches the account, fills the form |
| `profile.exec` | Starts the program when the user SCHALTER starts |
| `deck.py` | Card deck: programs and all open accounts, in two files because CMS allows 65,535 records |
| `directory.py` | Gave SCHALTER its place in the VM directory (done; same steps as for passwords in `system/README.md`) |

It serves one terminal. A second caller hears that the line is busy.

## New balances after a month-end

1. `python3 system/counter-screen/deck.py data > DECK`, then `./system/bankctl read DECK SCHALTER`.
2. `./system/bankctl console /force schalter`. At a terminal: `logon schalter noipl` with its password, `ipl cms`, then
   `access (noprof` as the first line (otherwise the program starts), and `readcard *`.
3. `cp logoff`. As MAINT: `cp autolog schalter PASSWORD`. After any restart of the machine it starts by itself.

## Tested in June 1973, on a copy and then on the machine

100 accounts compared with the books, among them the first and last of both files: all right, 0.1 seconds each. Wrong check digits, letters,
short numbers and empty input are refused. A caller who hangs up leaves nothing for the next one to see.
