# Demonstration for the director, 2 May 1973

The program KONTO prints a list of 100 real accounts and then answers questions about them
at the terminal. Balances are those of 30 April. It is a demonstration, not part of the savings system.

It is ready on the user ID CMSUSER. To prepare it again:

```
python3 system/demo/deck.py > /tmp/demo.deck
./system/bankctl read /tmp/demo.deck CMSUSER
```

then at a terminal, logged on as `cmsuser`: `readcard *`, `cobol konto`.

## At the terminal

`./system/bankctl terminal DIREKTOR`, on the server.

| Type | What happens |
|---|---|
| Enter, then `logon cmsuser cmsuser`, then Enter once more | You are logged on |
| `auskunft` | The list goes to DRUCK1, and the program asks for an account number |
| `10000089` | A savings account at Mühlenstraße |
| `10000098` | Two digits swapped: the check digit catches it |
| `11176091` | A current account in Rodenau |
| `ende` | The program stops |
| `cp logoff` | You leave |

When the corner says `MORE...`, press Clear (Ctrl-C in c3270). More numbers are on the list:
[Print history](https://bank370.netmbx.org/prints), DRUCK1, latest job.
