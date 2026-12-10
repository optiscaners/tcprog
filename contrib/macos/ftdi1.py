"""Minimal ctypes stand-in for the SWIG 'ftdi1' binding of libftdi1 (not packaged on macOS).
Only what tcprog's DAP transport uses."""
import ctypes, ctypes.util, os

_path = os.environ.get("LIBFTDI1") or ctypes.util.find_library("ftdi1") or "/opt/homebrew/lib/libftdi1.dylib"
_lib = ctypes.CDLL(_path)
_P, _I, _B = ctypes.c_void_p, ctypes.c_int, ctypes.c_ubyte

INTERFACE_A = 1
BITMODE_RESET = 0x00
BITMODE_MPSSE = 0x02

def _f(name, res, *args):
    fn = getattr(_lib, "ftdi_" + name)
    fn.restype, fn.argtypes = res, list(args)
    return fn

new = _f("new", _P)
free = _f("free", None, _P)
set_interface = _f("set_interface", _I, _P, _I)
usb_reset = _f("usb_reset", _I, _P)
usb_close = _f("usb_close", _I, _P)
set_latency_timer = _f("set_latency_timer", _I, _P, _B)
set_bitmode = _f("set_bitmode", _I, _P, _B, _B)
tcioflush = _f("tcioflush", _I, _P)
usb_purge_buffers = _f("usb_purge_buffers", _I, _P)
_open = _f("usb_open_desc", _I, _P, _I, _I, ctypes.c_char_p, ctypes.c_char_p)
_write = _f("write_data", _I, _P, ctypes.c_char_p, _I)
_read = _f("read_data", _I, _P, ctypes.c_char_p, _I)
_err = _f("get_error_string", ctypes.c_char_p, _P)

def _s(value):
    return None if value is None else value.encode()

def usb_open_desc(ctx, vid, pid, description, serial):
    return _open(ctx, vid, pid, _s(description), _s(serial))

def write_data(ctx, data):
    data = bytes(data)
    return _write(ctx, data, len(data))

def read_data(ctx, size):
    buf = ctypes.create_string_buffer(size)
    rc = _read(ctx, buf, size)
    return rc, buf.raw[:max(rc, 0)]

def get_error_string(ctx):
    return (_err(ctx) or b"").decode(errors="replace")
