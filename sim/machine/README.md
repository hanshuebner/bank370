# Measurements of the machine

Once a month since October 1975 (decision 60), written by `tools/measure.py`; May to September 1975 were added from the old listings.

- **Times** are seconds on our emulated machine. A real Model 145 is much slower, above all because of its disks. The figures show how the load grows, not how long the operators wait.
- **Packs:** cylinders in use on the four packs of OS/360 (job `qplatz`), after the last evening of the month.
- **Storage:** the largest program step of the current accounts. The machine itself has 2 MB, OS/360 is given 8 MB of virtual storage by VM.
- **Every run by itself** (decision 65): `runs.csv`, written by the same program each month; quarter's and year's runs have lines of their own. May to November 1975 were taken from the old listings.
- **Times of a real Model 145:** `python3 tools/runtimes.py estimate [YYYY-MM]` for the runs, `nights` for the five kinds of night and the planned stages (`nights-145.csv`). Technical data and sources: `devices.csv`; what is planned and assumed: `scenarios.csv`. Explained in `papers/1976-01-02-run-times.md`.
