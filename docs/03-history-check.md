# History check: when could the bank run VM?

**Finding: the late 1960s do not work for this bank. Decided by the director: the
project starts on Tuesday, 2 January 1973, with 1968-1972 written as background.**

| Date | Event |
|---|---|
| May 1968 | CP-67/CMS, the predecessor of VM, released for the System/360 Model 67 without IBM support [1] |
| September 1970 | System/370 Model 145 introduced; first delivery July 1971 [2] |
| March 1971 | System/370 Model 135 introduced; first delivery May 1972 [2] |
| 2 August 1972 | VM/370 announced [3] |
| 30 November 1972 | VM/370 planned availability, for Models 135 and 145 [4] |

## The options considered

**A. Start in January 1973 with VM/370 on a Model 135 (chosen).** VM/370 has just
become available, so the bank can choose it from the start. It orders the machine
in spring 1973 and we assume delivery in early 1974. The bank still feels like the
1960s inside, because nothing has changed since then.

**B. Start in 1968 with CP-67 on a Model 67.** There are two obstacles:

- *Cost.* A 1968 US government comparison put a Model 67 configuration at $66,951
  a month [5], or about $0.8 million a year. At the 4 DM per dollar of 1968 that is
  3.2 million DM, twice the bank's yearly profit before tax.
- *Emulation.* The Hercules FAQ (version 3.07) states that the Model 67's virtual
  memory mode is not emulated [6]. We have not established whether a newer or
  modified version does.

**C. Start in 1968-69, but without VM at first.** The bank spends the first years
on study, forms and a smaller System/360, then moves to VM/370. This keeps your
decade, but adds a conversion and drops VM from the opening years.

## Is a Model 135 affordable?

Yes, but only just. A published 1971 US configuration with 98K of memory, disk and
printer rented for about $10,300 a month [7]. VM needs more memory, so we assume
$15,000, converted at 3.20 DM per dollar to 48,000 DM a month. Both the rental and
the exchange rate are working assumptions. IBM Deutschland's real prices may differ.

| Yearly cost at full size, estimated | DM |
|---|---:|
| Machine rental at 48,000 DM a month | 576,000 |
| 17 EDV staff at an average of 28,000 DM | 476,000 |
| **Total** | **1,052,000** |

Profit before tax would fall from 1.6 to about 0.55 million DM. This ignores the
eight transferred staff whose old posts may not be refilled, and one-time costs
such as the machine room. Members would still get a dividend, but a bad loan year
could wipe out the rest. **Decided by the director: accept the lower profit now and
sell computer services to local firms later.**

In 1973 the cost is mostly salaries, because the machine arrives only in early 1974.

## Would a Volksbank buy its own mainframe?

This would be unusual. Cooperative banks pooled their computing: a joint
bookkeeping centre in Cologne dates from 1964 [8]. The Audit Association and the
Supervisory Board will ask why we do not simply join one.

Our answer: control over products and timing, same-day results, and a later
business serving local firms. It is an expensive choice and the board proposal has
to defend it honestly.

## Is "only one mainframe" a good reason for VM?

Yes, with a caveat. An ordinary bank with one machine would have run DOS alone and
tested programs at night. VM lets production, testing and interactive program
development share the machine during the day. It costs memory and speed, and in
1973 it is a brand-new product. The controller will raise this.

VM does not replace the batch operating system. Bank work still runs in a guest
system, as described in the plan.

## Sources

1. [CP/CMS history, Wikipedia](https://en.wikipedia.com/wiki/History_of_CP/CMS)
2. [Datapro report on System/370](https://ftp.mirrorservice.org/sites/www.bitsavers.org/pdf/datapro/datapro_reports_70s-90s/IBM/70C-491-04_7303_IBM_System_370.pdf)
3. [IBM VM history timeline](https://www.vm.ibm.com/history/timeline.html)
4. [IBM VM/370 announcement material](https://www.vm.ibm.com/history/50th/vm370ann.pdf)
5. [Time-sharing selection committee report, CIA reading room](https://www.cia.gov/readingroom/node/708667)
6. [Hercules FAQ 3.07](https://sources.debian.org/src/hercules/3.07-2/html/hercfaq.html)
7. [Datapro report on the Model 135, September 1971](https://ftp.mirrorservice.org/sites/www.bitsavers.org/pdf/datapro/datapro_reports_70s-90s/IBM/70C-491-06_7109_IBM_System_370_Model_135.pdf)
8. [Computerwoche, reports on cooperative computing centres](https://www.computerwoche.de/article/2853061/konzentration-zahlt-sich.html)

These were read as search extracts, not in full. The dates and prices should be
checked against the originals before they are used in "official" bank papers.
