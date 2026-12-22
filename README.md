# sixties-bank

A simulation of a West German regional retail bank that moves from paper ledgers to its
first computer, an IBM mainframe running VM. The bank, its people and its
customers are fictional. The software is real and has to run on an emulated
mainframe (Hercules).

| Document | Contents |
|---|---|
| [docs/01-setting.md](docs/01-setting.md) | The city, the bank, how it works on paper, its finances |
| [docs/02-organisation.md](docs/02-organisation.md) | Departments, key people, the new EDP department |
| [docs/03-history-check.md](docs/03-history-check.md) | When VM was available and what that does to the start year |
| [docs/04-framework-and-plan.md](docs/04-framework-and-plan.md) | How time and records work, technical direction, phases, demonstrations |
| [docs/05-decisions.md](docs/05-decisions.md) | What the director has decided, and assumptions still open to objection |

**Simulated date: 2 April 1973.** Start with the
[report for March](papers/1973-03-30-monthly-report.md).

| Path | Contents |
|---|---|
| `papers/` | Reports, minutes and proposals from inside the bank |
| `sim/` | All records of the simulated world |
| `system/` | The emulated mainframe: [how to set it up and use it](system/README.md) |
| `tools/` | Programs that create and run the simulation |

`python3 tools/check.py` verifies that the books balance.

To visit the bank as a customer, type `/counter` in Claude Code.
