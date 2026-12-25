"""Checks through AppKit whether the pointer is over the canvas (main thread only)."""
import ctypes as C

SHIFT = 1 << 17


class Point(C.Structure):
    _fields_ = [('x', C.c_double), ('y', C.c_double)]


class _Rect(C.Structure):
    _fields_ = [('x', C.c_double), ('y', C.c_double), ('w', C.c_double), ('h', C.c_double)]


_objc = C.CDLL('/usr/lib/libobjc.dylib')
_objc.objc_getClass.restype = C.c_void_p
_objc.objc_getClass.argtypes = [C.c_char_p]
_objc.sel_registerName.restype = C.c_void_p
_objc.sel_registerName.argtypes = [C.c_char_p]


def _method(selector, restype, *argtypes):
    fn = C.CFUNCTYPE(restype, C.c_void_p, C.c_void_p, *argtypes)(('objc_msgSend', _objc))
    sel = _objc.sel_registerName(selector)
    return lambda obj, *args: fn(obj, sel, *args)


_NSEvent = _objc.objc_getClass(b'NSEvent')
_NSWindow = _objc.objc_getClass(b'NSWindow')
_NSApplication = _objc.objc_getClass(b'NSApplication')

_shared_app = _method(b'sharedApplication', C.c_void_p)
_is_active = _method(b'isActive', C.c_bool)
_buttons = _method(b'pressedMouseButtons', C.c_ulong)
_modifiers = _method(b'modifierFlags', C.c_ulong)
_mouse = _method(b'mouseLocation', Point)
_number_at = _method(b'windowNumberAtPoint:belowWindowWithWindowNumber:', C.c_long, Point, C.c_long)
_window = _method(b'windowWithWindowNumber:', C.c_void_p, C.c_long)
_from_screen = _method(b'convertPointFromScreen:', Point, Point)
_content = _method(b'contentView', C.c_void_p)
_hit_test = _method(b'hitTest:', C.c_void_p, Point)
_bounds = _method(b'bounds', _Rect)


def input_is_free():
    """Fusion is frontmost, no mouse button, no Shift (Fusion orbits by itself then)."""
    return (_is_active(_shared_app(_NSApplication))
            and not _buttons(_NSEvent)
            and not _modifiers(_NSEvent) & SHIFT)


def over_canvas(width, height, point=None):
    """True if the topmost element under the pointer is the canvas itself.

    The canvas is the view that has exactly the size of the viewport. Palettes and
    dialogs are separate windows, toolbars inside the canvas are separate subviews.
    """
    if point is None:
        point = _mouse(_NSEvent)
    window = _window(_shared_app(_NSApplication), _number_at(_NSWindow, point, 0))
    if not window:
        return False        # another app, the desktop or the menu bar
    view = _hit_test(_content(window), _from_screen(window, point))
    if not view:
        return False
    size = _bounds(view)
    return abs(size.w - width) <= 2 and abs(size.h - height) <= 2
