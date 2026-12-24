# The machine room

An emulated IBM System/370 Model 145 running VM/370. Tested on Ubuntu 24.04 (x86-64).

## Set up on a Linux computer

```
sudo apt-get install hercules tmux skopeo jq faketime c3270 x3270
git clone https://github.com/hanshuebner/bank370
cd bank370
./system/bankctl setup      # once; downloads VM/370
./system/bankctl start
```

For a server with Ansible, systemd and Caddy, and all requirements, see [INSTALL.md](INSTALL.md).

## Use it

| To | Do |
|---|---|
| Sit at a terminal | `./system/bankctl terminal PROG1`, or any tn3270 program: host `PROG1@localhost`, port 3270 |
| See the whole system, with every device and branch | http://localhost:8760/ |
| See all print history | http://localhost:8760/prints or `./system/bankctl prints` and `show DRUCK1 3` |
| See devices and who is connected, as text | `./system/bankctl status` |
| Try the planned network too | `./system/bankctl start --all` |
| Hand in a card deck | `./system/bankctl read FILE USERID` |
| Watch or use the machine's console | `./system/bankctl console` (leave with Ctrl-B, then D) |
| Switch off properly | `./system/bankctl stop` |

At a terminal press Enter first, so that the picture goes away, then `logon cmsuser`; VM asks for the password (`system/work/vm-passwords`). When the corner says `MORE...`,
press Clear (Pause in x3270, Ctrl-C in c3270). `cp logoff` ends the session.

To print: `print FN FT`, then `cp close 00e`. `cp spool 00e class d` first sends it to
DRUCK3; A is DRUCK1 and B is DRUCK2.

## Devices

`config/machine.conf` lists every device with the day it is installed and the element it
hangs on. The machine grows as the simulated date advances: `start` switches on only what
is installed by then. The system page is in German. It shows what each device is doing, planned ones greyed out, and explains each one when you point at it. A click opens a terminal or shows a printer's paper. It can
show the network as it will be on a later date. The dates after today are plans.

Channels, control units, cluster controllers, lines, modems and the small 3284 printers are shown but not emulated.
VM sees each terminal as if it were attached directly.

## Tapes

```
./system/bankctl tape new 10                      # ten scratch tapes
./system/bankctl tape mount BAND1 B00001 ring     # ring = may be written
./system/bankctl console /attach 480 to CMSUSER as 181
```

In CMS: `tape dump FN FT`, `tape wtm 2`, `tape rew`, `tape load FN FT`, then `cp detach 181`.
Then `./system/bankctl tape unmount BAND1` and
`./system/bankctl tape note B00001 "Contents" 1983-12-31 "Marktplatz vault"`. A tape gets no
write ring until its keep date has passed. What we keep and for how long is in
[the storage plan](../docs/06-storage-and-backup.md).

To use terminals from other computers set `listen = 0.0.0.0`, or better, use an SSH tunnel. The traffic is not
encrypted, so do this only on a network you trust.

## Terminals on the page

`/terminal/NAME` is a real 3270 screen in the browser, for everybody who is let in to the page and for every terminal that
is installed. `web_terminals` in `config/machine.conf` can limit it to some names. The forms are at `/forms`. The browser draws the screen
(`terminal.html`, `terminal.js`); `web3270.py` holds the line to the machine and fixes which terminal it is. A line
ends when the page is closed, or when nobody has typed for half an hour.

`/watch` shows all terminals where the imitated staff or our own programs sit, `/watch?t=G1K1` one of them, live and only to look at (decision 91). `kasse/watch.py` answers for the
programs at a socket (`work/watch/`), nothing is sent to the machine for it. Fields that a 3277 would not show are blanked there. Sessions of people are not shown.

## Passwords

Since 1 June 1973 the VM passwords are our own. They are in `system/work/vm-passwords`, not in git; lines with
`disk` are for linking to other users' disks. The night backup includes that file. To change them again: move
the list away, then

1. As MAINT: `cp spool 00d off class p cont`, `punch sixpack direct a`, `cp link autolog1 191 391 rr` (the disk
   password for reading; in the first list it is called ALL), `access 391 z`, `punch profile exec z`, `cp spool 00d nocont close`, `release z (det`.
2. `python3 system/vm-passwords.py system/work/cards/STANZER1.punched DECK`, then `bankctl read DECK MAINT`.
3. As MAINT: `cp order rdr NUMBER`, `readcard *`, `direct newpass (edit` as a check, link AUTOLOG1's 191 for writing and copy
   `autoprof exec a` over `profile exec z`, copy `newpass direct a` over `sixpack direct a`, `direct newpass`.
   Erase NEWPASS and AUTOPROF. Without AUTOLOG1's new file, CPWATCH and CMSBATCH do not start.

Empty `STANZER1.punched` of old lists before step 1. The test suites use fresh disks with the passwords of the distribution.

## Good to know

- The machine runs without a break. Its clock is never set, but it can run fast: after the
  simulated date moves on, `bankctl advance` lets the machine live through the days until it
  reaches 07:30 of the new date. A month takes about five minutes at 10,000 times speed.
- `bankctl advance 100` is for days on which programs have work to do. At 100 times speed the
  emulator still does as much in a virtual second as a real Model 145; a month then takes seven hours.
- It refuses while somebody is at a terminal. In between, the clock runs at normal speed, so the
  machine can be ahead of the story. It never goes back.
- **The director's clock** (decision 90): on the system page or with `bankctl clock pause | go SPEED | until "YYYY-MM-DD HH:MM" | until never | release`.
  `system/work/clock-control.json` holds the wish, `bankctl keeper` turns the clock (started with the machine, log `system/work/keeper.log`);
  the page's server can only read and asks the keeper through `system/work/clock.sock`. A pause is a clock a thousand times too slow: jobs and terminals go on,
  the time stands still (36 seconds in ten hours). While OS/360 runs evenings the clock keeps its normal speed, at open counters it runs at most 100 times as fast.
- **A month on the machine** is `system/run-month.sh YYYY-MM PREV` (`SIDE=1`: savings side by side). It never goes past a stop. If the stop is known, that day is
  played at the terminals from the morning on; if the clock is paused while the days fly past, the evenings before that day are posted and the counters
  catch up to that minute while the time stands still. At a speed of 20 or less every day is played. `kasse/replan.py` makes the tapes and cards anew for that; what
  is posted already must come out the same. If the nightly backup switches the machine off during a paused day, the counters open again and go on where they were
  (written, not yet seen in practice).
- A restart is needed only after a fault, for the nightly backup, and to connect new devices. The
  clock goes on from where it stopped.
- Disks live in `system/work/disks` and are not in git. `bankctl backup` copies them.
- Print history is in `runs/prints/`, one folder for each printer.
- `test/run.sh` and `test/run-dos.sh` prove COBOL under VM and DOS/VS under VM. The second
  needs `vm/fetch-dos.sh` first (about 700 MB). They use
  their own fresh disks and port 3270, so stop the machine first.
- The VM and DOS versions are later than 1973. We avoid features that did not exist yet.
- The six VM system disks are type 3350, which came after 1973, because this VM is delivered
  that way. All bank data goes on 3330 drives.
- The disk packs, tapes and VM users' files exist only on this computer. Git holds the
  tape catalogue and the print history, but not the tapes themselves.

## Open

- DOS/VS starts and runs a job under VM, but cannot use its printer yet.
- We have a COBOL compiler for CMS and none for DOS.
- User IDs are still those of the VM distribution.
