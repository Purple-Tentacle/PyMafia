# PyMafia

A remake of the Commodore 64 game **Mafia** (Igelsoft, 1986) for the Linux terminal, written in Python.

Chicago, 1925. One to four players take turns at the same keyboard and work their way up from *Anfaenger* to *Chef der Unterwelt*: picking pockets, smuggling alcohol, squeezing shops for protection money, robbing banks, hiring a gang and fighting the police.

The game shows the C64's 40x25 character screen with its colour palette, border included. All game text is in German, as in the original.

## Requirements

- Python 3.8 or newer
- A terminal with UTF-8 support: 80x25 characters or more for the landscape picture, at least 40x25 for the narrow one
- The game itself needs only the standard library (`curses`)
- For sound: [pygame](https://www.pygame.org/) (`pip install pygame`, or `apt install python3-pygame` on Debian and Ubuntu). Without pygame or without an audio device the game runs silently. If `pip install pygame` fails because your Python version is too new for it, install `pygame-ce` instead; the game works with either.

Terminal cells are about twice as tall as they are wide, so from 80 columns on every game character is drawn two columns wide. That gives the picture the C64's landscape shape. Below 80 columns, or with `--schmal`, one column per character is used.

The size of the picture follows the terminal's font size: zoom the terminal (usually `Ctrl` `+`) until the 80x25 picture fills the window.

256-colour terminals get the closest match to the C64 palette. 8-colour terminals work with a reduced palette.

## Running

```bash
python3 mafia.py
```

| Option | Effect |
|---|---|
| `--save FILE` | Save game file (default: `mafia.sav` in the current directory) |
| `--seed N` | Fixed seed for the random number generator |
| `--schmal` | One column per character (40x25) instead of the landscape picture |
| `--grafik MODE` | How pictures are drawn: `auto` (default), `sixel`, `kitty` or `block` |
| `--bloecke MODE` | Block characters of the large map: `auto` (default), `sextant` or `viertel` |
| `--farben MODE` | Colours of block pictures: `auto` (default), `echt` (24-bit) or `256` |
| `--kein-ton` | Switch the sound off |
| `--tontest` | Check the sound: reports why there is none, or plays a few effects |
| `--ascii` | Use ASCII characters only, for terminals without Unicode |

## Windows and PowerShell

The game is written for Linux. From Windows there are three ways to play; none of them has been tested by the author yet.

- **Join a network game over SSH (no Python needed).** Windows 10 and 11 include an SSH client:

  ```powershell
  ssh -i $HOME\.ssh\your_key mafia@host
  ```

  Use Windows Terminal rather than the old console window, for the colours and block characters. There is no sound this way.

- **Run `mafia.py` in PowerShell.** Python for Windows has no `curses` module; the package `windows-curses` adds it:

  ```powershell
  pip install windows-curses pygame-ce
  python mafia.py
  ```

  `pygame-ce` is the community edition of pygame and is used the same way. Plain `pygame` has no ready-made package for recent Python versions on Windows (3.14, for example) and then fails to build.

  This should cover local play and `--connect` (with sound). Colours, some box characters and key handling may differ; try `--ascii` if the picture looks wrong. Hosting (`--server`) and the forced-command side (`--client`) do not work on Windows, because they use a Unix socket.

- **Use WSL.** Inside the Windows Subsystem for Linux everything runs as on Linux, including the host.

## Online multiplayer

One Linux machine runs the game as host. Players log in over SSH, and each player's SSH key decides who they are. Everyone sees the same screen; the host accepts keys only from the player who is being asked. That is normally the player whose turn it is, but also the defender in a gang war, the victim of a prison brawl, and a freed prisoner naming their payment.

### Setting up the host

1. Create a dedicated account, for example `mafia`, and copy `mafia.py` into its home directory.
2. Add one line per player to `~mafia/.ssh/authorized_keys`. The forced command names the player, and `restrict` denies a shell, port forwarding and everything else:

   ```
   restrict,pty,command="python3 /home/mafia/mafia.py --client tony" ssh-ed25519 AAAA... tony
   restrict,pty,command="python3 /home/mafia/mafia.py --client al" ssh-ed25519 AAAA... al
   ```

   Player names may be up to 13 characters and must differ.
3. Start the host as that user and keep it running, for example in `tmux` or as a systemd service:

   ```bash
   python3 mafia.py --server
   ```

The host has no screen of its own; it logs connections to standard output. It needs neither `curses` output nor pygame.

| Host option | Effect |
|---|---|
| `--zeit SEC` | Idle seconds after which a turn ends (default 30) |
| `--wartezeit SEC` | Seconds to wait for a disconnected player before they sit out (default 120) |
| `--socket PATH` | Unix socket between host and players (default `~/.mafia.sock`); must match on both sides |
| `--spiele DIR` | Directory for the stored games (default `spiele` in the directory the host was started from) |

### Joining

Without installing anything (no sound, because SSH carries no audio):

```bash
ssh mafia@host
```

With `mafia.py` installed locally, which also gives you sound:

```bash
python3 mafia.py --connect mafia@host
```

`--schluessel FILE` selects the private key and `--port N` the SSH port; settings in `~/.ssh/config` work as usual. Each player's picture follows their own terminal size. Leave with `Ctrl` `C`.

### How a network game runs

- **Server menu:** the first player to connect gets a menu with four entries: list the stored games, create a new game, continue a stored game, delete a game. The host keeps up to nine games, each under a name typed in when it is created, and runs one of them at a time.
- **New game:** that player types the game's name, chooses the end year, the score weight and how the starting values are set, decides whether the original's negative-number loopholes stay open, and starts the game with `Enter` once everyone is in the lobby (up to four players). Each player then enters their gang name and stops their own dice.
- **Back to the menu:** during a game, the player who opened it sees `5 - Servermenue` in their turn menu. Choosing it saves the game and returns everyone to the server menu, where `5` goes straight back. If that player is not part of the game, the game's first player gets the entry instead.
- **Handover:** if the player at the server menu disconnects, the next connected player takes over.
- **Status line:** below the picture, `+name` is connected, `-name` is missing, `xname` has been removed, and `>` marks who is being asked. `ZEIT n` is that player's remaining idle time. Names are written out when the line fits and shortened only as far as needed.
- **Turn timer:** the clock runs only while the game waits for you and restarts with every key press. At zero, open questions are answered with no or 0, a running fight counts as given up, and your turn ends.
- **Disconnects:** the game pauses and shows whom it is waiting for. After the waiting time the player sits out that turn; on later turns they are skipped at once. A player who logs in again with their key simply continues. After ten skipped turns in a row the player is removed from the game.
- **Nobody connected:** the game stands still. No waiting time runs, nobody sits out and no month passes until a player logs in again.
- **Saving:** the host saves the running game at every turn. After a restart it is in the list and can be continued from the server menu. A finished game is removed from the list. A save file from before the server menu existed (`mafia.sav`) is taken over once as `altes spiel`.

The online mode has been tested with scripted clients over the local socket, not yet over a real SSH connection.

## Controls

| Key | Where | Action |
|---|---|---|
| `N` / `L` / `Q` | Title screen | New game / load game / quit |
| `1`–`6` | Turn menu | Overview, walk the city, gang war, next player, save, quit |
| `G` | Turn menu | Switch the picture mode |
| `W` `A` `S` `D` or arrow keys | City map | Walk; step onto a door to enter |
| `M` | City map | Back to the turn menu |
| `L` | City map | Legend of the map symbols |
| `W` `A` `S` `D` or arrow keys | Fight | Move the active gangster one cell |
| `Enter`, then a direction | Fight | Shoot in that direction |
| `Space` | Fight | Pass |
| `Q` | Fight | Give up (asks for confirmation) |
| `1` `2` `3` | Safe-cracking | Turn one of the three code wheels |
| `J` / `N` | Prompts | Yes / no |

### Map symbols

| Symbol | Location |
|---|---|
| `M` | Hideout (motel) |
| `P` | Pub |
| `W` | Weapon shop |
| `A` | Car dealer |
| `K` | Loan shark |
| `C` | Casino |
| `S` | Shop (protection money) |
| `U` | Subway station |
| `R` | Railway station |
| `$` | Bank / post office |
| `#` | Police headquarters |
| `B` | Blueten-Eddie (forger) |

A blue `G` (cash transport) or a red `B` (mayor) appears on the map after the matching tip from a barkeeper.

## How a game works

At the start you choose the year the game ends (1928–1978), the score weight (0.1–2) and the number of players. Each player then names their character and gang and stops three running dice for strength, intelligence and brutality.

A question at setup decides how the starting values are set:

1. every player rolls their own, as in the original
2. the first player rolls once and everyone gets those values
3. everyone gets 30 / 30 / 30
4. the values are typed in (10–99 each) and apply to everyone

With 2 to 4, every player also starts with the same capital, drawn once from the original's 5000–7000 $ range.

Every turn is one month. Movement points depend on your vehicle, and entering a building costs extra. Crimes raise your score, the score sets your rank, and a higher rank unlocks more: tips and jobs in the pub, your own gang, bank jobs, better weapons. It also brings roadblocks and tougher police.

The player with the most points at the end year wins. The game ends early when a player reaches the top rank and has both robbed the cash transport and killed the mayor.

## Relation to the original

Taken from the original's BASIC program and data files:

- rules, formulas, probabilities, prices, ranks, weapons, vehicles and the 30 recruitable gangsters
- the city map with its 41 doors
- the 8 combat arenas and the computer opponent's behaviour
- the pictures and the sound effects (see below)
- the original's quirks, which are kept on purpose (for example, intelligence is set to "value OR 30" at setup, and some prompts accept negative numbers)

Different from the original:

- The German screen texts are newly written. Names of ranks, weapons, vehicles and gangsters are unchanged.
- The safe-cracking clicks are also shown as text, so the safe can be cracked without sound.
- In terminals smaller than 160x50 characters, doors are shown as letters instead of the original's icons. The colours of the location screens were chosen for this remake.
- Movement uses `WASD` or the arrow keys.
- Save and load were added; the original had no save game.
- Online multiplayer was added; the original is hot-seat only.
- Equal starting values for all players are optional; the original always rolls per player.

## The large city map

In a terminal of at least 160x50 characters the city map is drawn from the original's character set: every map square becomes four characters wide and two high, so the original icons for the doors, the dotted streets, the railway tracks and the walking figure appear as on the C64. Reduce the font size until the terminal reports 160 columns and 50 rows or more; a full-screen window usually gets there. In smaller terminals the map keeps its simple form with letters for the doors.

The map is built from block characters:

- **Sextants** (two by three points per character) keep 8x6 of each icon's 8x8 points. They are used automatically in Alacritty, kitty, foot, WezTerm and Ghostty, which draw these characters themselves.
- **Quarter blocks** (two by two) keep 8x4 and work with every font. They are used everywhere else.

`--bloecke sextant` or `--bloecke viertel` forces one of them. Colours follow `--farben`, as for the pictures. The large map needs a terminal with 256 colours and is not available on Windows.

## Pictures

The game contains the original's 15 pictures: one for each kind of location (the railway station has none), the cash transport, the mail train, the victory screen and the title. As in the original, a picture fills the screen until a key is pressed.

How they are drawn depends on the terminal:

- **True pixels** (160x200, as on the C64) in terminals that support Sixel graphics or the Kitty graphics protocol. The game asks the terminal at start-up.
- **Quarter-block characters with blended colours** everywhere else: 160x50 points in the landscape picture and 80x50 in the narrow one. Every quarter of a character gets the average colour of the picture points it covers, and each character uses the two colours and the pattern that come closest. Shaded areas turn into smooth mixed tones; fine detail is softened.

  The blended colours are written as 24-bit colours when the terminal announces true-colour support (`COLORTERM=truecolor`, or a `TERM` naming Alacritty, kitty, foot, WezTerm or Ghostty), otherwise as the nearest of the terminal's 256 colours, which is visibly rougher. `--farben echt` or `--farben 256` overrides the choice; over SSH, where `COLORTERM` usually does not arrive, `--farben echt` may be needed. On terminals with fewer than 256 colours, and on Windows, a simpler two-colour conversion in the C64 palette is used.

`--grafik block`, `--grafik sixel` or `--grafik kitty` force one method; the default is `auto`. The pixel methods have been checked by decoding what the game sends, not yet in real terminals, so use `--grafik block` if the picture looks wrong.

The line `BILDER: ... [G]` in the turn menu switches between the original's three modes with the `G` key (`F1` in the original):

- `ALLE REIN!`: a picture on every visit
- `NUR NEUE...`: only on the first visit to each kind of location (the default)
- `PER ABFRAGE`: the game asks each time

In network games every player's own terminal decides how the pictures are drawn.

The original's character-graphic screens (the wanted poster and the safe) are not reproduced; the remake draws its own.

## Sound

The original plays its effects with small machine-code routines that write directly to the C64's SID sound chip. The game contains the register writes of those routines with their exact timing, and a small SID model (triangle, sawtooth and noise waveforms, envelopes, master volume) turns them into samples at start-up. The effects are played at the same points as in the original:

- the jingle at the start of each player's turn
- one effect per weapon when a shot reaches its target
- the two different clicks of the safe's code wheels, and the alarm when the safe-cracking fails

The SID model is a simplification of the real chip, so the effects are close to the original rather than identical. The original's eleventh effect is not included because the game never plays it.

## Known quirks of the original

These come from the original program and are kept on purpose:

- **Rent:** the last paid month does not count. At the start of each turn the game subtracts one paid month; when the counter reaches zero, furniture worth 200-299 $ is impounded and the counter is set back to one, so this repeats every month. Renting for one month therefore leads to impounding on the very next turn. Pay the rent for several months at the same hideout ("die Miete bezahlen") to stop it.

The remake has been tested with scripted random input, not against the original in play, so differences in balance are possible.

## Credits

*Mafia* was created and published by Igelsoft in 1986. This is an unofficial fan remake and is not affiliated with the original authors. The embedded pictures, sound data, map, arena and gangster data originate from the original game and remain the property of their respective owners.

The original's decompiled BASIC listing and extracted data were taken from the research material in [jdamboeck/mafia-engine](https://github.com/jdamboeck/mafia-engine).
