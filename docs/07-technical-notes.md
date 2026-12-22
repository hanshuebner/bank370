# Technical notes

What we learned while getting the machine to run. For whoever works on it next.

## VM/370

- User IDs of the distribution. On fresh disks the password is the same as the ID unless noted; the bank's machine
  has its own (`system/README.md`, Passwords): `CMSUSER`,
  `GCCCMS`, and `MAINT` with password `CPCMS`. `OPERATOR` is logged on at the console, 0009.
- Device addresses must exist in VM's own table (module DMKRIO). The usable ones are:

| Device | Addresses |
|---|---|
| Reader, punch | 00C, 00D |
| 1403 printer | 00E 00F 10E 10F 20E 20F 30E 30F |
| 3277 terminal | 010-016 (see below) 1C8-1CE 2C8-2CE 3C8-3CE |
| 3278 terminal, also used for 3277 | 0C0-0CF 1C0-1C6 |
| 3284 printer | 1C7 1CF 2C7 2CF 3C7 3CF |
| 3420 tape | 480-48F 580-58F |
| 3350 disk | from 140, 240, 340, 440, 540; 6A0-6BF, 6F0, 700-71F |
| 3330 disk | from 150, 250, 350, 630, 640 |

- VM stops during its start, without a message, when a terminal at 010-016 is connected. `bankctl start` connects those afterwards (`attach` at the emulator,
  `vary online` in VM). Tested on a copy in February 1974.
- When a terminal seems to hang, look for `MORE...` in the corner and press Clear.
- After a power cut VM says `NO WARM START DATA` and asks how to start. `bankctl start` answers
  CKPT, then FORCE, then COLD; the last one loses queued output. Still, always stop properly.
- On 2 May 1973 VM stopped one second after its start: `DMKPAG415E CONTINUOUS PAGING ERRORS FROM
  DASD 144`. The disks were sound and the next start worked. `bankctl start` now starts once more by itself.
- `cp force USER` takes about ten seconds to finish.
- Detach a tape in VM (`cp detach 181`) before taking it off the drive.

## COBOL under CMS

`cobol NAME`, `global txtlib cob360r`, `filedef ...`, `load NAME (clear`, `start`. The
compiler is the OS/360 one. A complete example is `system/test/zinstest.session`. The
`FCOBOL` command does not work: it needs the DOS/VS COBOL compiler, which we do not have.

This compiler does not know `SIGN IS TRAILING SEPARATE`. Punch a minus over the last digit
instead (`}` and `J` to `R`). When it finds an error it says nothing at the terminal and simply makes no
program: `type NAME listing` and look for `IKF...-E`.

## DOS/VS as a guest

The start-up dialogue is in `system/test/dosvs-guest.session`. Open: DOS says the printer at
00E is `CURRENTLY UNASSIGNABLE`, so its jobs cannot print.

## Hercules

- `toddrag 0.0001` makes the machine's clock run 10,000 times as fast, the most it accepts; `toddrag 1` is
  normal. VM passes every midnight correctly. CPU times shown by VM grow with the speed.
- Power, measured with a COBOL loop: at least 44 million instructions a second. A real Model 145 did
  about 0.3 million (from memory). So up to about 100 times clock speed nothing is lost.
- Test on a copy: 4 May to 4 June 1973 in 269 seconds, 31 midnights, no errors.
- VM measures itself every day from 9:00 to 17:00 and leaves one spool file a day for `MAINT`, class M. On 1 October 1973, 153 of them had
  filled the spool space and a card deck was lost (`SYSTEM SPOOL SPACE FULL; FILE PURGED`). `system/month-end.sh` purges the class every month.
- It accepts at least 2 MB of memory. In a start file `#` begins a comment, so commands to VM
  are given with `/`.
- `bankctl` runs it in a tmux session named `bank370`; its log is `system/work/machine.log`.

- A terminal typed `DIAL user` belongs to a program in that virtual machine, which drives it with its own channel programs
  (`system/counter-screen/bild.assemble`). The instruction `STNSM` is not available there; `SSM` is.
- COBOL starts a new page only with `WRITE ... AFTER POSITIONING 0 LINES`. A control character that the program
  puts into the line itself is printed as text.
- `readcard *` takes the oldest file. `cp order rdr NUMBER` first brings the right one to the front.

- One program can serve several terminals if it catches their interrupts itself (`HNDINT`). Otherwise CMS swallows a key pressed
  during its disk work. Masking the channel hangs the disk work.
- Before CICS was everywhere, many shops wrote such a monitor themselves. Ours keeps form, banking program and terminal handling
  apart, so that CICS could replace the last part. KICKS is a modern program in the style of CICS: at most a side demonstration.

## Planned next

1. Find the form guidelines of 1970; ask printers for prices.
2. Savings system: first loading from the ledger cards (conversion), balance list by branch, interest list for the savings books.
3. Own VM user IDs for the staff in place of the distribution's. SCHALTER is the first.
5. Counter screen: erase record files after a year.
4. A test script for SPARSUM; the steps are in `system/savings/README.md`.
