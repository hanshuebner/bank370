# Storage, backup and archive

**The machine cannot hold all business data online.** Accounts, customers and the postings
of the open quarter fit on disk. Older postings go to tape.

## How much data there is

Counted from our books for January to March 1973. Record sizes are my estimates.

| Data | Records | Size | 3330 packs |
|---|---:|---:|---:|
| Accounts, 400 characters each | 109,444 | 44 MB | 0.5 |
| Customers, 300 characters each | about 73,000 | 22 MB | 0.3 |
| Postings of one quarter, 100 characters each | 1.9 million | 191 MB | 2.2 |
| Postings of one year | 7.6 million | 764 MB | 9 |

One 3330 pack holds 100 MB when full. With the 800-character blocks of CMS it holds 86 MB, measured in May 1973. Ten years of
postings would need about 90 packs. We could buy a few more drives, but not that many.

## Equipment

| Item | From | Use |
|---|---|---|
| 4 disk drives 3330 | Feb 1974 | Accounts and customers; savings postings; sorting; test |
| 4 more 3330 | Dec 1974 | Two for OS/360 (system and spool), two for the current accounts. Sold in pairs; one string takes eight drives (decision 50) |
| 4 tape drives 3420, 1600 bpi | Feb 1974 | Backup, archive, and sorting large files |

The packs are removable, so a failed drive does not stop us: the pack moves to another one.
A 2,400-foot tape holds about 40 MB in large blocks, but only 26,000 blocks of 805 bytes: the whole disk of the savings accounts needs two reels as CMS writes it ([run times](../papers/1976-01-02-run-times.md)).

## What we keep

| Copy | When | Tapes | Kept for |
|---|---|---:|---|
| Accounts, customers and the day's postings | Every working day | 3 | Six working days |
| All bank packs | Friday | 7 | Five weeks |
| Accounts, customers and the month's postings | Month-end | 4 | 13 months |
| Postings and closing balances of the quarter | After closing, two copies | 14 | Ten years |
| Programs and the VM system | Before each change, and monthly | 3 | Three versions |

This needs about 175 tapes in the first full year and about 56 more each year after that.

- **Two places.** Yesterday's daily copy, the last Friday copy and one archive copy are in
  the vault at Bahnhofstraße. The machine room at Marktplatz may burn down.
- **Recovery.** Load the last good copy, then repeat the day's postings from the cards or
  the postings tape. The day's cards are therefore kept until the next Friday copy is good.
- **Before anything is deleted from disk,** the archive tapes are read back and their totals
  compared with the ledger.
- **A test every quarter:** restore one account pack from tape on the test drive. An
  untested copy does not count.
- **Archive tapes are copied every three years,** because tape ages.

## Questions from customers about old postings

The last quarter is answered from disk. For older ones the branch keeps the printed
statements, on microfilm later. Fetching a tape is the last resort and takes until the next day.

**From 24 December 1975 (decision 63):** the tapes in the vault did not hold the statements at all. Now every printed line goes onto an archive tape once a week, and the table above is replaced by the periods in
[the paper on second copies](../papers/1975-12-31-second-copies.md): all tapes with states, orders or statements ten years, only Friday copies go round. The catalogue has the column `hold`; while it is filled the tape gets no write ring.

## Not certain yet

- **How long the law requires.** § 44b HGB in the version of 1965: books, inventories and balance sheets ten years, vouchers and letters seven, from the end of the year ([text](https://lexetius.com/HGB/44b/2)). Tape is not
  mentioned there. Our auditor must confirm that statements count as books, and whether tape is accepted at all. Until then
  the printed ledger is the legal record.
- **Hardware dates and capacities** are from memory. An IBM brochure of August 1972 lists
  the 3330 disk and 3420 tape systems for the Model 145. The same source gives 512 KB as
  its largest storage; our emulator needs at least 2 MB.
- **3330 packs in VM:** the packs are formatted and VM sees them. On a test copy, all savings
  accounts were read from one (`system/savings/README.md`). One CMS disk can have at most 246 of
  the 404 cylinders (52 MB), so each pack is divided into two.
- **A CMS file holds at most 65,535 records.** The accounts need two files, and postings get a file for each day.

## Tested

On the emulated machine a file was dumped to tape, the tape was dismounted, the file was
erased and then restored from the tape. It was identical to the original. Writing to the
protected tape was refused.

**Restore test on 30 September 1974:** all of SPAREN's disk from tape B00006 (27 September) onto the test disk, then the cards of 30 September posted, with a crash on purpose. Total equal to the live accounts. Next test in December.
**Restore test on 30 June 1975:** the accounts from tape B00013 (30 June) onto the test disk, 54,760 accounts, none different from the books. The tests of December and March had been forgotten. Next test in September.
**Restore tests on 30 September 1975:** savings from tape B00027 (55,940 accounts) and current accounts from tape B00018 (42,582), none different.
**Restore tests on 31 December 1975:** savings from tape B00040 (56,570 accounts) and current accounts from tape B00052 (43,086), none different. Next in March.
Since October 1974 the evening run writes a tape every day: the accounts and the day's cards, on Fridays and at the month's end the whole disk.

First real backup on 4 March 1974: tape B00001 holds everything on SPAREN's accounts disk. The accounts were loaded onto another pack and compared: no difference.
