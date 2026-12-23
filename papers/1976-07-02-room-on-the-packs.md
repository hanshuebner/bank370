# Room on the packs for the busiest evening

**From:** Adam, chief engineer  **To:** the director, Internal Audit  **Date:** 2 July 1976

**After two small moves the eight disk drives are enough for 31 December 1976, with all branches at the screen. No new hardware is needed for it.**

Counted from the evening of 30 June (60,872 orders and the quarterly closing). Added for December: the journal of all counters, 10,440 postings a day and up to 60,000 lines on the worst day (from the count of [December](1975-12-19-busiest-hour.md)), five days kept.

| Pack | Free before the evening | Needed on 31 December | Left |
|---|---:|---:|---:|
| BANK03, accounts | 167 | 121 | 46 |
| BANK04, orders and statements | 248 | 165 | 83 |
| BANK05, waiting lines | 270 | 120 | 150 |
| PERMA0, journal and sorting result | 312 | 120 + 70 for the counters | 122 |
| WORKA0, archive of the week | 239 | 125 + 20 | 94 |
| WORK02, work space and counters | 138 *(estimate)* | 50 + 35 for the counters | 53 |

*Cylinders of 404 a pack. The last column does not include growth of the accounts, about 4% in half a year.*

- **Moved:** the closing's lines from WORK02 to BANK04, their sorted copy to WORKA0. On 30 June both wanted WORK02.
- **The check before a quarter's end** now counts the closing as well (`room.py … closing`). It would have stopped the evening of 30 June before it began.
- **Tightest:** BANK03. In 1977 the older generations of the accounts go to another pack, or a ninth drive comes with the new hardware.
