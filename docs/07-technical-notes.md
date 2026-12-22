# Technical notes

What we learned while getting the machine to run. For whoever works on it next.

## VM/370

- User IDs of the distribution, password the same as the ID unless noted: `CMSUSER`,
  `GCCCMS`, and `MAINT` with password `CPCMS`. `OPERATOR` is logged on at the console, 0009.
- Device addresses must exist in VM's own table (module DMKRIO). The usable ones are:

| Device | Addresses |
|---|---|
| Reader, punch | 00C, 00D |
| 1403 printer | 00E 00F 10E 10F 20E 20F 30E 30F |
| 3277 terminal | 010-016 1C8-1CE 2C8-2CE 3C8-3CE |
| 3278 terminal, also used for 3277 | 0C0-0CF 1C0-1C6 |
| 3284 printer | 1C7 1CF 2C7 2CF 3C7 3CF |
| 3420 tape | 480-48F 580-58F |
| 3350 disk | from 140, 240, 340, 440, 540; 6A0-6BF, 6F0, 700-71F |
| 3330 disk | from 150, 250, 350, 630, 640 |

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

- It accepts at least 2 MB of memory. In a start file `#` begins a comment, so commands to VM
  are given with `/`.
- `bankctl` runs it in a tmux session named `bank370`; its log is `system/work/machine.log`.

## Planned next

1. Check the form drafts against the banks' official guidelines. Then new forms are ordered.
2. Savings system: confirm the rules listed in the design of 18 April. The check digit routine
   exists already: `system/test/pruefz.cobol`, tested by `system/test/run-pruefz.sh`.
3. Own VM user IDs for the staff in place of the distribution's.
4. First program that reads accounts from a 3330 pack.
