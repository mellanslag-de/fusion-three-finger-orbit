# Fusion Three-Finger Orbit

Ein Add-on für **Autodesk Fusion auf dem Mac**: Drei Finger auf dem Trackpad bewegen dreht die Ansicht. Shift musst du dafür nicht halten.

[English instructions](README.md)

## Funktionen

- Dreht nur, wenn Fusion im Vordergrund ist und der Mauszeiger auf dem Canvas liegt, nicht über Werkzeugleisten, Paletten oder Dialogen.
- Übernimmt deine Fusion-Einstellung für eingeschränktes oder freies Drehen.
- Das Drehen mit Shift und Gesten mit zwei, vier oder fünf Fingern bleiben unverändert.
- Liest eingebaute Trackpads und das Magic Trackpad.

## Installation

1. Offene Entwürfe speichern.
2. Dieses Repository in den Add-in-Ordner von Fusion klonen:

   ```bash
   git clone https://github.com/mellanslag-de/fusion-three-finger-orbit.git "$HOME/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns/FusionThreeFingerOrbit"
   ```

   Ohne Git: **Code → Download ZIP** wählen, entpacken, den Ordner in `FusionThreeFingerOrbit` umbenennen und in den oben genannten Ordner `AddIns` legen. Der Ordner muss genau so heißen.
3. Fusion neu starten. Das Add-in ist so eingestellt, dass es mit Fusion startet.

Läuft es nicht, starte es in Fusion unter **Dienstprogramme → Skripte und Zusatzmodule**.

**Empfohlen:** Wechselt macOS beim seitlichen Drehen den Space, stell unter **Systemeinstellungen → Trackpad → Weitere Gesten** die Option **Zwischen Vollbild-Apps wechseln** auf vier Finger um.

## Einstellungen

Diese Werte stehen oben in `FusionThreeFingerOrbit.py`. Nach einer Änderung das Add-in stoppen und neu starten:

| Wert | Bedeutung |
|---|---|
| `SPEED` | Drehgeschwindigkeit (Standard `4.0`) |
| `INVERT_HORIZONTAL` | Seitliche Richtung umkehren |
| `INVERT_VERTICAL` | Senkrechte Richtung umkehren |

## Deinstallation

Add-in in Fusion stoppen und den Ordner `FusionThreeFingerOrbit` löschen.

## Gut zu wissen

- Das Add-in liest das Trackpad über Apples **inoffizielle** Schnittstelle `MultitouchSupport`. Ein macOS-Update kann es unbrauchbar machen.
- Fingerpositionen werden nur im Arbeitsspeicher verarbeitet. Das Add-in speichert nichts und baut keine Netzwerkverbindung auf.
- Bei mehreren Ansichtsfenstern dreht sich das aktive.
- Entwickelt und ausprobiert mit Fusion 2707.1.38 auf macOS 27.3 und Apple Silicon. Andere Versionen sind ungetestet.

## Lizenz

[MIT](LICENSE). Unabhängiges Projekt, nicht mit Autodesk oder Apple verbunden und nicht von ihnen unterstützt.
