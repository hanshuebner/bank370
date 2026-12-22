# Organisation

Draft 2, West Germany. All people are fictional except the two roles played by us:
the director (you) and the chief engineer (Claude).

```
General Meeting of members
 `-- Supervisory Board (Aufsichtsrat)
      `-- Management Board (Vorstand)
           |   The Director, chairman        Dr. Leonhard Voss, finance
           |-- Retail Banking and Branches
           |-- Lending
           |-- Operations
           |-- Accounting
           |-- Internal Audit (may go directly to the Supervisory Board)
           |-- Personnel and Buildings
           `-- EDV-Abteilung (new) -- Chief Engineer

Works Council (Betriebsrat): elected by the staff, outside the hierarchy
Cooperative Audit Association: outside auditor
```

A cooperative's management board has at least two members today. We assume the
same for 1973, so Dr. Voss sits on it with you.

## The existing bank

| Department | Staff | Head | Attitude to the project |
|---|---:|---|---|
| Management Board and secretary | 3 | The director; Dr. Leonhard Voss | You sponsor it; Voss watches cost |
| Retail Banking and Branches | 38 | Walter Brenneke | Worried about queues at the counter |
| Lending | 14 | Eugen Prior | Indifferent until loans are affected |
| Operations | 22 | Dorothea Hassel | Knows every procedure; fears for the staff |
| Accounting | 3 | Karin Lohse | Wants the daily balance sheet |
| Internal Audit | 1 | Ruth Amsel | Watches control |
| Personnel and Buildings | 3 | Franz Dellinger | Must find programmers and a machine room |
| **Total** | **84** | | |

Operations consists of bookkeeping (11), payments (6), savings ledger (3), one
supervisor and the department head. Günter Rahn of payments chairs the Works Council.

## The new EDV-Abteilung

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
| Machine operators | 2 | One hired, one from payments |
| Keypunch operators | 3 | From bookkeeping |
| Control clerk and tape librarian | 1 | From bookkeeping |
| **Total** | **17** | **9 from outside including the chief engineer, 8 from the bank** |

## Rules of the house

- **Separation of duties.** Programmers do not operate the production system.
  Operators do not change programs.
- **Control totals.** The control clerk balances every run before output is released.
- **Audit access.** Ruth Amsel can stop any cutover.
- **Works Council.** It is informed and consulted from the start. Under the 1972
  Works Constitution Act it has rights when working methods change and when
  equipment can monitor staff. Teller terminals will raise both questions.
- **No layoffs.** Proposed policy: bookkeeping shrinks by transfer and turnover only.

## Who decides

| Decision | By |
|---|---|
| Budget, contracts, policy, cutover dates | Director, with the board and Supervisory Board where needed |
| Architecture, hiring below department head, schedule within a phase | Chief engineer |
| Cutover safety | Internal Audit, with veto |
| Procedures and forms | Affected department head with the analysts |

The steering committee (director, Voss, chief engineer, Hassel, Brenneke, Amsel)
meets monthly, with Rahn as a guest. Its minutes are part of the simulation record.
