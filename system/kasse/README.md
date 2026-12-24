# The counters' program and its day

`KASSE` runs under OS/360 and serves all terminals at the counters. Every posting is written to the journal first, then to the account. Programs and jobs: `jobs.py`.

| When | What | How |
|---|---|---|
| Before the first customer | Savings to tape, then accounts, blocks and stopped checks for the counters | `day.sh morning LAST TODAY USER` (days as YYMMDD; after a month-end with `names`) |
| Morning | Lines and terminals, program open | `test.sh lines N`, `test.sh open DIR N TODAY` with `LIVE=live` |
| VM or OS/360 fails | Everything again, one command | `restart.sh TODAY N DIR` |
| Closing | Close, list | `day.sh close DIR N` |
| Evening | The journal becomes orders for the current accounts, cards for savings, blocks | `day.sh evening TODAY N USER`; the plan of the evening (`giro/parallel.sh`) carries the word `journal` |

- `KMORG` refuses accounts that are not from the evening named. `KABEND` may run twice; nothing is doubled.
- Journal: 90,000 lines on PERMA0, accounts on WORK02. Either of them can be made again from the other.
- Kinds of blocks at the screen: `C` stops checks (`C10`: ten from this number), `G` releases only those named, `V` no debits, `K` whole account, `F` lifts `V` and `K`.
- Trials: `NACHLAUF=1 TEST=1`, user SPTEST; then the accounts are NACH.* and nothing real is touched. Erase NACH.* afterwards (`giro/jobs.py qweg`), or BANK03 has no room for the evenings. The blocks (`KASSE.SPERRE`) are shared: load the real ones again with `kidx` or `kblock`.
- `load.py` imitates terminals, `quiet.py` switches them off and on, `rehearsal.py` plays the cases of the staff, `evening_check.py` calculates day and evening a second time.
- A terminal that is off when the program opens costs four seconds.

**Opening.** The program needs OS/360's own time to open its terminals, about 1.4 seconds for each. So `week.sh` opens only when all terminals are switched on (`seated`), and while the director has paused the clock it waits.
`RESUME=open` starts at this point when the morning's accounts are already made (1 September 1977, failure 33).
