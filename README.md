# AimAssist (screen-based)

A compact, screen-based aim-assist tool intended *only* for accessibility and single-player projects.

**Important:** Do not use this to cheat in other people's or multiplayer games.

## Features

- Detection modes: **color (HSV)** and **template matching**
- Toggle with **F1**, exit with **Esc** (uses `pynput` GlobalHotKeys)
- HSV calibration helper (click to sample; press `s` to save)
- Quick center-patch calibration (`c` in debug window)
- Configurable aim strength, FOV, movement caps, and thresholds

## Installation

Requires Python 3.8+ on Windows. Install dependencies:

```
pip install opencv-python numpy mss pyautogui pynput
```

> Note: `pynput` avoids needing admin for global hotkeys in most cases. If hotkeys conflict on your system, see Troubleshooting.

## Usage

- Color mode (default):
  ```
  python aim_assist.py --mode color
  ```

- Template mode (provide a template image):
  ```
  python aim_assist.py --mode template --template template.png
  ```

- Run calibration helper (click to sample HSV values):
  ```
  python aim_assist.py --calibrate
  ```

Controls:
- F1 — Toggle aim assist on/off
- Esc — Exit program
- Debug window: `c` quick-calibrates from center patch (color mode), `q` to quit window

## Creating an example template

A helper script `make_example_template.py` generates a simple template image (`template.png`) that you can use with template mode. Run:

```
python make_example_template.py
```

## Recommended settings

- `aim_strength`: 0.05–0.25 for subtle assistance
- `fov_radius`: set to how far from center to consider targets
- `movement_cap`: caps per-frame movement for safety

## Calibration

- Use `--calibrate` to sample multiple HSV points by clicking in the calibration window, then press `s` to save `hsv_config.json`.
- Alternatively, while running in color mode, press `c` to quick-sample a small center patch and save.

## Safety & Ethics

This tool is intended for accessibility or development of your own single-player game. Do **not** use it to gain unfair advantage in other people's or multiplayer games.

## Troubleshooting

- If hotkeys don't work: ensure no other program captures them and try running as administrator.
- If detection is noisy: adjust HSV ranges, use template mode, or tune morphological kernel sizes.

## GUI

A simple Tkinter GUI is included: run `python aim_assist_gui.py` to open a window that lets you start/stop the assist, switch modes, load a template, adjust strength/FOV/movement, and launch calibration.

## Packaging (Windows)

A helper build script `build_exe.bat` is included to create a single-file executable using PyInstaller. Steps:

1. Install PyInstaller: `pip install pyinstaller`
2. Run: `build_exe.bat` (from the project root)

A debug wrapper `build_exe_debug.bat` captures PyInstaller output to `pyinstaller_build_log.txt` for troubleshooting.

Troubleshooting tips:
- Run the debug build to capture logs and inspect for missing modules or data files.
- If the exe is flagged by antivirus: code-sign the executable (recommended) or add an exclusion in your AV tool for local testing.
- If your GUI uses OpenCV windows, remember to include `--windowed` only for GUI builds; for console debugging omit it.

Note: Building locally is required — I cannot build or sign executables for you.

## Tests

We include basic `pytest` unit tests for detection in `tests/`. To run locally:

```
pip install pytest opencv-python numpy
pytest -q
```

A GitHub Actions workflow is included to run tests on push/PR.


## License

MIT — see LICENSE file
