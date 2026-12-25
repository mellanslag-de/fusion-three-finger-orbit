"""Gesture and camera math. Has no Fusion dependency, so it can be tested alone."""
import math
import threading

FINGERS = 3
TOUCHING = 4            # MultitouchSupport state: finger is firmly down
SETTLE_SECONDS = 0.04   # exactly three fingers must rest this long
START_DISTANCE = 0.008  # dead zone, as a fraction of the trackpad width
ASPECT = 0.68           # trackpad height / width


class Gesture:
    """Accumulates the centroid movement of exactly three fingers."""

    def __init__(self):
        self._lock = threading.Lock()
        self._dx = self._dy = 0.0
        self._reset()
        self._blocked = False

    def _reset(self):
        self._ids = None
        self._last = None
        self._since = 0.0
        self._active = False
        self._travel = [0.0, 0.0]

    def frame(self, touches, timestamp):
        """touches: list of (finger_id, x, y). Returns True if there is new movement."""
        n = len(touches)
        if n == 0:
            self._blocked = False
        elif n > FINGERS:
            self._blocked = True     # four and five fingers belong to macOS
        if n != FINGERS or self._blocked:
            self._reset()
            return False

        ids = frozenset(t[0] for t in touches)
        x = sum(t[1] for t in touches) / n
        y = sum(t[2] for t in touches) / n * ASPECT
        if ids != self._ids:
            self._reset()
            self._ids, self._last, self._since = ids, (x, y), timestamp
            return False

        dx, dy = x - self._last[0], y - self._last[1]
        self._last = (x, y)
        if not self._active:
            if timestamp - self._since < SETTLE_SECONDS:
                return False
            self._travel[0] += dx
            self._travel[1] += dy
            if math.hypot(*self._travel) < START_DISTANCE:
                return False
            self._active = True
        if dx == 0 and dy == 0:
            return False
        with self._lock:
            self._dx += dx
            self._dy += dy
        return True

    def take(self):
        with self._lock:
            d = (self._dx, self._dy)
            self._dx = self._dy = 0.0
        return d


def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def _dot(a, b):
    return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]


def _unit(a):
    length = math.sqrt(_dot(a, a))
    return (a[0]/length, a[1]/length, a[2]/length)


def _rotate(v, axis, angle):
    c, s, d, k = math.cos(angle), math.sin(angle), _dot(axis, v), _cross(axis, v)
    return tuple(v[i]*c + k[i]*s + axis[i]*d*(1-c) for i in range(3))


def orbit(eye, target, up, world_up, yaw, pitch, free=False):
    """Rotate the camera around target. Returns (eye, up)."""
    offset = tuple(eye[i]-target[i] for i in range(3))
    up = _unit(up)
    axis = up if free else _unit(world_up)
    if not free and _dot(up, axis) < 0:
        yaw = -yaw               # view is upside down
    offset, up = _rotate(offset, axis, -yaw), _rotate(up, axis, -yaw)
    right = _unit(_cross(up, offset))
    offset = _rotate(offset, right, pitch)
    up = _unit(_cross(offset, right))    # exactly perpendicular, prevents drift
    return tuple(target[i]+offset[i] for i in range(3)), up
