# Demonstration for the director

The program KONTO prints a list of 100 real accounts and then answers questions about them
at the terminal. Balances are those of the last month-end. It is a demonstration, not part of the savings system.

It is ready on the user ID CMSUSER. `system/month-end.sh` loads it after every month. To prepare it by hand:

```
python3 system/demo/deck.py > /tmp/demo.deck
./system/bankctl read /tmp/demo.deck CMSUSER
```

then at a terminal, logged on as `cmsuser`: `readcard *`, `cobol konto`.

## At the terminal

In the browser: https://bank370.netmbx.org/terminal/DIREKTOR. On the server: `./system/bankctl terminal DIREKTOR`.

| Type | What happens |
|---|---|
| Enter, with nothing typed | The VM/370 picture goes away; the corner says `CP READ` |
| `logon cmsuser`, then the password | `LOGON AT ...` appears; the corner says `VM READ` |
| Enter, with nothing typed | A welcome text, then `Ready;` |
| `auskunft` | The list goes to DRUCK1, and the program asks for an account number |
| `10000089` | A savings account at Mühlenstraße |
| `10000098` | Two digits swapped: the check digit catches it |
| `10762221` | A current account in Rodenau |
| `ende` | The program stops |
| `cp logoff` | You leave |

Anything typed while the picture is still there is lost. An empty screen with `CP READ`, or the answer
`restart`, means that you are not logged on yet: type the logon again.

When the corner says `MORE...`, press Clear (Esc in the browser, Ctrl-C in c3270). More numbers are on the list:
[Print history](https://bank370.netmbx.org/prints), DRUCK1, latest job.
