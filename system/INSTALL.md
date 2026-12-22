# Installing on a server

Facts for an automated installation, for example with Ansible. For daily use see
[README.md](README.md).

## Requirements

| | |
|---|---|
| System | Linux on x86-64 or 64-bit ARM. Tested on Ubuntu 24.04 (x86-64, in a container) and Debian 13 (Raspberry Pi 5) |
| Packages to run | `git python3 hercules tmux skopeo jq faketime tar ca-certificates` |
| Packages for terminals | `c3270`, or `x3270` with a graphical desktop; only where somebody sits |
| Hercules | Version 3.13, as packaged by Ubuntu and Debian. Hyperion 4 is not tested |
| Python | 3.12 and 3.13 tested, standard library only |
| Memory | About 20 MB for the emulator, plus Python; 512 MB free is plenty |
| Processor | About a fifth of one core, even when idle |
| Disk | About 250 MB at the start; allow 2 GB. DOS/VS, optional, downloads about 700 MB more |
| Root | Only for packages, systemd units and Caddy. The machine runs as an ordinary user |

**Outgoing connections, for installation only:** `github.com`, and Docker Hub
(`registry-1.docker.io`, `auth.docker.io` and its download hosts) or `mirror.gcr.io`, which is
tried when Docker Hub refuses. Docker itself is not needed.

## Ports

| Port | What | Listens on | Setting in `config/machine.conf` |
|---|---|---|---|
| 8760 | System page and print history, HTTP | 127.0.0.1 | `web_listen`, `web_port` |
| 3270 | Terminals, tn3270 | 127.0.0.1 | `listen`, `terminal_port` |

## Steps

| Step | Command | Repeatable because |
|---|---|---|
| 1. Packages | as above | |
| 2. User | an ordinary user with a home directory | |
| 3. Project | `git clone https://github.com/hanshuebner/bank370` | see the warning below |
| 4. Download VM | `./system/bankctl setup` as that user | does nothing if `system/vm/work/machine/disks` exists |
| 5. Services | `deploy/bank370.service` and `deploy/bank370-web.service`, with `BANK_USER` and `BANK_DIR` replaced | |
| 6. Caddy | `deploy/Caddyfile.example` | |

- **Never let the automation update or reset the project folder** (in Ansible's `git` module:
  `update: no`). Claude and the bank's programs write to it and commit from it.
- **Use one user for everything:** the services, Claude Code and your own terminal sessions.
  With another user, `bankctl` does not see the running machine.
- Setup needs no input. Every command returns 0 on success and something else on failure.
- After you change `machine.conf`, restart both services.

## Services

`bank370` starts VM and shuts it down properly. After a power cut it recovers by itself and
says so in the journal. `bank370-web` runs even when the mainframe is off. With the services
installed, use `systemctl start|stop bank370` rather than `bankctl start|stop`, or systemd
will show the wrong state.

The simulated date is read at start. Restart `bank370` after the story moves to a new day.

## Caddy

The pages are plain HTTP, read-only and have no login, so add one in Caddy. They work on a
name of their own and below a path; the path needs the redirect shown in the example.

**Terminals cannot go through Caddy.** tn3270 is not HTTP. From another computer use a tunnel:

```
ssh -L 3270:127.0.0.1:3270 SERVER
c3270 DIREKTOR@localhost:3270
```

Or set `listen` to an address of a private network. The connection is not encrypted and the
VM passwords are publicly known, so never open this port to the internet.

## What to back up

The project folder, including `system/work/`: it holds the disks and tapes, which are not in
git. Copy it while the machine is off. `./system/bankctl backup` makes such a copy in
`system/work/backup`; it does not delete old ones.

## How far this was tested

Tested on the Raspberry Pi 5: setup, the COBOL test, start, stop, web pages and recovery after
the emulator was killed.

Tested on Ubuntu: setup, start, stop and web pages as an ordinary user without a login; recovery after
the emulator was killed; Caddy 2.6 with a login and below a path. The services run
under systemd on the Raspberry Pi 5, set up by `roles/bank370` in the repository
`netzhansa-infra`; a reboot of the server has not been tried.
