# How money moves on current accounts

From January 1974 every posting on a current account exists singly, with its date and its kind. `tools/movements.py` makes them; `tools/month.py` keeps the totals.
**All wages, prices and shares below are assumptions of the simulation**, unless a source is named. They are chosen so that the balances of December 1973 stay believable.

To look at it: `python3 tools/movements.py 1974-01` shows a month, `python3 tools/movements.py 1974-01 ACCOUNT` one account. Neither changes anything.

## Private customers

- Each has fixed habits, drawn once from the account number: work, wage, employer, pay day, rent, check card, how much is usually left over.
- Wages come on the 15th, on the last business day, or on both. Half of the employers are our own customers: the wage leaves their account on the same day.
  Pensions come on the last business day, a Christmas bonus with the wage of November.
- Then the fixed payments: rent on the 1st, electricity and insurance, telephone on the 20th, loan instalments.
- The rest is spent: cash from the counter, mostly around pay day, eurochecks in shops, transfers for bills, travel money in summer. December is the dearest month, February the cheapest.
- Who has more than usual spends more, who has less saves.

## Business customers

- Twenty trades, each with its own season: the butcher and the shoe shop live on December, the roofer on summer, the country trader on seed and harvest.
- Shops pay in cash every day or every few days; workshops get transfers and checks.
- Out go wages, tax on the 10th, health insurance on the 15th, goods, rent, loan instalments and the owner's own money.
- About a fifth of the goods are bought from another customer of ours; both sides are then posted here.
- Engineering works, sawmill, clothing and shoe shops, haulier, country trader and printer partly buy or sell abroad. That is the work of the foreign department.

## Checks

| Kind | How it works here |
|---|---|
| Eurocheck with card | Guaranteed up to 300 DM ([since 1972](https://www.db.com/news/detail/20190501-der-papst-des-eurocheques-war-einer-von-uns?language_id=3)). We pay it even when the account is empty |
| Check for account only (*Verrechnungsscheck*) | Never paid in cash. Credited at once, subject to payment; without cover it is taken back two or three days later |
| Cash check (*Barscheck*) | Firms use it for the owner's money |

## What cannot be paid

A transfer, direct debit or check beyond the overdraft limit is not carried out. Wages, loan instalments and guaranteed checks are posted all the same.
From January to April 1974 firms could plan only up to 70% of their limit. That was a mistake and took about 11 million DM of overdrafts out of the books; from May it is 97%.

## A normal month

About 655,000 postings in January 1974, 680,000 in February: 80,000 on the busiest day, 20,000 on the quietest. 20,800 items were not paid in January and about 6,000 to 7,000 in other months;
January is higher because the new habits start on balances that did not know them.

## Not modelled

- Single postings are not stored. The same month always gives the same postings, because they come from the recorded seed.
- Foreign money is posted in DM; currencies and rates are still missing.
- One customer's bankruptcy does not pull others down.
- `WAGES` in the program needs a value for every new year.
