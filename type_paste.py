import time
import random
import ctypes
import sys
from ctypes import wintypes
import win32clipboard

MIN_DELAY = 0.002
MAX_DELAY = 0.008
HESITATION_CHANCE = 0.01
HESITATION_MIN = 0.20
HESITATION_MAX = 0.40
COUNTDOWN = 3

INPUT_KEYBOARD = 1
KEYEVENTF_UNICODE = 0x0004
KEYEVENTF_KEYUP = 0x0002


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]


class _INPUT_UNION(ctypes.Union):
    # Must be 32 bytes to match MOUSEINPUT (the largest member of the real INPUT union).
    # Without this, sizeof(INPUT) = 32 instead of 40 and SendInput fails silently.
    _fields_ = [("ki", KEYBDINPUT), ("_pad", ctypes.c_uint8 * 32)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("_input", _INPUT_UNION)]


def send_char(ch):
    code_units = ch.encode("utf-16-le")
    for i in range(0, len(code_units), 2):
        scan = int.from_bytes(code_units[i : i + 2], "little")
        for flags in (KEYEVENTF_UNICODE, KEYEVENTF_UNICODE | KEYEVENTF_KEYUP):
            inp = INPUT(
                type=INPUT_KEYBOARD,
                _input=_INPUT_UNION(
                    ki=KEYBDINPUT(wVk=0, wScan=scan, dwFlags=flags, time=0, dwExtraInfo=0)
                ),
            )
            ctypes.windll.user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))


def get_clipboard_text():
    win32clipboard.OpenClipboard()
    try:
        if not win32clipboard.IsClipboardFormatAvailable(win32clipboard.CF_UNICODETEXT):
            print("No text in clipboard.")
            sys.exit(1)
        return win32clipboard.GetClipboardData(win32clipboard.CF_UNICODETEXT)
    finally:
        win32clipboard.CloseClipboard()


text = get_clipboard_text()
print(f"Typing {len(text)} characters. Switch to your target window.")
for i in range(COUNTDOWN, 0, -1):
    print(f"{i}...")
    time.sleep(1)
print("Typing!")

for ch in text:
    send_char(ch)
    delay = random.uniform(MIN_DELAY, MAX_DELAY)
    if random.random() < HESITATION_CHANCE:
        delay += random.uniform(HESITATION_MIN, HESITATION_MAX)
    time.sleep(delay)

print("\nDone.")
