# Organisation

Draft 1. All people are fictional except the two roles played by us: the
director (you) and the chief engineer (Claude).

```
Board of Directors
 |-- Auditor (reports to the Board, not to the director)
 `-- Director
      |-- Retail Banking and Branches
      |-- Lending
      |-- Operations
      |-- Controller
      |-- Personnel and Buildings
      `-- Electronic Data Processing (new) -- Chief Engineer
```

## The existing bank

| Department | Staff | Head | Attitude to the project |
|---|---:|---|---|
| Director's office | 2 | The director | Sponsor |
| Retail Banking and Branches | 38 | Walter Brandt | Worried about queues at the counter |
| Lending | 14 | Eugene Pryor | Indifferent until his loans are affected |
| Operations | 22 | Dorothy Haskell | Knows every procedure; fears for her staff |
| Controller and Audit | 5 | Leonard Voss (controller), Ruth Amsel (auditor) | Voss watches cost, Amsel watches control |
| Personnel and Buildings | 3 | Frank Delaney | Must find programmers and a machine room |
| **Total** | **84** | | |

Operations consists of bookkeeping (11), proof and transit (6), savings ledger
(3), one supervisor and the department head.

## The new EDP department

It grows in steps to 17 people.

| Role | Staff | Source |
|---|---:|---|
| Chief engineer | 1 | Claude |
| Systems analysts | 2 | One from bookkeeping, one hired |
| Lead programmer | 1 | Hired |
| Programmers | 3 | Hired |
| Programmer trainees | 2 | Bank staff who pass an aptitude test |
| Systems programmer (VM and guest systems) | 1 | Hired; the hardest post to fill |
| Operations supervisor | 1 | Hired |
| Machine operators | 2 | One hired, one from proof and transit |
| Keypunch operators | 3 | From bookkeeping |
| Control clerk and tape librarian | 1 | From bookkeeping |
| **Total** | **17** | **9 from outside including the chief engineer, 8 from the bank** |

## Rules of the house

- **Separation of duties.** Programmers do not operate the production system.
  Operators do not change programs.
- **Control totals.** The control clerk balances every run before output is released.
- **Audit access.** Ruth Amsel can stop any cutover.
- **No layoffs.** Proposed policy: bookkeeping shrinks by transfer and turnover only.

## Who decides

| Decision | By |
|---|---|
| Budget, contracts, policy, cutover dates | Director |
| Architecture, hiring below department head, schedule within a phase | Chief engineer |
| Cutover safety | Auditor, with veto |
| Procedures and forms | Affected department head with the analysts |

The steering committee (director, chief engineer, Haskell, Brandt, Voss, Amsel)
meets monthly. Its minutes are part of the simulation record.
