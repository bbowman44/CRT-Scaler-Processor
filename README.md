# CRT Scaler

A Windows app, written in Python, that moves a game to a CRT monitor, makes it
borderless and sets the right resolution. When you're done, it puts everything
back.

> **Status:** in development. Everything below works except the 16:9 option.

## How it works
1. Open a game or emulator and set it to windowed mode
2. Open CRT Scaler, then pick the CRT, the game and the mode
3. Press Start to play on the CRT
4. Press Stop or the hotkey, or close the game or the app, to put everything back

## Modes
- **240p @ 120 Hz:** NES, SNES and other pixel games
- **480p @ 120 Hz:** N64, GameCube and other early 3D games
- **768p @ 90 Hz:** PC games, and the default it returns to

These are for my monitor, a Sony Multiscan 200SF. The 240p mode is a custom
resolution that has to be added to Windows separately.

## Running it
You need Windows and Python 3.15 or newer. The only package to install is
`pywin32`, which lets Python work with Windows displays and windows:

```powershell
python -m pip install pywin32
```

Then start the app from this folder:

```powershell
python CRT-Scaler.py
```

## Tips
- **Use windowed mode.** The app refuses games that are minimized, fullscreen or
  already borderless.
- **Emulators:** after pressing Start, use the emulator's own fullscreen key (often
  F11 or Alt+Enter) to hide its menus. Leave fullscreen before pressing Stop.
- **Hotkey:** Ctrl + Alt + L starts and stops, even from inside a game. Choose your
  CRT and game in the app first. Press Change to use other keys.
- **Profiles** save a monitor, mode and game, so you can pick all three at once. Save as
  many as you like, and choose which three go on Ctrl + Alt + 1, 2 and 3.
- **Choosing a profile does not switch the screen.** Press Start or its hotkey after.
- **Game not in the list?** Open it first, then press Refresh.
- **Game won't move?** If it runs as administrator, run CRT Scaler as administrator.
- **If CRT Scaler is force-closed,** Windows restores the CRT, but the game stays
  borderless. Restart the game.
- **Display scaling:** only tested with every monitor at 100% in Windows.

## Adding the 240p mode
I added it with [Custom Resolution Utility (CRU)](https://www.monitortests.com/forum/Thread-Custom-Resolution-Utility-CRU).
These numbers are for my monitor, so check yours supports about 34 kHz horizontal
and 120 Hz vertical first.

| | Active | Front porch | Sync width | Back porch | Total |
|---|---|---|---|---|---|
| Horizontal | 640 | 16 | 96 | 48 | 800 |
| Vertical | 240 | 3 | 4 | 39 | 286 |

- Run CRU's `restart64.exe` or restart the PC afterward. All screens go black briefly.
- Use 640 wide, not 320. At 320 the signal is too slow for HDMI.
- Only pick the 120 Hz version. Windows may also list 240p at 60, 85 and 90 Hz, which
  can be out of range for the monitor.

## Plan
First get switching modes and restoring them working, then moving the game
window, then the hotkey and saved profiles. The full checklist is in
[plan.md](plan.md).
