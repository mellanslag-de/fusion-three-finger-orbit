# Fusion Three-Finger Orbit

An add-on for **Autodesk Fusion on the Mac**: move three fingers on the trackpad to orbit the view. No need to hold Shift.

[Deutsche Anleitung](README.de.md)

## Features

- Orbits only while Fusion is frontmost and the pointer is over the canvas, not over toolbars, palettes or dialogs.
- Follows your Fusion preference for constrained or free orbit.
- Leaves Shift orbiting and gestures with two, four or five fingers alone.
- Reads built-in trackpads and the Magic Trackpad.

## Install

1. Save your open designs.
2. Clone this repository into Fusion's add-ins folder:

   ```bash
   git clone https://github.com/mellanslag-de/fusion-three-finger-orbit.git "$HOME/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns/FusionThreeFingerOrbit"
   ```

   Without Git: choose **Code → Download ZIP**, unpack it, rename the folder to `FusionThreeFingerOrbit` and move it into the `AddIns` folder shown above. The folder must have exactly this name.
3. Restart Fusion. The add-in is set to start with Fusion.

If it is not running, start it in Fusion under **Utilities → Scripts and Add-Ins**.

**Recommended:** if macOS switches spaces while you orbit sideways, open **System Settings → Trackpad → More Gestures** and set **Swipe between full-screen applications** to four fingers.

## Settings

Edit these values at the top of `FusionThreeFingerOrbit.py`, then stop and start the add-in:

| Value | Meaning |
|---|---|
| `SPEED` | Orbit speed (default `4.0`) |
| `INVERT_HORIZONTAL` | Reverse the horizontal direction |
| `INVERT_VERTICAL` | Reverse the vertical direction |

## Uninstall

Stop the add-in in Fusion and delete the `FusionThreeFingerOrbit` folder.

## Good to know

- The add-in reads the trackpad through Apple's **private** `MultitouchSupport` framework. A macOS update can break it.
- Finger positions are processed in memory only. The add-in stores nothing and makes no network connections.
- With several viewports open, the active one orbits.
- Developed and tried with Fusion 2707.1.38 on macOS 27.3, Apple silicon. Other versions are untested.

## Development

| File | Purpose |
|---|---|
| `FusionThreeFingerOrbit.py` | Entry point and camera control |
| `gesture.py` | Gesture detection and orbit math |
| `pointer.py` | Checks whether the pointer is over the canvas |
| `trackpad.py` | Reads finger positions |

The tests cover the gesture and orbit math and run without Fusion:

```bash
python3 -m unittest discover tests
```

## License

[MIT](LICENSE). This is an independent project, not affiliated with or endorsed by Autodesk or Apple.
