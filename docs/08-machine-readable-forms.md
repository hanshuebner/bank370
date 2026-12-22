# Machine-readable forms

**Yes, they existed in West Germany by 1973, but the machine did not read the customer's
handwriting.** It read one printed line at the bottom of the form, the *Codierzeile*. The
customer filled in the rest by hand or typewriter, and a bank clerk typed the amount into that line.

## The standard

From an article of the Deutsche Bundesbank of February 1971 [1]:

- Uniform forms for checks, transfers and direct debits apply since **1 July 1970**.
- The type is **OCR-A**, read optically. Magnetic type, usual where checks dominate, was
  rejected because computer line printers cannot print it.
- The eight-digit bank code applies since **1 October 1970**.
- The line has a field of 13 digits for the customer's own use, such as an invoice number.
- The Bundesbank planned six computing centres, to be complete in about two years. Hesse
  belongs to **Frankfurt**. Checks come first, transfers later. Uncoded paper is still accepted
  for now. Whether this was on schedule in April 1973 we have not found out.

## Who prints, who reads

| Step | Check | Transfer |
|---|---|---|
| Blank form | Forms printer, to the standard's paper and format | The same |
| Bank code and account number in the line | Before the checkbook is handed out | On forms printed for one customer; otherwise by our clerk |
| Everything at once | - | Firms with a computer print whole batches, on their line printer |
| Amount | Our payments section, on a **coding machine** (keyboard and OCR-A printer) | The same |
| Reading and sorting | **Reader-sorter** in our machine room, and at the Bundesbank in Frankfurt | The same |

That the forms come from a specialised printer, and the split for transfers, is general
knowledge and still needs a source.

## Readers from IBM

| Machine | Reads | Speed |
|---|---|---|
| 1270 | OCR line on checks and transfers, sorts them; not sold in the USA [2] | 500 to 750 a minute |
| 1275 | The same, for large banks [2] | up to 1,600 a minute |
| 1287 | Also handwritten digits in pencil, on well-designed forms [3] | not checked |

The 1287 suits a firm's own staff, who can be taught to write digits into boxes. We would not
rely on it for the general public.

## What it means for us

- **Keying does not disappear, it shrinks.** On a pre-coded check the clerk types the amount only.
  Today's plan assumes a whole punched card for every item.
- **A 1270 would read 26,000 slips in 35 to 52 minutes.** That is every posting of an average
  day, so an upper limit.
- **Account numbers come first.** They are printed in the line, so new forms are ordered only
  after the [new numbers](../papers/1973-04-18-account-numbers.md) are decided.
- **Proposal:** order all new checks and transfer forms to the standard from the start. Decide on
  coding machines and a reader with the current accounts, which are converted in 1975. We have
  no prices yet.
- **In the simulation:** we do not know of a 1270 in the Hercules emulator. The reader would be
  represented by a file with the contents of the coding lines.

## Sources

1. [Deutsche Bundesbank, Monatsbericht February 1971, pages 58-62](https://www.bundesbank.de/de/publikationen/berichte/monatsberichte/monatsbericht-februar-1971-690746), read in the original
2. [IBM document processors, Wikipedia](https://en.wikipedia.org/wiki/IBM_document_processors)
3. [IBM optical mark and character readers, Wikipedia](https://en.wikipedia.org/wiki/IBM_optical_mark_and_character_readers)
