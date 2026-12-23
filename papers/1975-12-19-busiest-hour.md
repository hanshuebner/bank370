# The busiest hour at the counters

**From:** Irmgard Thole, chief engineer  **To:** Management Board, Internal Audit  **Date:** 19 December 1975

*Postings are counted from all vouchers of October and November 1975 (`tools/peak.py`). Marked **(assumed)**: how they spread over the day, the inquiries beside them, and how long a screen is taken.*

**The machine has to answer about one transaction a second. That is little. The tight spot is the number of screens: at the three large branches two screens are full in the busiest hour of an ordinary day.**

## What was counted

- Only what a customer does at the counter with cash or a savings book: 10,440 postings a day in all branches. Transfers and checks handed in still go to the evening run.
- Busiest hour: 22% of an ordinary day, 28% of a payday (assumed). A teller serves 40 customers an hour at most (assumed), so on the worst day people wait or come back.
- A screen is taken 20 seconds for each transaction, typing and answer together (assumed).

## Result

```
42 days, 1975-10-01 to 1975-11-28. Per hour; screens in use: at 20 seconds each
branch           tellers    day | postings inquiries screens | worst day             wanted/h served/h screens
Marktplatz             6   1057 |      233       123     2.0 |  1975-11-03      3273      916      240     2.1
Bahnhofstraße          6   1071 |      236       124     2.0 |  1975-11-03      3315      928      240     2.1
Villenviertel          6   1082 |      238       125     2.0 |  1975-11-03      3367      943      240     2.1
Handwerkerhof          5    704 |      155        83     1.3 |  1975-11-03      2104      589      200     1.8
Mühlenstraße           4    722 |      159        85     1.4 |  1975-11-03      2219      621      160     1.4
Neustadt               4    702 |      154        83     1.3 |  1975-11-03      2093      586      160     1.4
Nordring               4    680 |      150        80     1.3 |  1975-11-03      2103      589      160     1.4
Papierfabrik           4    701 |      154        83     1.3 |  1975-11-03      2143      600      160     1.4
Schlachthof            4    694 |      153        82     1.3 |  1975-11-03      2113      592      160     1.4
Rodenau                4    520 |      114        62     1.0 |  1975-11-03      1562      437      160     1.4
Kaltenborn             4    492 |      108        59     0.9 |  1975-11-03      1462      409      160     1.4
Wiesbach               4    504 |      111        60     0.9 |  1975-11-03      1508      422      160     1.4
Oberlinden             4    506 |      111        60     1.0 |  1975-11-03      1488      417      160     1.4
Tannroda               3    508 |      112        60     1.0 |  1975-11-03      1485      416      120     1.1
Eschenhain             3    494 |      109        59     0.9 |  1975-11-03      1435      402      120     1.1
BANK                  65  10440 |     2297      1230    19.6 |                           8868     2600    22.8
on the machine: 0.98 transactions a second in the busiest hour of an ordinary day, 1.14 on the worst day
```

"Screens" is how many are busy all the time. With two screens, 1.4 means that people already queue now and then; 2.0 means they always do.

## What follows

1. **For the calculation in January:** at most 1.1 transactions a second at the counters, plus the 14 screens of the head office; to be safe the machine is calculated for 3.
2. **Marktplatz, Bahnhofstraße and Villenviertel need a third screen,** or their tellers post only withdrawals at the screen. Decided in February with the estimate of response times. Handwerkerhof, the first branch in June, manages with two.
3. **After the wages** (3 November: three times an ordinary day) the tellers are the limit, not the machine.
4. **The load program** in spring uses these figures: an ordinary day, and a payday with every teller busy.
