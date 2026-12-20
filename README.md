# Shadow Kingdom · Rise of Knights

**Single-player tactical RPG** · Python 3.12 · pygame-ce 2.5.8 · v1.0 release candidate

![Shadow Kingdom title screen with a moonlit fortress](docs/images/menu.png)

One hero. Three lives across five chapters. Fight from the Forgotten Village to the Shadow King's castle. Spend gold on equipment between duels and decide when to attack, defend or spend mana on a class skill.

[Download source ZIP](https://github.com/MinMin6412/Shadow-Kingdom-Rise-of-Knights/archive/refs/heads/main.zip) · [Desktop releases](https://github.com/MinMin6412/Shadow-Kingdom-Rise-of-Knights/releases) · [Run from source](#run-from-source)

## Play on desktop

Look for a Windows or Linux **x64** archive under Releases → Assets. If no desktop archive is listed yet, use the source instructions below. Desktop packages include Python. Extract the whole folder and keep `_internal` beside the launcher.

| System | Launch |
| --- | --- |
| Windows | Open `ShadowKingdom.exe` |
| Linux | Open a terminal in the extracted ShadowKingdom folder and run `./ShadowKingdom` |

Choose **New Game**, select Warrior, Tanker, Assassin or Mage, and name your hero. Pick the first location on the map. Use the mouse to choose **Attack**, **Skill**, **Defend** or **Items**. Press **F11** to toggle fullscreen.

![A Warrior faces an enemy in the burning village](docs/images/battle.png)

| Choose a class | Plan your route |
| --- | --- |
| ![Warrior stats and Power Strike](docs/images/heroes.png) | ![Campaign map with five locations](docs/images/map.png) |

A defeat costs one life. Losing the third ends your campaign. Use **Save Game** on the map to keep progress between sessions. Packaged builds store saves in `.shadow-kingdom/saves` under your home folder. Source runs use the project's `saves` folder.

## Run from source

Install Python 3.12 and extract the source ZIP. Open a terminal in the folder containing `main.py`.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

**Ubuntu 24.04**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

If Ubuntu reports that ensurepip is unavailable, install `python3-venv` and repeat the steps. A graphical desktop is required for play.

## Inside the game

| Directory | Responsibility |
| --- | --- |
| `core/` | Game loop, team management, audio, settings and save slots |
| `combat/` | Turn order, enemy decisions, boss phases, equipment and campaign rules |
| `screens/` | Character creation, world map, story, shops and battles |
| `effects/` | Sprite animation, camera motion and environmental effects |
| `ui/`, `entities/`, `data/` | Interface components, characters and game data |

## Build and verify

Run **Actions → Build Shadow Kingdom → Run workflow** on main. Download the artifacts from the completed run. Unpack the outer artifact ZIP once to find the shareable archive. Test on the target desktop before attaching the inner archive to a release.

For a local build on x64 Windows or Linux, activate the virtual environment from above and run

```bash
python -m pip install pyinstaller==6.22.3
python desktop_entry.py --smoke-test
python build_desktop.py
```

The builder checks the packaged menu, hero selection, map, first battle, save/load and settings using a temporary profile before writing an archive to `dist/`. Check audio, fullscreen, input and campaign progression manually.

Review redistribution rights for artwork, fonts and audio before sharing builds. No blanket open-source license is asserted for bundled assets.
