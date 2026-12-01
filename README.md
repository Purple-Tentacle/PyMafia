# PyMafia

A remake of the Commodore 64 game **Mafia** (Igelsoft, 1986) for the Linux terminal, written in Python.

Chicago, 1925. One to four players take turns at the same keyboard and work their way up from *Anfaenger* to *Chef der Unterwelt*: picking pockets, smuggling alcohol, squeezing shops for protection money, robbing banks, hiring a gang and fighting the police.

The game shows the C64's 40x25 character screen with its colour palette, border included. All game text is in German, as in the original.

## Requirements

- Python 3.8 or newer
- A terminal with UTF-8 support: 80x25 characters or more for the landscape picture, at least 40x25 for the narrow one
- The game itself needs only the standard library (`curses`)
- For sound: [pygame](https://www.pygame.org/) (`pip install pygame`, or `apt install python3-pygame` on Debian and Ubuntu). Without pygame or without an audio device the game runs silently.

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
| `--kein-ton` | Switch the sound off |
| `--ascii` | Use ASCII characters only, for terminals without Unicode |

## Controls

| Key | Where | Action |
|---|---|---|
| `N` / `L` / `Q` | Title screen | New game / load game / quit |
| `1`–`6` | Turn menu | Overview, walk the city, gang war, next player, save, quit |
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

Every turn is one month. Movement points depend on your vehicle, and entering a building costs extra. Crimes raise your score, the score sets your rank, and a higher rank unlocks more: tips and jobs in the pub, your own gang, bank jobs, better weapons. It also brings roadblocks and tougher police.

The player with the most points at the end year wins. The game ends early when a player reaches the top rank and has both robbed the cash transport and killed the mayor.

## Relation to the original

Taken from the original's BASIC program and data files:

- rules, formulas, probabilities, prices, ranks, weapons, vehicles and the 30 recruitable gangsters
- the city map with its 41 doors
- the 8 combat arenas and the computer opponent's behaviour
- the sound effects (see below)
- the original's quirks, which are kept on purpose (for example, intelligence is set to "value OR 30" at setup, and some prompts accept negative numbers)

Different from the original:

- The German screen texts are newly written. Names of ranks, weapons, vehicles and gangsters are unchanged.
- No pictures. The safe-cracking clicks are also shown as text, so the safe can be cracked without sound.
- Doors are shown as letters instead of the original's custom icons, and the colours of the location screens were chosen for this remake.
- Movement uses `WASD` or the arrow keys.
- Save and load were added; the original had no save game.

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

*Mafia* was created and published by Igelsoft in 1986. This is an unofficial fan remake and is not affiliated with the original authors. The embedded map, arena and gangster data originate from the original game and remain the property of their respective owners.

The original's decompiled BASIC listing and extracted data were taken from the research material in [jdamboeck/mafia-engine](https://github.com/jdamboeck/mafia-engine).
