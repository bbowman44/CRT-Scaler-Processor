# CRT Scaler

A Windows app, written in Python, that moves a game to a CRT monitor, makes it
borderless and sets the right resolution. When you're done, it puts everything
back.

> **Status:** planning. Nothing works yet.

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

## Plan
First get switching modes and restoring them working, then moving the game
window, then the hotkey and saved profiles. The full checklist is in
[plan.md](plan.md).
