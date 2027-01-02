# CRT Scaler: Plan

A Windows app, written in Python, that moves a game to my CRT, makes it
borderless, sets the right resolution, and puts everything back when I'm done.

## How it works
1. Open the game or emulator and set it to windowed mode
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
- [x] Detect all monitors and choose which one is the CRT
- [x] Detect the resolutions and refresh rates it supports
- [x] Add the custom 240p @ 120 Hz mode (outside the app)
- [x] Switch to the chosen mode temporarily
- [ ] If a mode fails, show an error and leave everything as it was
- [x] Restore 768p @ 90 Hz

## Game window
- [x] List running exes that have a visible window
- [x] Choose the game to manage
- [x] If the game is fullscreen or already borderless, warn me and don't start
- [x] Make its window borderless
- [x] Move it to the CRT and fill the screen
- [x] On Stop, return the window to its original position, size and border

## App
- [x] Main window: pick monitor, game and mode
- [x] Start and Stop buttons
- [x] One global hotkey to start and stop, even while in a game
- [x] Remember the chosen CRT
- [x] Save profiles with a monitor, mode and game, and put up to three on hotkeys

## Always restore when
- [x] I press Stop or the hotkey
- [x] The game closes
- [x] The app closes
- [x] The app crashes or is force-closed

## Frame pacing
- [ ] Set the frame cap and VSync per game (emulator, game or Adrenalin)

## Maybe later
- [ ] Widescreen checkbox: keep 16:9 with black bars, or fill 4:3
- [ ] Hide the modes I don't want in the Mode list
- [ ] Start automatically when a saved exe launches
- [ ] Set the frame cap from the app
- [ ] Capture and scale games that won't resize
- [ ] Package as an exe
