# The machine room

An emulated IBM System/370 Model 145 running VM/370. Tested on Ubuntu 24.04 (x86-64).

## Set up on a Linux computer

```
sudo apt-get install hercules tmux skopeo jq faketime c3270 x3270
git clone -b claude/dazzling-goodall-oppgn5 https://github.com/hanshuebner/sixties-bank
cd sixties-bank
./system/bankctl setup      # once; downloads about 900 MB
./system/bankctl start
```

## Use it

| To | Do |
|---|---|
| Sit at a terminal | `./system/bankctl terminal PROG1`, or any tn3270 program: host `PROG1@localhost`, port 3270 |
| See all print history | http://localhost:8081/ or `./system/bankctl prints` and `show DRUCK1 3` |
| See devices and who is connected | `./system/bankctl status` |
| Hand in a card deck | `./system/bankctl read FILE USERID` |
| Watch or use the machine's console | `./system/bankctl console` (leave with Ctrl-B, then D) |
| Switch off properly | `./system/bankctl stop` |

At a terminal press Enter, then `logon cmsuser cmsuser`. When the corner says `MORE...`,
press Clear (Pause in x3270, Ctrl-C in c3270). `cp logoff` ends the session.

To print: `print FN FT`, then `cp close 00e`. `cp spool 00e class d` first sends it to
DRUCK3; A is DRUCK1 and B is DRUCK2.

## Devices

`config/machine.conf` lists every terminal, printer, card and tape device. Add a line and
restart. Each terminal has its own name; connecting by name always gives that device.

To use terminals from other computers set `listen = 0.0.0.0`. The traffic is not
encrypted, the print history has no password, and the VM passwords are the well-known
defaults, so do this only on a network you trust.

## Good to know

- The machine's date is the simulated date from `sim/clock.json`, from 07:30 onwards.
- Disks live in `system/work/disks` and are not in git. `bankctl backup` copies them.
- Print history is in `runs/prints/`, one folder for each printer.
- `test/run.sh` and `test/run-dos.sh` prove COBOL under VM and DOS/VS under VM. They use
  their own fresh disks and port 3270, so stop the machine first.
- The VM and DOS versions are later than 1973. We avoid features that did not exist yet.

## Open

- DOS/VS starts and runs a job under VM, but cannot use its printer yet.
- We have a COBOL compiler for CMS and none for DOS.
- User IDs and passwords are still those of the VM distribution.
