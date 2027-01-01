# CRT Scaler: Plan

A Windows app, written in Python, that moves a game to my CRT, makes it
borderless, sets the right resolution, and puts everything back when I'm done.

## How it works
1. Open the game or emulator
2. Open CRT Scaler, then pick the CRT, the game and the mode
3. Press Start: the CRT changes mode and the game fills it, borderless
4. Press Stop or the hotkey, or close the game or the app: everything goes back

## Resolutions
| Mode | Use |
|---|---|
| 240p @ 120 Hz | NES, SNES and other pixel games |
| 480p @ 120 Hz | N64, GameCube and other early 3D games |
| 768p @ 90 Hz | PC games, and the default to restore |

## Display
- [ ] Detect all monitors and choose which one is the CRT
- [ ] Detect the resolutions and refresh rates it supports
- [ ] Add the custom 240p @ 120 Hz mode (outside the app)
- [ ] Switch to the chosen mode temporarily
- [ ] If a mode fails, show an error and leave everything as it was
- [ ] Restore 768p @ 90 Hz

## Game window
- [ ] List running exes that have a visible window
- [ ] Choose the game to manage
- [ ] Make its window borderless
- [ ] Move it to the CRT and fill the screen
- [ ] On Stop, return the window to its original position, size and border

## App
- [ ] Main window: pick monitor, game and mode
- [ ] Start and Stop buttons
- [ ] Widescreen checkbox: keep 16:9 with black bars, or fill 4:3
- [ ] Global hotkey to stop and restore, even while in a game
- [ ] Remember the chosen CRT
- [ ] Save a profile per exe

## Always restore when
- [ ] I press Stop or the hotkey
- [ ] The game closes
- [ ] The app closes
- [ ] The app crashes or is force-closed

## Frame pacing
- [ ] Set the frame cap and VSync per game (emulator, game or Adrenalin)

## Maybe later
- [ ] Hide the modes I don't want in the Mode list
- [ ] Start automatically when a saved exe launches
- [ ] Set the frame cap from the app
- [ ] Capture and scale games that won't resize
- [ ] Package as an exe
