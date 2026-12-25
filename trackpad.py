"""Reads finger positions of all trackpads through Apple's MultitouchSupport."""
import ctypes as C
import sys
import threading
import time

from .gesture import TOUCHING


class _Vec(C.Structure):
    _fields_ = [('x', C.c_float), ('y', C.c_float), ('vx', C.c_float), ('vy', C.c_float)]


class _Touch(C.Structure):
    _fields_ = [('frame', C.c_int32), ('timestamp', C.c_double),
                ('path', C.c_int32), ('state', C.c_int32),
                ('finger', C.c_int32), ('hand', C.c_int32),
                ('pos', _Vec), ('total', C.c_float), ('f9', C.c_int32),
                ('angle', C.c_float), ('major', C.c_float), ('minor', C.c_float),
                ('absolute', _Vec), ('f14', C.c_int32), ('f15', C.c_int32),
                ('density', C.c_float)]


assert C.sizeof(_Touch) == 96

_CALLBACK = C.CFUNCTYPE(C.c_int, C.c_void_p, C.POINTER(_Touch), C.c_int, C.c_double, C.c_int)

_mt = C.CDLL('/System/Library/PrivateFrameworks/MultitouchSupport.framework/MultitouchSupport')
_cf = C.CDLL('/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation')
_mt.MTDeviceCreateList.restype = C.c_void_p
_mt.MTDeviceGetDeviceID.argtypes = [C.c_void_p, C.POINTER(C.c_uint64)]
_mt.MTRegisterContactFrameCallback.argtypes = [C.c_void_p, _CALLBACK]
_mt.MTRegisterContactFrameCallback.restype = None
_mt.MTUnregisterContactFrameCallback.argtypes = [C.c_void_p, _CALLBACK]
_mt.MTUnregisterContactFrameCallback.restype = None
_mt.MTDeviceStart.argtypes = [C.c_void_p, C.c_int]
_mt.MTDeviceStop.argtypes = [C.c_void_p]
_cf.CFArrayGetCount.argtypes = [C.c_void_p]
_cf.CFArrayGetCount.restype = C.c_long
_cf.CFArrayGetValueAtIndex.argtypes = [C.c_void_p, C.c_long]
_cf.CFArrayGetValueAtIndex.restype = C.c_void_p
_cf.CFRetain.argtypes = [C.c_void_p]
_cf.CFRetain.restype = C.c_void_p
_cf.CFRelease.argtypes = [C.c_void_p]

# Native threads may still enter the callback shortly after it was unregistered,
# so it must never be garbage collected.
_keep = sys.__dict__.setdefault('_fusion_three_finger_orbit_keep', [])


class Trackpads:
    """Calls on_frame(device, touches, timestamp) on a background thread."""

    def __init__(self, on_frame):
        self._on_frame = on_frame
        self._devices = {}
        self._stop = threading.Event()
        self._cb = _CALLBACK(self._frame)
        _keep.append((self, self._cb))
        self._thread = threading.Thread(target=self._watch, daemon=True)

    def start(self):
        self._thread.start()

    def stop(self):
        self._stop.set()
        self._thread.join(3)
        for key in list(self._devices):
            self._remove(key)

    @property
    def count(self):
        return len(self._devices)

    def _frame(self, device, touches, n, timestamp, _frame):
        try:
            if not self._stop.is_set():
                self._on_frame(device, [(t.path, t.pos.x, t.pos.y)
                                        for t in (touches[i] for i in range(n))
                                        if t.state == TOUCHING], timestamp)
        except Exception:
            pass    # never let an exception reach the native thread
        return 0

    def _watch(self):
        """Picks up newly connected trackpads and registers again after sleep."""
        gap = time.time() - time.monotonic()
        while True:
            now = time.time() - time.monotonic()
            if now - gap > 5:
                for key in list(self._devices):
                    self._remove(key)
            gap = now
            self._sync()
            if self._stop.wait(4):
                return

    def _sync(self):
        array = _mt.MTDeviceCreateList()
        if not array:
            return
        seen = set()
        for i in range(_cf.CFArrayGetCount(array)):
            device = _cf.CFArrayGetValueAtIndex(array, i)
            ident = C.c_uint64()
            _mt.MTDeviceGetDeviceID(device, C.byref(ident))
            seen.add(ident.value)
            if ident.value not in self._devices:
                self._devices[ident.value] = _cf.CFRetain(device)
                _mt.MTRegisterContactFrameCallback(device, self._cb)
                _mt.MTDeviceStart(device, 0)
        for key in set(self._devices) - seen:
            self._remove(key)
        _cf.CFRelease(array)

    def _remove(self, key):
        # Keep the reference on purpose: a running callback may still use it.
        device = self._devices.pop(key)
        _mt.MTUnregisterContactFrameCallback(device, self._cb)
        _mt.MTDeviceStop(device)
