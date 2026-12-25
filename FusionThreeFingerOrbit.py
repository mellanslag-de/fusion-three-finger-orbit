"""Autodesk Fusion add-in: orbit the view with three fingers on the trackpad."""
import threading
import time
import traceback

import adsk.core

from .gesture import Gesture, orbit
from .pointer import input_is_free, over_canvas
from .trackpad import Trackpads

# ---- Settings --------------------------------------------------------------
SPEED = 4.0               # rotation in radians for one full swipe across the trackpad
INVERT_HORIZONTAL = False
INVERT_VERTICAL = False
# ----------------------------------------------------------------------------

EVENT_ID = 'FusionThreeFingerOrbit.move'


class _Orbiter:
    def __init__(self, app):
        self.app = app
        self.gestures = {}
        self.wake = threading.Event()
        self.handled = threading.Event()
        self.stopped = False
        self.logged = False
        self.pads = Trackpads(self.on_frame)
        self.thread = threading.Thread(target=self.pump, daemon=True)

    def start(self):
        self.thread.start()
        self.pads.start()

    def stop(self):
        self.stopped = True
        self.wake.set()
        self.handled.set()
        self.pads.stop()
        self.thread.join(2)

    def on_frame(self, device, touches, timestamp):
        gesture = self.gestures.get(device)
        if gesture is None:
            gesture = self.gestures[device] = Gesture()
        if gesture.frame(touches, timestamp):
            self.wake.set()

    def pump(self):
        """Forward movement to the main thread, one event at a time."""
        while True:
            self.wake.wait()
            if self.stopped:
                return
            self.wake.clear()
            self.handled.clear()
            self.app.fireCustomEvent(EVENT_ID, '')
            self.handled.wait(0.5)
            time.sleep(0.004)

    def apply(self):
        dx = dy = 0.0
        for gesture in list(self.gestures.values()):
            x, y = gesture.take()
            dx, dy = dx + x, dy + y
        if (not dx and not dy) or not input_is_free():
            return
        view = self.app.activeViewport
        if not view or not over_canvas(view.width, view.height):
            return
        yaw = dx * SPEED * (-1 if INVERT_HORIZONTAL else 1)
        pitch = dy * SPEED * (-1 if INVERT_VERTICAL else 1)
        free = (self.app.preferences.generalPreferences.defaultOrbit
                == adsk.core.DefaultOrbits.FreeOrbit)
        camera = view.camera
        eye, up = orbit(camera.eye.asArray(), camera.target.asArray(),
                        camera.upVector.asArray(), view.frontUpDirection.asArray(),
                        yaw, pitch, free)
        camera.isSmoothTransition = False
        camera.eye = adsk.core.Point3D.create(*eye)
        camera.upVector = adsk.core.Vector3D.create(*up)
        view.camera = camera
        view.refresh()


class _Handler(adsk.core.CustomEventHandler):
    def __init__(self, orbiter):
        super().__init__()
        self.orbiter = orbiter

    def notify(self, args):
        try:
            self.orbiter.apply()
        except Exception:
            if not self.orbiter.logged:
                self.orbiter.logged = True
                self.orbiter.app.log('FusionThreeFingerOrbit:\n' + traceback.format_exc())
        finally:
            self.orbiter.handled.set()


_orbiter = _event = _handler = None


def run(context):
    global _orbiter, _event, _handler
    app = adsk.core.Application.get()
    app.unregisterCustomEvent(EVENT_ID)
    _orbiter = _Orbiter(app)
    _event = app.registerCustomEvent(EVENT_ID)
    _handler = _Handler(_orbiter)
    _event.add(_handler)
    _orbiter.start()


def stop(context):
    global _orbiter, _event, _handler
    if _orbiter:
        _orbiter.stop()
    if _event:
        _event.remove(_handler)
        adsk.core.Application.get().unregisterCustomEvent(EVENT_ID)
    _orbiter = _event = _handler = None
