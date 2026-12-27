<p align="center">
  <img src="docs/cover.jpg" alt="A knight in fluted armor sprints through the Boletarian Palace with the stamina bar full" width="100%">
</p>

<h1 align="center">Unlimited Stamina Out of Combat</h1>

<p align="center">
  <b>Run freely while nobody is fighting you. In a fight, nothing changes.</b><br>
  A mod for <i>Demon's Souls</i> (PS3) in the <a href="https://github.com/JonathanDC64/Soulbrandt">Soulbrandt</a> PC port
</p>

<p align="center">
  <a href="https://github.com/StarKillerChief/demons-souls-unlimited-stamina-out-of-combat/releases/latest"><b>⬇ Download</b></a> &nbsp;·&nbsp;
  <a href="#install">Install</a> &nbsp;·&nbsp;
  <a href="#what-was-tested">Tests</a> &nbsp;·&nbsp;
  <b>English</b> | <a href="README.pt-BR.md">Português</a>
</p>

---

## What it does

| | Out of combat | In a fight or against a boss |
|---|:---:|:---:|
| **Running** | **free** | normal cost |
| **Rolls, attacks, blocks** | normal cost | normal cost |

- An enemy that has not noticed you does not count as a fight.
- After a fight it takes a few seconds until running is free again.
- Out of fights the bar fills a little faster.
- The end of the bar moves by one point while running is free. That is normal.

> **Gameplay mod.** Soulbrandt keeps online play off while it is on.

## Install

**You need** Soulbrandt 0.2.0 or later, already set up with your own copy of the US version of the game (BLUS30443). Nothing else.

1. Download `Unlimited-Stamina-Out-of-Combat-1.0.1.zip` from [Releases](../../releases/latest) and extract **the whole zip**, best into the folder that holds `Soulbrandt.exe`.
2. Close Soulbrandt.
3. Open the folder `Unlimited Stamina` and double-click **`INSTALL.bat`**. It finds Soulbrandt, or asks you for its folder.

**To remove it,** close Soulbrandt and double-click **`REMOVE.bat`**. Or just turn it off in Soulbrandt's Mods window.

<details>
<summary><b>Windows says it protected your PC</b></summary>

Choose *More info*, then *Run anyway*. That is its usual notice for files without a paid signature. All the code is here to read.

</details>

<details>
<summary><b>With the Demon's Souls Mod Manager</b></summary>

Our [Mod Manager](https://github.com/StarKillerChief/demons-souls-mod-manager) lists this mod and installs it with one button. `Unlimited-Stamina-Mod-Manager.zip`, also in the Releases, is the file it uses. It holds only the differences: the mod is built on your PC from your own game. It does not work by itself in Soulbrandt.

</details>

## Safe for your game

- **Saves, the game's files and `Soulbrandt.exe` are never touched.**
- It adds one folder to Soulbrandt's mods folder and one line to `load_order.txt`. Removing takes both away.
- No administrator rights, no internet.
- Other mods stay as they are. If one that is on changes the same script files, that one comes first, and running still costs stamina in those worlds. The installer tells you which.

## What was tested

In the game (Soulbrandt 0.2.2, 30 frames a second), a sprint of about 5 seconds each, measured from the game's memory:

| Where | Stamina lost per second |
|---|:---:|
| Without the mod | 10.0 |
| **With it, nobody near** | **0.0** |
| With it, an enemy fighting you | 10.0 |
| With it, Phalanx's hall during the boss fight | 10.0 |
| **With it, the same hall after Phalanx is dead** | **0.0** |

With an enemy fighting you, a roll cost 20 points and an attack 25, the same as without the mod. After getting away from that enemy, running was free again.

**Seamless Co-op:** use version 1.0.1 or later, the same for everyone; 1.0.0 breaks it (a dead player stays down, with no message). The fix was tested in the game with the co-op script changes put in by hand: dying and coming back works in the Palace, the Tower of Latria and the Shrine of Storms. Running is free only if every player has the mod and nobody is in a fight.

**Not tested yet:** a real co-op session with two players, bosses other than Phalanx, every area of the game, other frame rates, a whole playthrough, and mods other than ours.

Found something odd? [Open an issue](../../issues/new).

## No game files here

This project holds only our own code. The installer makes the mod from your copy of the game. **Do not share the folder it makes**: it holds parts of the game. Share this page.

<details>
<summary><b>For developers</b></summary>

- `tools/install_mod.py` installs and removes, `tools/build_mod.py` makes the files, `tools/*.lua` is our script code.
- The installer has options: `INSTALL.bat --soulbrandt "<folder>" --game "<folder>" --lang en`.
- To build it over another mod that changes scripts: `python tools/build_mod.py "<USRDIR>" "<output>" --over "<the other mod>"`, then put `unlimited_stamina_over` above that mod.
- `python release/make_release.py <python-3.13.9-embed-amd64.zip> <output folder>` makes the release zip; it checks Python's SHA-256.
- `python tests/test_install.py <USRDIR>` tests install and remove in a temporary folder.

</details>

## Credits

- **StarKillerChief**: idea and direction.
- **[Soulbrandt](https://github.com/JonathanDC64/Soulbrandt)** by JonathanDC64: the PC port that makes this possible.
- Made with the help of AI (Claude, by Anthropic).

Our code is under the [MIT licence](LICENSE); see also [THIRD_PARTY.md](THIRD_PARTY.md). A free fan project with no link to FromSoftware, Sony, Atlus, Bandai Namco, Bluepoint or the author of Soulbrandt. *Demon's Souls* belongs to its owners. The picture above was taken in the game, only to show what the mod does.
