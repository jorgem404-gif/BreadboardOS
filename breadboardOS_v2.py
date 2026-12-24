# breadboardOS v2 - Made By Jorge.M
# For a Raspberry Pi Pico with a 0.96 inch OLED screen and one button.
# Please ask before copying or reposting.
#
# HOW TO INSTALL
#   1. Open this file in Thonny, with the Pico plugged in.
#   2. File > Save as... > Raspberry Pi Pico, and name it exactly:  main.py
#   3. Unplug the Pico and plug it back in. It installs itself.
#   4. When the screen says READY, hold the button for 3 seconds.
#   Updating from v1? Press the red Stop button in Thonny first, then do the same steps.
#   Your high scores and settings stay.
#
# WIRING
#   Screen: SDA to GP0 (pin 1), SCL to GP1 (pin 2), plus VCC to 3V3 and GND to GND
#   Button: GP15 (pin 20) and GND (pin 18)
#
# The whole system is packed below this short installer. Once it has unpacked itself,
# you will find it on the Pico in the folders /bb (the system), /apps and /games (one file each).
import gc
import os
import sys

ME = "/main.py"
FIRST = "# breadboardOS v2 "


def painter():
    """As soon as the screen driver is unpacked, use it to show how far we are."""
    try:
        from bb import core as c
        if not c.screen.connect():
            return None
        c.screen.bright()
    except Exception as e:
        sys.print_exception(e)
        return None

    def paint(p, words):
        c.cls()
        c.ctext("INSTALLING", 1, 1, c.TITLE)
        c.ctext("BREADBOARD OS V2 BY JORGE.M", 12, 1, c.TINY)
        n = p * 64 // 256
        for i in range(64):                       # holes in a breadboard fill up one by one
            x, y = 9 + i // 4 * 7, 21 + i % 4 * 7
            if i < n:
                c.blob(x, y, 5)
            else:
                c.box(x + 2, y + 2, 1, 1, 1)
        c.text(words, 9, 54, 1, c.TINY)
        c.rtext("%d%%" % (p * 100 // 256), 119, 54, 1, c.TINY)
        c.screen.show()
        c.screen.power(1)

    def done(ok, a, b):
        c.cls()
        if ok:
            for k in range(3):
                c.line(53, 13 + k, 61, 21 + k, 1)
                c.line(61, 21 + k, 77, 5 + k, 1)
        c.ctext("READY!" if ok else "OOPS", 31 if ok else 14, 1, c.TITLE)
        c.ctext(a, 45, 1, c.TINY)
        c.ctext(b, 54, 1, c.TINY)
        c.screen.show()
        c.screen.power(1)
        c.sleep_ms(2600 if ok else 200)
    return paint, done


def unpack():
    """The files sit at the end of this file, hidden in comments. Write each one to its place."""
    for d in ("/bb", "/apps", "/games"):
        try:
            os.mkdir(d)
        except OSError:
            pass                                  # it is already there
    out = show = None
    name = ""
    want = got = done = shown = 0
    whole = False
    with open(ME) as f:
        for s in f:
            if s[:2] == "#|":
                s = s[2:].replace("\r", "")
                out.write(s)
                got += len(s)
                done += len(s)
                if show and done - shown > 2500:
                    shown = done
                    show[0](done * 256 // TOTAL, name.upper())
            elif s[:2] == "#>":
                if out:
                    out.close()
                    out = None
                    if got != want:
                        break
                    print("  installed", name)
                    if name == "/bb/core.py":
                        gc.collect()
                        show = painter()
                w = s[2:].split()
                if w[0] == "end":
                    whole = True
                    break
                name, want, got = w[0], int(w[1]), 0
                out = open(name, "w")
    if out:
        out.close()
    if not whole:
        print("This file did not arrive complete. Save it to the Pico again as main.py.")
        if show:
            show[1](False, "THE FILE IS NOT COMPLETE", "SAVE IT TO THE PICO AGAIN")
        return False
    for old in ("/apps/livewire.py", "/apps/plugit.py"):
        try:
            os.remove(old)                        # v1 kept its games in another folder
        except OSError:
            pass
    if show:
        show[0](256, "ALL DONE")
        show[1](True, "HOLD THE BUTTON", "FOR 3 SECONDS")
    return True


def install():
    try:
        with open(ME) as f:
            here = f.readline().startswith(FIRST)
    except OSError:
        here = False
    if not here:
        print("First save this file ON THE PICO:")
        print("File > Save as... > Raspberry Pi Pico, with the name main.py")
        print("Then unplug the Pico and plug it back in.")
        return
    print("Installing breadboardOS v2, made by Jorge.M")
    if not unpack():
        return
    try:
        os.rename("/main_new.py", ME)             # from now on the Pico starts straight into the OS
    except OSError:                               # some file systems won't replace a file in one go
        os.remove(ME)
        os.rename("/main_new.py", ME)
    print("Done. Hold the button for 3 seconds to switch it on.")
    gc.collect()
    with open(ME) as f:
        code = f.read()
    exec(code, {"__name__": "__main__"})


TOTAL = 163400
install()

# ---------------------------------------------------------------- the packed system
#> /bb/core.py 21531
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# breadboardOS core: screen driver, button, fonts, drawing, animation, saved settings.
#|# Every app starts with "from bb.core import *" and calls frame() once per loop.
#|import framebuf
#|import gc
#|import json
#|import math
#|import os
#|import random
#|import sys
#|import machine
#|from array import array
#|from binascii import unhexlify
#|from time import ticks_ms, ticks_diff, ticks_add, sleep_ms
#|
#|VERSION = "v2"
#|MAKER = "Jorge.M"
#|
#|# ---------------------------------------------------------------- wiring
#|SDA = 0           # screen SDA on GP0 (pin 1)
#|SCL = 1           # screen SCL on GP1 (pin 2)
#|BUTTON = 15       # button on GP15 (pin 20), its other leg to GND (pin 18)
#|LED = 25          # the little light on the Pico itself
#|
#|HOLD_MS = 450     # how long a press counts as a hold
#|POWER_MS = 3000   # how long to hold for power on and power off
#|
#|# ---------------------------------------------------------------- saved settings and scores
#|SAVE = "/bb/save.json"
#|cfg = {"bright": 8, "turbo": 1, "led": 1, "saver": 1, "fast": 0, "tour": 0, "best": {}}
#|
#|
#|def load_cfg():
#|    try:
#|        with open(SAVE) as f:
#|            cfg.update(json.load(f))
#|    except Exception:
#|        pass
#|
#|
#|def save_cfg():
#|    try:
#|        with open(SAVE, "w") as f:
#|            json.dump(cfg, f)
#|    except Exception:
#|        pass
#|
#|
#|def best(name, score=None):
#|    """Read a high score, or offer a new one. Returns (best score, is it new)."""
#|    b = cfg["best"].get(name, 0)
#|    if score is not None and score > b:
#|        cfg["best"][name] = score
#|        save_cfg()
#|        return score, True
#|    return b, False
#|
#|
#|def set_speed():
#|    try:
#|        machine.freq(200000000 if cfg["turbo"] else 125000000)
#|    except Exception:
#|        pass
#|
#|
#|# ---------------------------------------------------------------- the light on the Pico
#|class Light:
#|    def __init__(self):
#|        try:
#|            self.pwm = machine.PWM(machine.Pin(LED))
#|            self.pwm.freq(1000)
#|        except Exception:
#|            self.pwm = None
#|
#|    def set(self, v, force=False):
#|        """0 is off, 255 is full."""
#|        if self.pwm:
#|            self.pwm.duty_u16(v * v if cfg["led"] or force else 0)
#|
#|
#|led = Light()
#|
#|
#|# ---------------------------------------------------------------- the screen
#|class Screen:
#|    INIT = (b"\x00\xae\x20\x00\x40\xa1\xa8\x3f\xc8\xd3\x00\xda\x12\xd5\x80"
#|            b"\xd9\xf1\xdb\x30\x81\xcf\xa4\xa6\xad\x30\x8d\x14")
#|
#|    def __init__(self):
#|        self.raw = bytearray(1025)           # one control byte, then 1024 bytes of pixels
#|        self.raw[0] = 0x40
#|        self.mv = memoryview(self.raw)
#|        self.buf = self.mv[1:]
#|        self.fb = framebuf.FrameBuffer(self.buf, 128, 64, framebuf.MONO_VLSB)
#|        self.sent = memoryview(bytearray(1024))
#|        # The picture is split in 32 tiles. Only tiles that changed are sent, which keeps it fast.
#|        self.cur = [self.buf[i:i + 32] for i in range(0, 1024, 32)]
#|        self.old = [self.sent[i:i + 32] for i in range(0, 1024, 32)]
#|        self.win = bytearray(b"\x00\x21\x00\x7f\x22\x00\x00")
#|        self.tiles = self.cur[0] == self.old[0]   # can this MicroPython compare tiles?
#|        self.all = True
#|        self.on = False
#|        self.addr = 0x3C
#|        self.i2c = None
#|
#|    def connect(self):
#|        """Find the screen and set it up. False means it did not answer."""
#|        try:
#|            hz = 1000000 if cfg["fast"] else 400000
#|            self.i2c = machine.I2C(0, sda=machine.Pin(SDA), scl=machine.Pin(SCL), freq=hz)
#|            found = self.i2c.scan()
#|            self.addr = 0x3D if 0x3D in found and 0x3C not in found else 0x3C
#|            if self.addr not in found:
#|                return False
#|            self.i2c.writeto(self.addr, self.INIT)
#|            self.all = True
#|            return True
#|        except OSError:
#|            return False
#|
#|    def lost(self):
#|        """A wire came loose. Blink the light until the screen answers again."""
#|        while not self.connect():
#|            led.set(255, True)
#|            sleep_ms(80)
#|            led.set(0, True)
#|            sleep_ms(120)
#|        led.set(0, True)
#|        self.bright()
#|        if self.on:
#|            self.power(1)
#|
#|    def cmd(self, *c):
#|        try:
#|            self.i2c.writeto(self.addr, bytes((0,) + c))
#|        except OSError:
#|            self.lost()
#|
#|    def power(self, on):
#|        self.on = bool(on)
#|        self.cmd(0xAF if on else 0xAE)
#|
#|    def level(self, v):
#|        """Brightness from 0 to 255."""
#|        self.cmd(0x81, v, 0xD9, 0xF1 if v > 9 else 0x11, 0xDB, 0x30 if v > 60 else 0)
#|
#|    def bright(self):
#|        self.level((0, 1, 5, 14, 30, 52, 80, 115, 155, 200, 255)[cfg["bright"]])
#|
#|    def roll(self, n):
#|        """Slide the whole picture up by n rows, wrapping around. Costs almost nothing."""
#|        self.cmd(0x40 | (n & 63))
#|
#|    def show(self):
#|        cur, old, raw, win, mv = self.cur, self.old, self.raw, self.win, self.mv
#|        everything = self.all or not self.tiles
#|        self.all = False
#|        try:
#|            for p in range(8):
#|                a = -1
#|                for s in range(4):
#|                    k = p * 4 + s
#|                    if everything or cur[k] != old[k]:
#|                        old[k][:] = cur[k]
#|                        if a < 0:
#|                            a = s
#|                        b = s
#|                if a >= 0:
#|                    win[2] = a * 32
#|                    win[3] = b * 32 + 31
#|                    win[5] = win[6] = p
#|                    self.i2c.writeto(self.addr, win)
#|                    i = p * 128 + a * 32
#|                    keep = raw[i]
#|                    raw[i] = 0x40
#|                    try:
#|                        self.i2c.writeto(self.addr, mv[i:i + (b - a + 1) * 32 + 1])
#|                    finally:
#|                        raw[i] = keep
#|        except OSError:
#|            self.lost()
#|
#|
#|screen = Screen()
#|fb = screen.fb
#|pixel, hline, vline, box, rect, line, blit = fb.pixel, fb.hline, fb.vline, fb.fill_rect, fb.rect, fb.line, fb.blit
#|_zero = bytes(1024)
#|
#|
#|def cls():
#|    screen.buf[:] = _zero
#|
#|
#|# ---------------------------------------------------------------- the button
#|TAP = 1
#|HOLD = 2
#|
#|
#|class Button:
#|    def __init__(self):
#|        self.pin = machine.Pin(BUTTON, machine.Pin.IN, machine.Pin.PULL_UP)
#|        self.down = False        # is it pressed right now
#|        self.hit = False         # True for the one frame in which it goes down (best for games)
#|        self.t = ticks_ms()      # when it last changed
#|        self.done = True         # this press has already been used
#|        self.muted = False       # this press may not switch the power off
#|
#|    def ms(self):
#|        """How long it has been held, or 0."""
#|        return ticks_diff(ticks_ms(), self.t) if self.down else 0
#|
#|    def forget(self):
#|        """The press that is happening now has been used. Don't turn it into a tap or a hold as well."""
#|        self.done = True
#|        self.hit = False
#|
#|    def mute(self):
#|        """The same, and it can't switch the power off either."""
#|        self.forget()
#|        self.muted = True
#|
#|    def poll(self):
#|        t = ticks_ms()
#|        raw = self.pin.value() == 0
#|        since = ticks_diff(t, self.t)
#|        if raw != self.down:
#|            if since < 25:       # contact bounce
#|                return 0
#|            self.down = raw
#|            self.t = t
#|            if raw:
#|                self.hit = True
#|                self.done = False
#|                self.muted = False
#|            elif not self.done:
#|                self.done = True
#|                return TAP
#|        elif raw and not self.done and since >= HOLD_MS:
#|            self.done = True
#|            return HOLD
#|        return 0
#|
#|
#|btn = Button()
#|
#|
#|class PowerOff(BaseException):
#|    pass
#|
#|
#|# ---------------------------------------------------------------- time
#|class Board:
#|    now = 0          # time in ms
#|    dt = 33          # ms since the last frame
#|    busy = 0         # ms of real work in the last frame
#|    reveal = 0       # set to True to open the next picture out of a white screen
#|    rx = 64
#|    ry = 32
#|
#|
#|board = Board()
#|
#|
#|def frame(fps=40):
#|    """Show the picture, read the button, wait for the next frame. Returns 0, TAP or HOLD."""
#|    if board.reveal:
#|        if board.reveal is True:             # the first picture of an app: start the reveal now
#|            board.reveal = ticks_ms() or 1
#|        r = ticks_diff(ticks_ms(), board.reveal) * 256 // 330
#|        if r >= 256:
#|            board.reveal = 0
#|        else:
#|            iris(board.rx, board.ry, ease_in(r) * 78 >> 8, 1)
#|    if btn.down and not btn.muted:
#|        h = btn.ms()
#|        if h > 1100:
#|            hold_ring(h)
#|    screen.show()
#|    btn.hit = False
#|    ev = btn.poll()
#|    end = ticks_add(board.now, 1000 // fps)
#|    board.busy = ticks_diff(ticks_ms(), board.now)
#|    while True:
#|        left = ticks_diff(end, ticks_ms())
#|        if left <= 0:
#|            break
#|        sleep_ms(min(left, 6))
#|        ev = btn.poll() or ev
#|    t = ticks_ms()
#|    board.dt = max(1, min(90, ticks_diff(t, board.now)))
#|    board.now = t
#|    return ev
#|
#|
#|def since(t):
#|    return ticks_diff(board.now, t)
#|
#|
#|def part(t, ms):
#|    """How far along something is, from 0 to 256, when it started at time t and lasts ms."""
#|    p = ticks_diff(board.now, t) * 256 // ms
#|    return 0 if p < 0 else 256 if p > 256 else p
#|
#|
#|# ---------------------------------------------------------------- easing: all go from 0 to 256
#|def ease_in(p):
#|    return p * p * p >> 16
#|
#|
#|def ease_out(p):
#|    p = 256 - p
#|    return 256 - (p * p * p >> 16)
#|
#|
#|def ease(p):
#|    if p < 128:
#|        return p * p * p >> 14
#|    p = 256 - p
#|    return 256 - (p * p * p >> 14)
#|
#|
#|def ease_back(p):
#|    """Shoots a little past the end, then settles."""
#|    p -= 256
#|    q = p * p >> 8
#|    return 256 + ((q * p >> 8) * 692 >> 8) + (q * 436 >> 8)
#|
#|
#|def ease_bounce(p):
#|    """Lands like a dropped ball."""
#|    if p < 93:
#|        return p * p * 1936 >> 16
#|    if p < 186:
#|        p -= 140
#|        return (p * p * 1936 >> 16) + 192
#|    if p < 233:
#|        p -= 209
#|        return (p * p * 1936 >> 16) + 240
#|    p -= 244
#|    return min(256, (p * p * 1936 >> 16) + 252)
#|
#|
#|def mix(a, b, p):
#|    return a + ((b - a) * p >> 8)
#|
#|
#|def glide(v, to, ms=80):
#|    """Move v smoothly toward a target. Bigger ms is slower."""
#|    d = to - v
#|    if -4 < d < 4:
#|        return to
#|    return v + d * min(board.dt, ms) // ms
#|
#|
#|SIN = array("h", [int(256 * math.sin(i * math.pi / 128) + 256.5) - 256 for i in range(256)])
#|
#|
#|def sn(a):
#|    return SIN[a & 255]
#|
#|
#|def cs(a):
#|    return SIN[(a + 64) & 255]
#|
#|
#|# ---------------------------------------------------------------- shapes
#|_curve = {}
#|
#|
#|def curve(d):
#|    """How far each row of a circle d pixels wide is set in from the side."""
#|    t = _curve.get(d)
#|    if t is None:
#|        r = d / 2
#|        t = bytes([int(r - math.sqrt(max(0, r * r - (i + 0.5 - r) ** 2)) + 0.5) for i in range((d + 1) // 2)])
#|        _curve[d] = t
#|    return t
#|
#|
#|def blob(x, y, d, c=1):
#|    """Filled circle, d wide, with its top left corner at x, y."""
#|    if d < 1:
#|        return
#|    b = y + d - 1
#|    for a in curve(d):
#|        hline(x + a, y, d - a - a, c)
#|        hline(x + a, b, d - a - a, c)
#|        y += 1
#|        b -= 1
#|
#|
#|def ring(x, y, d, t, c=1):
#|    """Circle outline, d wide and t thick."""
#|    if d <= 2 * t:
#|        blob(x, y, d, c)
#|        return
#|    n = curve(d - 2 * t)
#|    b = y + d - 1
#|    i = -t
#|    for a in curve(d):
#|        if i < 0:
#|            hline(x + a, y, d - a - a, c)
#|            hline(x + a, b, d - a - a, c)
#|        else:
#|            k = t + n[i] - a
#|            if i == len(n) - 1 and k < t:
#|                k = t
#|            hline(x + a, y, k, c)
#|            hline(x + a, b, k, c)
#|            e = x + d - a - k
#|            hline(e, y, k, c)
#|            hline(e, b, k, c)
#|        i += 1
#|        y += 1
#|        b -= 1
#|
#|
#|def rbox(x, y, w, h, r, c=1):
#|    """Filled box with round corners."""
#|    b = y + h - 1
#|    if r:
#|        for a in curve(2 * r):
#|            hline(x + a, y, w - a - a, c)
#|            hline(x + a, b, w - a - a, c)
#|            y += 1
#|            b -= 1
#|    box(x, y, w, b - y + 1, c)
#|
#|
#|def panel(x, y, w, h, r=4):
#|    """Black box with a white round outline and a black edge around it."""
#|    rbox(x - 1, y - 1, w + 2, h + 2, r, 0)
#|    rbox(x, y, w, h, r, 1)
#|    rbox(x + 1, y + 1, w - 2, h - 2, r - 1, 0)
#|
#|
#|def iris(cx, cy, r, c):
#|    """Paint everything outside a circle."""
#|    rr = r * r
#|    for y in range(64):
#|        k = rr - (y - cy) * (y - cy)
#|        if k <= 0:
#|            hline(0, y, 128, c)
#|        else:
#|            k = int(math.sqrt(k))
#|            if cx > k:
#|                hline(0, y, cx - k, c)
#|            hline(cx + k + 1, y, 128, c)
#|
#|
#|def spot(cx, cy, r, c=1):
#|    """Filled circle around a middle point. Good for very big ones."""
#|    rr = r * r
#|    for y in range(max(0, cy - r), min(64, cy + r + 1)):
#|        k = int(math.sqrt(rr - (y - cy) * (y - cy)))
#|        hline(cx - k, y, 2 * k + 1, c)
#|
#|
#|def bolt(x0, y0, x1, y1, lift, p0=0, p1=256, c=1, steps=14):
#|    """A bendy jumper wire, 2 pixels thick, drawn from part p0 to part p1 of its length."""
#|    mx = x0 + x1
#|    my = y0 + y1 - 4 * lift
#|    lx = None
#|    for i in range(steps + 1):
#|        t = p0 + (p1 - p0) * i // steps
#|        u = 256 - t
#|        a, b, d = u * u >> 8, u * t >> 8, t * t >> 8
#|        x = (x0 * a + mx * b + x1 * d) >> 8
#|        y = (y0 * a + my * b + y1 * d) >> 8
#|        if lx is not None:
#|            line(lx, ly, x, y, c)
#|            line(lx, ly + 1, x, y + 1, c)
#|        lx, ly = x, y
#|    return lx, ly
#|
#|
#|# ---------------------------------------------------------------- dimming with dot patterns
#|_b4 = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)
#|DOTS = [bytes([sum([17 << y for y in range(4) if _b4[y * 4 + x] < n]) for x in range(4)]) for n in range(17)]
#|_mask = bytearray(1024)
#|_mfb = framebuf.FrameBuffer(_mask, 128, 64, framebuf.MONO_VLSB)
#|INV = framebuf.FrameBuffer(bytearray(b"\x01\x00"), 2, 1, framebuf.MONO_VLSB)
#|_tmp = bytearray(256)
#|
#|
#|def veil(n, shift=0):
#|    """Dim the picture. 16 leaves it alone, 0 makes it black. Change shift every frame to wear it away over time."""
#|    if n < 16:
#|        d = DOTS[max(0, n)]
#|        if shift:
#|            x, y = shift & 3, shift >> 2 & 3
#|            d = bytes([(b << y | b >> 8 - y) & 255 for b in d[x:] + d[:x]])
#|        _mask[:] = d * 256
#|        blit(_mfb, 0, 0, 1)
#|
#|
#|def dots(w, h, n):
#|    """A little picture filled with a dot pattern, from 0 (black) to 16 (white)."""
#|    row = (DOTS[n] * (w // 4 + 1))[:w]
#|    return framebuf.FrameBuffer(bytearray(row * ((h + 7) // 8)), w, h, framebuf.MONO_VLSB)
#|
#|
#|def invert(x, y, w, h):
#|    """Swap black and white in a box of up to 128 x 16."""
#|    t = framebuf.FrameBuffer(_tmp, w, h, framebuf.MONO_VLSB)
#|    t.blit(fb, -x, -y)
#|    blit(t, x, y, -1, INV)
#|
#|
#|def picture(hexdata, w, h):
#|    return framebuf.FrameBuffer(bytearray(unhexlify(hexdata)), w, h, framebuf.MONO_VLSB)
#|
#|
#|# A faint grid of breadboard holes that can slide sideways. Used instead of cls().
#|_holes = [bytes([16 if (x + s) % 8 == 4 else 0 for x in range(128)]) for s in range(8)]
#|
#|
#|def holes(shift=0):
#|    screen.buf[:] = _holes[shift & 7] * 8
#|
#|
#|# ---------------------------------------------------------------- text
#|class Font:
#|    def __init__(self, h, widths, data):
#|        self.h = h
#|        self.p = (h + 7) // 8
#|        self.wid = widths
#|        self.data = memoryview(bytearray(unhexlify(data)))
#|        self.at = array("H")
#|        n = 0
#|        for w in widths:
#|            self.at.append(n)
#|            n += int(w) * self.p
#|        self.g = {}
#|
#|    def glyph(self, ch):
#|        i = ord(ch) - 32
#|        if not 0 <= i < 96 or self.wid[i] == "0":
#|            i = ord(ch.upper()) - 32         # the small and big fonts only have capitals
#|            if not 0 <= i < 96 or self.wid[i] == "0":
#|                i = 31
#|        w = int(self.wid[i])
#|        a = self.at[i]
#|        g = (framebuf.FrameBuffer(self.data[a:a + w * self.p], w, self.h, framebuf.MONO_VLSB), w)
#|        self.g[ch] = g
#|        return g
#|
#|
#|BODY = Font(9, "213535512233231343444444441233345444444443444554444454555542323424434434412425444434345544431343",
#|    "000000005f00030003000000143e143e140000000000246b1200000026160834320000000000364956205000"
#|    "0000000003003e410000413e00000a040a000000081c08000000806000000808080000004000601c03000000"
#|    "3e41413e00000000427f40000000625149460000000022494936000000001814127f00000000274545390000"
#|    "00003e49493000000000016119070000000036494936000000000649493e0000000048008048000008142200"
#|    "000014141400000022140800000002015906000000003e415d551e00000000007e09097e000000007f494936"
#|    "000000003e414122000000007f41413e000000007f494941000000007f090901000000003e41497a00000000"
#|    "7f08087f00000000417f410000003040403f000000007f081463000000007f404040000000007f020c027f00"
#|    "000000007f0608307f00000000003e41413e000000007f090906000000003e41215e000000007f0919660000"
#|    "0000464949310000000001017f010100000000003f40403f00000000071860180700000000007f2018207f00"
#|    "00000000631408146300000000000304780403000000000071494947000000007f410000031c60000000417f"
#|    "000002010200000080808080000000000102000020545478000000007f444438000000003844440000003844"
#|    "447f0000000038545458000000007e0505000000384444fc000101007f040478000000007d0000fd01007f10"
#|    "2844000000003f4000007c047c047800000000007c040478000000003844443800000000fc44443801000000"
#|    "384444fc000000017c080400000048545424000000003f44440000003c40407c000000000c3040300c000000"
#|    "00003c403c403c00000000006c10106c000000003c4040fc000101006454544c00000000087741000000ff00"
#|    "4177080000000804080400000000020502000000")
#|TINY = Font(6, "213333312233231333333333331233333333333331333543333333353332323320000000000000000000000000021243",
#|    "0000170300031f0a1f121f091904130a151a030e11110e0a040a040e042010040404101804031f111f111f10"
#|    "19151211151f07041f1715091e151d011d031f151f17150f0a100a040a110a0a0a110a040115021f11171e05"
#|    "1e1f150a0e11111f110e1f15111f05010e111d1f041f1f08100f1f041b1f10101f0204021f1f02041f1f111f"
#|    "1f05070f091f1f051a121509011f011f101f0f100f1f0804081f1b041b031c031915131f11030418111f0201"
#|    "021010100102041b1f1b0404020402020502")
#|TITLE = Font(9, "320007020006242666666666662000060777766772676877777767787670000000000000000000000000000000000004",
#|    "000000000000bfbf0101c36330180cc6c3000000000000000703000010107c7c101000000000000080800001"
#|    "30303030000000008080010180e0701c0f03010100000000feff8383fffe0001010101008486ffff80800101"
#|    "0101010186c7e3f3bf9e010101010101c6c7839bfffe00010101010070786c66ffff000000000101dfdf9b9b"
#|    "fbf3000101010100feff9b9bfbf20001010101000303e3fb3f0f000001010000f6ff9b9bfff6000101010100"
#|    "9ebfb3b3fffe0001010101006c6c00000607a3b31f0e000001010000feff333333fffe01010000000101ffff"
#|    "9b9b9bffe601010101010100feff838383c7c600010101010100ffff838383fffe01010101010100ffff9b9b"
#|    "9b83010101010101ffff1b1b1b03010100000000feff83b3b3f3f200010101010100ffff181818ffff010100"
#|    "00000101ffff0101c0c08080ffff000101010100ffff387ceec78301010000000101ffff8080808001010101"
#|    "0101ffff0e1c1c0effff0101000000000101ffff0e1c38ffff01010000000101feff838383fffe0001010101"
#|    "0100ffff3333333f1e01010000000000feff83e3c3fffe00010101010001ffff3373f3ff9e01010000000101"
#|    "cedf9b9b9bfbf2000101010101000303ffff0303000001010000ffff808080ffff000101010101001f7fe080"
#|    "e07f1f00000001000000ffffe07070e0ffff010100000000010183c77c387cc783010100000001010f1ff8f8"
#|    "1f0f000001010000c3e3f3bb9f8f8701010101010101060f0f0600000000")
#|
#|
#|def text(s, x, y, c=1, f=BODY):
#|    """Draw text. Returns where it ended."""
#|    g = f.g
#|    for ch in s:
#|        t = g.get(ch) or f.glyph(ch)
#|        if c:
#|            blit(t[0], x, y, 0)
#|        else:
#|            blit(t[0], x, y, 1, INV)
#|        x += t[1] + 1
#|    return x - 1
#|
#|
#|def width(s, f=BODY):
#|    g = f.g
#|    n = -1
#|    for ch in s:
#|        n += (g.get(ch) or f.glyph(ch))[1] + 1
#|    return max(0, n)
#|
#|
#|def ctext(s, y, c=1, f=BODY, cx=64):
#|    """Centered text."""
#|    text(s, cx - width(s, f) // 2, y, c, f)
#|
#|
#|def rtext(s, x, y, c=1, f=BODY):
#|    """Text that ends at x."""
#|    text(s, x - width(s, f), y, c, f)
#|
#|
#|# ---------------------------------------------------------------- the power symbol and its ring
#|def power_icon(x, y, c=1):
#|    """20 x 20 power symbol."""
#|    ring(x + 1, y + 2, 18, 3, c)
#|    box(x + 6, y, 8, 9, 1 - c)
#|    box(x + 8, y, 3, 10, c)
#|
#|
#|def hold_ring(ms):
#|    """Shown over everything while the button is held a long time. At 3 seconds the power goes off."""
#|    p = (ms - 1100) * 256 // (POWER_MS - 1100)
#|    r = 24 if p > 24 else p
#|    blob(64 - r, 32 - r, 2 * r + 1, 0)
#|    if p > 24:
#|        power_icon(54, 22)
#|        n = p * 40 // 256
#|        for i in range(40):
#|            a = i * 32 // 5 - 64
#|            x, y = 64 + (cs(a) * 20 >> 8), 32 + (sn(a) * 20 >> 8)
#|            if i < n:
#|                box(x - 1, y - 1, 3, 3, 1)
#|            else:
#|                pixel(x, y, 1)
#|    if p >= 256:
#|        raise PowerOff()
#|
#|
#|# ---------------------------------------------------------------- sensors
#|def temperature():
#|    v = machine.ADC(4).read_u16() * 3.3 / 65535
#|    return 27 - (v - 0.706) / 0.001721
#|
#|
#|def supply():
#|    """The voltage coming in from USB."""
#|    try:
#|        return machine.ADC(3).read_u16() * 9.9 / 65535
#|    except Exception:
#|        return 0.0
#|
#|
#|def clock():
#|    """The time as (hour, minute, second), or None if nobody has set it."""
#|    t = machine.RTC().datetime()
#|    return (t[4], t[5], t[6]) if t[0] >= 2024 else None
#> /apps/arcade.py 1364
#|#: 1 Arcade
#|#: f0f8fcfeffffffff3f1fcfcf0f0f0f1f3ffffffffffffffffffffffffefcf8f0fffffffffffffffff8f0e0e000000070f8ffffffffffffffffffffffffffffffffffffffff1f0f0f8f8f8f8f8f0c0000030f0f0f8fcfcf8f0f0f1fffffffffff0f1f3f7ffff8f0f0f1f1f1f1f1f0f0f0f0f0f0f0f1f3f3f1f0f0f8ff7f3f1f0f
#|#: f0f8fcfeffffffffffffffff3f1fcfcf0f0f0f1f3ffffffffffffffffefcf8f0fffffffffffffffffffffffff8f000000000e0f0f8ffffffffffffffffffffffffffffffff1f0f0f8f8f8f8f8f0f000000000f0f8f4f4f8f0f0f1fffffffffff0f1f3f7ffff8f0f0f1f1f1f1f1f0f0f0f0f0f0f0f1f2f2f1f0f0f8ff7f3f1f0f
#|#: f0f8fcfeffffffffffffffffffffffff3f1fcfcf0f0f0f1f3ffffffffefcf8f0ffffffffffffffffffffffffffffffff78100000e0e0e0f0f8ffffffffffffffffffffffff1f0f0f8f8f8f8f8f0f0f0300000c0f8fcfcf8f0f0f1fffffffffff0f1f3f7ffff8f0f0f1f1f1f1f1f0f0f0f0f0f0f0f1f3f3f1f0f0f8ff7f3f1f0f
#|#: f0f8fcfeffffffffffffffff3f1fcfcf0f0f0f1f3ffffffffffffffffefcf8f0fffffffffffffffffffffffff8f000000000e0f0f8ffffffffffffffffffffffffffffffff1f0f0f8f8f8f8f8f0f000000000f0f8f4f4f8f0f0f1fffffffffff0f1f3f7ffff8f0f0f1f1f1f1f1f0f0f0f0f0f0f0f1f2f2f1f0f0f8ff7f3f1f0f
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# All the games. Every file in the /games folder shows up here.
#|from bb.core import *
#|from bb.home import Home
#|
#|
#|def main():
#|    board.reveal = 0             # the games slide in with an animation of their own
#|    Home("/games").run()
#> /apps/clock.py 10380
#|#: 3 Clock
#|#: f0f8fcfeffffffff7f3f9f1f1f0f0f0f4f0f0f1f9f1f3f7ffffffffffefcf8f0ffffffff1f03010400000000000000ffff000000000000000401031ffffffffffffffffff8c08120000000000607030101000000000000001080c1f8ffffffff0f1f3f7ffffffffffefcf8f9f8f0f0f0f4f0f0f8f9f8fcfeffffffff7f3f1f0f
#|#: f0f8fcfeffffffff7f3f9f1f1f0f0f0f4f0f0f1f9f1f3f7ffffffffffefcf8f0ffffffff1f030104000000000000008080c0c060203010000401031ffffffffffffffffff8c08120000000020603030101000000000000001080c1f8ffffffff0f1f3f7ffffffffffefcf8f9f8f0f0f0f4f0f0f8f9f8fcfeffffffff7f3f1f0f
#|#: f0f8fcfeffffffff7f3f9f1f1f0f0f0f4f0f0f1f9f1f3f7ffffffffffefcf8f0ffffffff1f030104000000000000808080000000000000000401031ffffffffffffffffff8c081200000000203030301010302060c0c18001080c1f8ffffffff0f1f3f7ffffffffffefcf8f9f8f0f0f0f4f0f0f8f9f8fcfeffffffff7f3f1f0f
#|#: f0f8fcfeffffffff7f3f9f1f1f0f0f0f4f0f0f1f9f1f3f7ffffffffffefcf8f0ffffffff1f030104000000000000808080000000000000000401031ffffffffffffffffff8c0812000000003030301ffff000000000000001080c1f8ffffffff0f1f3f7ffffffffffefcf8f9f8f0f0f0f4f0f0f8f9f8fcfeffffffff7f3f1f0f
#|#: f0f8fcfeffffffff7f3f9f1f1f0f0f0f4f0f0f1f9f1f3f7ffffffffffefcf8f0ffffffff1f030104000000000080808080000000000000000401031ffffffffffffffffff8c0812000080c070703030101000000000000001080c1f8ffffffff0f1f3f7ffffffffffefcf8f9f8f0f0f0f4f0f0f8f9f8fcfeffffffff7f3f1f0f
#|#: f0f8fcfeffffffff7f3f9f1f1f0f0f0f4f0f0f1f9f1f3f7ffffffffffefcf8f0ffffffff1f030104001030a0e0c0c08080000000000000000401031ffffffffffffffffff8c08120000000010101010101000000000000001080c1f8ffffffff0f1f3f7ffffffffffefcf8f9f8f0f0f0f4f0f0f8f9f8fcfeffffffff7f3f1f0f
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# Four faces: digital, analog, a binary clock made of LEDs, and a stopwatch.
#|# Tap for the next face. Hold for the menu, or to start and stop the stopwatch.
#|from bb.core import *
#|from bb.ui import head, List
#|
#|DIGIT = [picture(h, 16, 28) for h in (
#|    "f0fcfefe1f0f0f0f0f0f0f1ffefefcf0ffffffff0000000000000000ffffffffffffffff8000000000000080ffffffff000307070f0f0f0f0f0f0f0f07070300",
#|    "000070787c7e7fffffffff000000000000000000000000ffffffff000000000000000000000000ffffffff000000000000000f0f0f0f0f0f0f0f0f0f0f0f0f0f",
#|    "f0fcfefe1f0f0f0f0f0f0f1ffefefcf000e0e0e0f8f0f0f0f0f0f0f8ffffff0fffffffff8100000000000081010101010f0f0f0f0f0f0f0f0f0f0f0f0f0f0f0f",
#|    "f0fcfefe1f0f0f0f0f0f0f1ffefefcf000000000f8f0f0f0f0f0f0f8ffffff0ff0f0f0f08100000000000081ffffffff000307070f0f0f0f0f0f0f0f07070300",
#|    "ffffffff00000000000000ffffffff00ffffffffc0c0c0c0c0c0c0ffffffffc00303030303030303030303ffffffff0300000000000000000000000f0f0f0f00",
#|    "ffffffff1f0f0f0f0f0f0f1f0f0f0f0f3ffffffff8f0f0f0f0f0f0f8e0e0e000e1e1e1e18100000000000081ffffffff000307070f0f0f0f0f0f0f0f07070300",
#|    "f0fcfefe1f0f0f0f0f0f0f1ffefefcf00ffffffff8f0f0f0f0f0f0f8e0e0e000ffffffff8100000000000081ffffffff000307070f0f0f0f0f0f0f0f07070300",
#|    "0e0f0f0f0f0f0f0f0f0f0f0ffffffffe0000000000000080e0f0fcfe7f1f0f03000000000000ffffffff0300000000000000000000000f0f0f0f000000000000",
#|    "f0fcfefe1f0f0f0f0f0f0f1ffefefcf00ffffffff8f0f0f0f0f0f0f8ffffff0fffffffff8100000000000081ffffffff000307070f0f0f0f0f0f0f0f07070300",
#|    "f0fcfefe1f0f0f0f0f0f0f1ffefefcf00f7f7f7ff8f0f0f0f0f0f0f8ffffff0ff0f0f0f08100000000000081ffffffff000307070f0f0f0f0f0f0f0f07070300",
#|)]
#|_win = framebuf.FrameBuffer(bytearray(64), 16, 28, framebuf.MONO_VLSB)
#|FACES = ("DIGITAL", "ANALOG", "BINARY", "STOPWATCH")
#|
#|
#|class Reel:
#|    """One big digit that rolls to its next value like an odometer."""
#|
#|    def __init__(self):
#|        self.n = 0
#|        self.was = 0
#|        self.t = 0
#|
#|    def draw(self, x, y, n):
#|        if n != self.n:
#|            self.was, self.n, self.t = self.n, n, board.now
#|        p = part(self.t, 320) if self.t else 256
#|        if p >= 256:
#|            blit(DIGIT[n], x, y, 0)
#|        else:
#|            k = ease_back(p) * 31 >> 8
#|            _win.fill(0)
#|            _win.blit(DIGIT[self.was], 0, -k)
#|            _win.blit(DIGIT[n], 0, 31 - k)
#|            blit(_win, x, y, 0)
#|
#|
#|reels = [Reel() for i in range(4)]
#|XS = (22, 41, 71, 90)
#|
#|
#|def four(a, b, y, dots=True, zero=True):
#|    """Two pairs of big digits with a colon between them. zero=False hides a leading 0."""
#|    for x, r, n in zip(XS, reels, (a // 10, a % 10, b // 10, b % 10)):
#|        if n or zero or x > XS[0]:
#|            r.draw(x, y, n)
#|    if dots:
#|        blob(62, y + 6, 5)
#|        blob(62, y + 17, 5)
#|
#|
#|def hours(h):
#|    """The hour to show, and AM or PM."""
#|    if cfg.get("h24"):
#|        return h, ""
#|    return (h % 12 or 12), "PM" if h > 11 else "AM"
#|
#|
#|def digital(h, m, s, ms):
#|    a, half = hours(h)
#|    four(a, m, 17, ms < 600, not half)
#|    text(half, 109, 40, 1, TINY)
#|    for i in range(60):                           # the seconds walk along a ruler
#|        x = 5 + i * 2
#|        k = 5 if i % 15 == 0 else 3 if i % 5 == 0 else 1
#|        if i <= s:
#|            vline(x, 60 - k - (1 if i == s else 0), k + 1, 1)
#|        else:
#|            pixel(x, 60, 1)
#|
#|
#|def analog(h, m, s, ms):
#|    ring(33, 1, 62, 1)
#|    for i in range(60):
#|        a = i * 64 // 15
#|        k = 25 if i % 15 == 0 else 27
#|        if i % 5 == 0:
#|            line(64 + (cs(a) * k >> 8), 32 + (sn(a) * k >> 8), 64 + (cs(a) * 29 >> 8), 32 + (sn(a) * 29 >> 8), 1)
#|
#|    def hand(turn, size, fat):                    # turn goes from 0 to 60000
#|        a = turn * 2 * math.pi / 60000
#|        x, y = math.sin(a), -math.cos(a)
#|        ex, ey = int(64.5 + x * size), int(32.5 + y * size)
#|        bx, by = int(64.5 - x * 4), int(32.5 - y * 4)
#|        line(bx, by, ex, ey, 1)
#|        if fat:
#|            line(bx + 1, by, ex + 1, ey, 1)
#|            line(bx, by + 1, ex, ey + 1, 1)
#|    hand((h % 12) * 5000 + m * 83, 13, True)
#|    hand(m * 1000 + s * 16, 21, True)
#|    hand(s * 1000 + ms, 25, False)
#|    blob(61, 29, 7, 0)
#|    blob(62, 30, 5)
#|
#|
#|glow = [0] * 24
#|
#|
#|def binary(h, m, s, ms):
#|    ds = (h // 10, h % 10, m // 10, m % 10, s // 10, s % 10)
#|    for c in range(6):
#|        x = 9 + c * 18 + (c // 2) * 4
#|        for r in range(4):
#|            i = c * 4 + r
#|            on = ds[c] >> (3 - r) & 1
#|            glow[i] = glide(glow[i], 256 if on else 0, 60)
#|            y = 2 + r * 12
#|            if (c, r) not in ((0, 0), (0, 1), (2, 0), (4, 0)):   # those would never light up
#|                ring(x, y, 10, 1)
#|                k = glow[i] * 8 >> 8
#|                if k:
#|                    blob(x + 5 - (k >> 1), y + 5 - (k >> 1), k)
#|                if ds[c] >> (3 - r) & 1 and glow[i] < 250:
#|                    ring(x - 1, y - 1, 12, 1)
#|        ctext(str(ds[c]), 55, 1, BODY, x + 5)
#|
#|
#|class Watch:
#|    def __init__(self):
#|        self.total = 0
#|        self.t = 0
#|        self.going = False
#|
#|    def ms(self):
#|        return self.total + (since(self.t) if self.going else 0)
#|
#|    def press(self):
#|        if self.going:
#|            self.total = self.ms()
#|        self.t = board.now
#|        self.going = not self.going
#|
#|    def draw(self):
#|        ms = self.ms()
#|        s = ms // 1000
#|        four(s // 60 % 100, s % 60, 14)
#|        text(".%d" % (ms // 100 % 10), 109, 32)
#|        n = ms % 1000 * 118 // 1000
#|        rbox(3, 47, 122, 5, 2)
#|        rbox(4, 48, 120, 3, 1, 0)
#|        if self.going or ms:
#|            box(5, 49, n, 1, 1)
#|        ctext("HOLD TO STOP" if self.going else "HOLD TO START" if not ms else "HOLD: GO ON   TAP: RESET", 57, 1, TINY)
#|
#|
#|def set_time():
#|    """Tap adds one, hold goes to the next part."""
#|    c = clock() or (12, 0, 0)
#|    v = [c[0], c[1] // 10, c[1] % 10]
#|    for k in range(3):
#|        btn.forget()
#|        while True:
#|            cls()
#|            a, half = hours(v[0])
#|            four(a, v[1] * 10 + v[2], 15, True, not half)
#|            if half:
#|                text(half, 109, 38, 1, TINY)
#|            x, w = ((22, 35), (71, 16), (90, 16))[k]
#|            y = 46 + (sn(board.now // 3) >> 7)
#|            box(x, y, w, 2, 1)
#|            if btn.down and not btn.done:
#|                box(x, y + 3, min(w, btn.ms() * w // HOLD_MS), 1, 1)
#|            ctext(("SET THE HOUR", "SET THE MINUTES", "SET THE MINUTES")[k], 2, 1, TINY)
#|            ctext("TAP +1    HOLD: NEXT" if k < 2 else "TAP +1    HOLD: DONE", 56, 1, TINY)
#|            ev = frame()
#|            if ev == TAP:
#|                v[k] = (v[k] + 1) % (24, 6, 10)[k]
#|            elif ev == HOLD:
#|                break
#|    machine.RTC().datetime((2026, 1, 1, 3, v[0], v[1] * 10 + v[2], 0, 0))
#|
#|
#|def menu():
#|    """Returns True to go on, False to leave the clock."""
#|    ui = List([])
#|    btn.forget()
#|    t = board.now
#|    while True:
#|        ui.items = [("Back to the clock", "<"), ("Set the time", ">"), ("24 hour clock", bool(cfg.get("h24"))), ("Leave", "<")]
#|        cls()
#|        ui.draw()
#|        head("CLOCK")
#|        if since(t) < 160:
#|            veil(4 + (part(t, 160) * 12 >> 8))
#|        ev = frame()
#|        if ev == TAP:
#|            ui.step()
#|        elif ev == HOLD:
#|            if ui.sel == 2:
#|                cfg["h24"] = not cfg.get("h24")
#|                save_cfg()
#|                continue
#|            if ui.sel == 1:
#|                set_time()
#|            btn.forget()
#|            return ui.sel != 3
#|
#|
#|def main():
#|    face = 0
#|    watch = Watch()
#|    turn = 0                     # when the face last changed
#|    second, tick = -1, 0
#|    if clock() is None:
#|        set_time()
#|    while True:
#|        h, m, s = clock() or (0, 0, 0)
#|        if s != second:
#|            second, tick = s, board.now
#|        ms = min(999, since(tick))
#|        cls()
#|        if face == 3:
#|            watch.draw()
#|        else:
#|            (digital, analog, binary)[face](h, m, s, ms)
#|        if since(turn) < 1100:
#|            y = 3 if face == 0 else 0
#|            if face == 0:
#|                ctext(FACES[face], y, 1, TINY)
#|            elif face == 1:
#|                text("ANA", 2, 2, 1, TINY)
#|                text("LOG", 2, 9, 1, TINY)
#|        if since(turn) < 180:                      # new faces fade in
#|            veil(part(turn, 180) >> 4)
#|        ev = frame()
#|        if ev == TAP:
#|            if face == 3 and watch.total and not watch.going:
#|                watch.total = 0
#|            else:
#|                t = board.now
#|                while since(t) < 110:
#|                    veil(14 - (part(t, 110) >> 4))
#|                    frame()
#|                face = (face + 1) % 4
#|                turn = board.now
#|        elif ev == HOLD:
#|            if face == 3:
#|                watch.press()
#|            elif not menu():
#|                return
#> /apps/files.py 6259
#|#: 6 Files
#|#: f0f8fcfefffffffffffffffffffffffffffffffffffffffffffffffffefcf8f0ffffffff8180808080f0f0b0b0b0b1b3b3b3b3b3b3f3f38383838387ffffffffffffffff000000808080808080000000000000000000000000000000ffffffff0f1f3f7ffcf8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8fc7f3f1f0f
#|#: f0f8fcfefffffffffffffffffffffffffffffffffffffffffffffffffefcf8f0ffffffff8180808080fcfcacacacadadadadadadadfdfd8183838387ffffffffffffffff000000808080808080000000000000000000000000000000ffffffff0f1f3f7ffcf8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8fc7f3f1f0f
#|#: f0f8fcfeffffffff7f7f7f7f7f7f7f7f7f7f7f7f7f7f7f7ffffffffffefcf8f0ffffffff8180808080ffffababababababebebebebffff8083838387ffffffffffffffff000000808080808080000000000000000000000000000000ffffffff0f1f3f7ffcf8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8fc7f3f1f0f
#|#: f0f8fcfeffffffff3fbfbfbfbfbfbfbfbfbfbfbfbfbfbf3ffffffffffefcf8f0ffffffff8180808080ffffd5d5d5d5d5d5f5f5f5f5ffff8083838387ffffffffffffffff000000808080808080000000000000000000000000000000ffffffff0f1f3f7ffcf8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8fc7f3f1f0f
#|#: f0f8fcfeffffffff7f7f7f7f7f7f7f7f7f7f7f7f7f7f7f7ffffffffffefcf8f0ffffffff8180808080ffffababababababebebebebffff8083838387ffffffffffffffff000000808080808080000000000000000000000000000000ffffffff0f1f3f7ffcf8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8fc7f3f1f0f
#|#: f0f8fcfefffffffffffffffffffffffffffffffffffffffffffffffffefcf8f0ffffffff8180808080fcfcacacacadadadadadadadfdfd8183838387ffffffffffffffff000000808080808080000000000000000000000000000000ffffffff0f1f3f7ffcf8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8fc7f3f1f0f
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# Look through everything stored on the Pico and read text files.
#|from bb.core import *
#|from bb.ui import head, List
#|
#|
#|def size(n):
#|    if n < 1000:
#|        return "%dB" % n
#|    n = n * 10 // 1024
#|    return "%d.%dK" % (n // 10, n % 10) if n < 1000 else "%dK" % (n // 10)
#|
#|
#|def look(path):
#|    """Folders first, then files, as (name, is it a folder, size)."""
#|    d, f = [], []
#|    for e in os.ilistdir(path):
#|        if e[1] & 0x4000:
#|            d.append((e[0], True, 0))
#|        else:
#|            f.append((e[0], False, os.stat(path.rstrip("/") + "/" + e[0])[6]))
#|    d.sort()
#|    f.sort()
#|    return d + f
#|
#|
#|def fit(s, w):
#|    """Shorten a name so it fits."""
#|    if width(s) <= w:
#|        return s
#|    while width(s + "..") > w:
#|        s = s[:-1]
#|    return s + ".."
#|
#|
#|def lines(f):
#|    """Read a file bit by bit as lines that fit on the screen. Files that aren't text become hex."""
#|    raw = f.read(24)
#|    f.seek(0)
#|    if any([b < 9 for b in raw]):
#|        at = 0
#|        while True:
#|            raw = f.read(6)
#|            if not raw:
#|                return
#|            yield "%04x " % (at & 65535) + " ".join(["%02x" % b for b in raw])
#|            at += 6
#|    while True:
#|        raw = f.readline()
#|        if not raw:
#|            return
#|        if raw[:3] == b"#: " and len(raw) > 200:   # skip over the picture data in app files
#|            continue
#|        s = "".join([chr(b) if 31 < b < 127 else " " for b in raw]).rstrip()
#|        while width(s) > 122:                      # wrap long lines
#|            k = min(len(s), 40)
#|            while width(s[:k]) > 122:
#|                k -= 1
#|            sp = s[:k].rfind(" ")
#|            if sp > 8:
#|                k = sp + 1
#|            yield s[:k]
#|            s = "  " + s[k:]
#|        yield s
#|
#|
#|def read(path, name, total):
#|    f = open(path, "rb")
#|    try:
#|        src = lines(f)
#|        page = []                # the lines on the screen, plus a few more below
#|        off = 0                  # scroll that is still to be shown, in 1/16 pixels
#|        end = False
#|        while True:
#|            while len(page) < 11 and not end:
#|                try:
#|                    page.append(next(src))
#|                except StopIteration:
#|                    end = True
#|                    page.append("")
#|                    page.append("- the end -")
#|            off = glide(off, 0, 90)
#|            cls()
#|            y = 15 + (off >> 4)
#|            for s in page:
#|                if -8 < y < 64:
#|                    text(s, 1, y)
#|                y += 10
#|            head("", "")
#|            text(fit(name, 80), 2, 2)
#|            rtext("%d%%" % (min(total, f.tell()) * 100 // max(1, total)), 126, 4, 1, TINY)
#|            ev = frame()
#|            if ev == TAP:
#|                if len(page) > 5 or not end:
#|                    n = min(4, len(page) - 2)
#|                    page = page[n:]
#|                    off += n * 160
#|                else:
#|                    f.seek(0)                      # back to the top
#|                    src = lines(f)
#|                    page = []
#|                    end = False
#|                    off = -40 * 16
#|            elif ev == HOLD:
#|                return
#|    finally:
#|        f.close()
#|
#|
#|def main():
#|    path = "/"
#|    back = []                    # which row was chosen in the folders above
#|    sel = 0
#|    while True:
#|        items = look(path)
#|        rows = [(fit(n, 72), ">" if d else size(s)) for n, d, s in items]
#|        if path == "/":
#|            rows.append(("Back to home", "<"))
#|        else:
#|            rows.insert(0, ("..", "<"))
#|        ui = List(rows)
#|        ui.sel = min(sel, len(rows) - 1)
#|        ui.at = ui.sel * ui.h * 16
#|        t = board.now
#|        go = None
#|        while go is None:
#|            cls()
#|            ui.draw()
#|            head("FILES" if path == "/" else path.rstrip("/").split("/")[-1].upper(), "%d ITEMS" % len(items))
#|            if since(t) < 160:
#|                veil(4 + (part(t, 160) * 12 >> 8))
#|            ev = frame()
#|            if ev == TAP:
#|                ui.step()
#|            elif ev == HOLD:
#|                i = ui.sel - (path != "/")
#|                go = items[i] if 0 <= i < len(items) else "up"
#|        if go == "up":
#|            if path == "/":
#|                return
#|            path = path.rstrip("/")
#|            path = path[:path.rfind("/")] or "/"
#|            sel = back.pop() if back else 0
#|        elif go[1]:
#|            back.append(ui.sel)
#|            sel = 0
#|            path = path.rstrip("/") + "/" + go[0]
#|        else:
#|            sel = ui.sel
#|            read(path.rstrip("/") + "/" + go[0], go[0], go[2])
#|            btn.forget()
#> /apps/monitor.py 4899
#|#: 7 Monitor
#|#: f0f8fcfe3f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f3ffefcf8f0ffffffff000060c080ff0ff800808080c040c08080808080c0606000ffffffffffffffffc08080808181808f8f8180808080808080808080808080c0ffffffff0f1f3f7ffffffffffff7f7f7f1f1f1f1f1f1f1f1f7f7f7ffffffffff7f3f1f0f
#|#: f0f8fcfe3f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f3ffefcf8f0ffffffff0000f800808080c040c08080808080c06060c080ff0ff800ffffffffffffffffc0808f8f8180808080808080808080808080808181808fc0ffffffff0f1f3f7ffffffffffff7f7f7f1f1f1f1f1f1f1f1f7f7f7ffffffffff7f3f1f0f
#|#: f0f8fcfe3f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f3ffefcf8f0ffffffff0000c040c08080808080c06060c080ff0ff800808080c000ffffffffffffffffc0808080808080808080808080808181808f8f81808080c0ffffffff0f1f3f7ffffffffffff7f7f7f1f1f1f1f1f1f1f1f7f7f7ffffffffff7f3f1f0f
#|#: f0f8fcfe3f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f1f3ffefcf8f0ffffffff0000808080c06060c080ff0ff800808080c040c080808000ffffffffffffffffc080808080808080808181808f8f818080808080808080c0ffffffff0f1f3f7ffffffffffff7f7f7f1f1f1f1f1f1f1f1f7f7f7ffffffffff7f3f1f0f
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# How the Pico is doing right now. Tap to switch between gauges and graphs.
#|from bb.core import *
#|from bb.ui import head
#|
#|
#|def disk():
#|    s = os.statvfs("/")
#|    return 100 - s[3] * 100 // s[2]
#|
#|
#|class Sample:
#|    """Measures everything a few times a second and remembers the last 120 results."""
#|
#|    def __init__(self):
#|        self.t = 0
#|        self.temps = []
#|        self.loads = []
#|        self.disk = disk()
#|        self.busy = 0
#|        self.frames = 0
#|        self.mark = board.now
#|        self.fps = 0
#|        self.temp = temperature()
#|        self.ram = 0
#|        self.volts = supply()
#|
#|    def tick(self):
#|        self.busy += min(100, board.busy * 100 // 25)
#|        self.frames += 1
#|        n = since(self.t)
#|        if n < 250:
#|            return
#|        self.fps = self.frames * 1000 // max(1, n)
#|        load = self.busy // self.frames
#|        self.t = board.now
#|        self.busy = self.frames = 0
#|        self.temp += (temperature() - self.temp) * 0.3
#|        self.volts += (supply() - self.volts) * 0.2
#|        a = gc.mem_alloc()
#|        self.ram = a * 100 // (a + gc.mem_free())
#|        for r, v in ((self.temps, int(self.temp * 10)), (self.loads, load)):
#|            r.append(v)
#|            if len(r) > 116:
#|                r.pop(0)
#|
#|
#|def gauge(cx, name, val, words, grow):
#|    """A ring that fills up around a number."""
#|    n = val * 34 // 100 * grow >> 8
#|    for i in range(34):
#|        a = 96 + i * 192 // 33
#|        x, y = cx + (cs(a) * 12 >> 8), 34 + (sn(a) * 12 >> 8)
#|        if i < n:
#|            box(x - 1, y - 1, 3, 3, 1)
#|        else:
#|            pixel(x, y, 1)
#|    ctext(words, 32, 1, TINY, cx + 1)
#|    ctext(name, 53, 1, TINY, cx + 1)
#|
#|
#|def graph(data, low, high, unit, word):
#|    """A live graph that scrolls to the left."""
#|    if not data:
#|        return
#|    a, b = min(data), max(data)
#|    if high is None:
#|        mid = (a + b) // 2
#|        r = max(12, (b - a) * 6 // 10)
#|        low, high = mid - r, mid + r
#|    for y in (18, 33, 48):
#|        for x in range(4, 124, 4):
#|            pixel(x, y, 1)
#|    x = 121 - len(data)
#|    ly = None
#|    for v in data:
#|        y = 48 - (max(low, min(high, v)) - low) * 30 // max(1, high - low)
#|        if ly is None:
#|            ly = y
#|        vline(x, min(ly, y), abs(y - ly) + 2, 1)
#|        if x % 3 == 0:
#|            for k in range(y + 4 - (y + x) % 4, 50, 4):
#|                pixel(x, k, 1)
#|        ly = y
#|        x += 1
#|    r = 5 + (sn(board.now // 3) >> 7)
#|    ring(121 - (r >> 1), ly + 1 - (r >> 1), r, 1)
#|    text(word, 2, 54, 1, BODY)
#|    rtext(unit, 126, 54, 1, TITLE)
#|
#|
#|def main():
#|    s = Sample()
#|    page = 0
#|    t = board.now
#|    while True:
#|        s.tick()
#|        cls()
#|        if page == 0:
#|            g = ease_out(part(t, 700))
#|            gauge(15, "LOAD", s.loads[-1] if s.loads else 0, "%d" % (s.loads[-1] if s.loads else 0), g)
#|            gauge(47, "TEMP", max(0, min(100, int(s.temp) * 100 // 70)), "%d\x7f" % s.temp, g)
#|            gauge(80, "RAM", s.ram, "%d" % s.ram, g)
#|            gauge(112, "DISK", s.disk, "%d" % s.disk, g)
#|            head("MONITOR", "%d.%dV" % (int(s.volts), int(s.volts * 10) % 10))
#|        elif page == 1:
#|            c = int(s.temp * 10)
#|            graph(s.temps, 0, None, "%d.%d\x7fC" % (c // 10, c % 10), "Chip temperature")
#|            head("HEAT")
#|        else:
#|            graph(s.loads, 0, 100, "%d%%" % (s.loads[-1] if s.loads else 0), "Drawing work")
#|            head("LOAD", "%d FPS" % s.fps)
#|        box(100, 12, 28, 1, 0)
#|        for i in range(3):                        # which page this is
#|            box(103 + i * 9, 11 if i == page else 12, 7, 3 if i == page else 1, 1)
#|        ev = frame()
#|        if ev == TAP:
#|            page = (page + 1) % 3
#|            t = board.now
#|        elif ev == HOLD:
#|            return
#> /apps/power.py 3774
#|#: 90 Power
#|#: f0f8fcfeffffffffffffffffffffff3f3f3ffffffffffffffffffffffefcf8f0ffffffffffffffff1f0f07c3ffffff000000ffffc303071ffffffffffffffffffffffffffffffffce080000f1f3f3f7f7f3f3f1f0f0380e0f8ffffffffffffff0f1f3f7ffffffffffffffffffefefefcfcfcfefeffffffffffffffff7f3f1f0f
#|#: f0f8fcfeffffffffffffff7fffffff3f3f3fffffff7ffffffffffffffefcf8f0ffffffffff7feff71f0f06c3ffffff000000ffffc303061dfbd7bffffffffffffffffffffff5af7ce080000f1f3f3f7f7f3f3f1f0f0380e0f8dfeaffffffffff0f1f3f7ffffffffffefdfbfffaf6fef4fcf4fef6fbffffffffffffff7f3f1f0f
#|#: f0f8fcfeffffffff7fbfdfffffffff3f3f3fffffffffff7ffffffffffefcf8f0ffffff7ff7fbfdfe1f0f07c3ffffff000000ffffc303071ffffefbefbffffffffffffffbeffffffce080000f1f3f3f7f7f3f3f1f0f0380e0f8ffffdfedffffff0f1f3f7ffffffefbfff7ffeffedefefcdcfcfedeefffffffffffffff7f3f1f0f
#|#: f0f8fcfeff7fbfdfffffffffffffff3f3f3fffffffffffdffffffffffefcf8f0ffffbffffeffffff1f0f07c3ffffff000000ffffc303071ffffffffdfff7fffffffffbfffffffffce080000f1f3f3f7f7f3f3f1f0f0380e0f8fffffffff7ffff0f1f3f7ffeffffffeffffffffefefefcfcfcfefeffffffdfeff7fbfd7e3f1f0f
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# Switch off, restart, or put the screen to sleep.
#|from bb.core import *
#|
#|NAMES = ("SHUT DOWN", "RESTART", "SLEEP", "GO BACK")
#|
#|
#|def symbol(i, x, y, c, t):
#|    """A 20 x 20 symbol for each choice."""
#|    if i == 0:
#|        power_icon(x, y, c)
#|    elif i == 1:                                      # a turning arrow
#|        a = t // 6
#|        for k in range(26):
#|            b = a + k * 7
#|            box(x + 9 + (cs(b) * 7 >> 8), y + 9 + (sn(b) * 7 >> 8), 3, 3, c)
#|        b = a + 26 * 7 + 8
#|        cx, cy = x + 10 + (cs(b) * 7 >> 8), y + 10 + (sn(b) * 7 >> 8)
#|        blob(cx - 3, cy - 3, 7, c)
#|    elif i == 2:                                      # a moon with a drifting z
#|        blob(x + 1, y + 2, 17, c)
#|        blob(x + 7, y - 1, 15, 1 - c)
#|        k = t // 60 % 16
#|        text("Z", x + 12 + k // 4, y + 8 - k // 2, c, TINY)
#|    else:                                             # an arrow that nudges to the left
#|        x -= abs(t // 90 % 8 - 4) // 2
#|        for k in range(7):
#|            vline(x + 4 + k, y + 10 - k, 2 * k + 1, c)
#|        box(x + 11, y + 8, 7, 5, c)
#|
#|
#|def nap():
#|    """Screen off until the button is pressed."""
#|    t = board.now
#|    while since(t) < 300:
#|        box(0, 0, 128, 32 * part(t, 300) >> 8, 0)
#|        k = 32 * part(t, 300) >> 8
#|        box(0, 64 - k, 128, k, 0)
#|        frame()
#|    screen.power(0)
#|    while btn.pin.value() == 0:
#|        sleep_ms(20)
#|    n = 0
#|    while btn.pin.value():
#|        led.set(10 + (sn(n) + 256) // 12)
#|        n += 1
#|        sleep_ms(25)
#|    led.set(0)
#|    btn.poll()
#|    btn.mute()
#|    screen.power(1)
#|    board.now = ticks_ms()
#|
#|
#|def main():
#|    sel = 0
#|    at = 0
#|    t0 = board.now
#|    while True:
#|        cls()
#|        at = glide(at, sel * 31 * 16, 70)
#|        x = 4 + (at >> 4)
#|        rise = [30 * (256 - ease_back(part(ticks_add(t0, i * 60), 360))) >> 8 for i in range(4)]
#|        for i in range(4):
#|            ring(4 + i * 31, 17 + rise[i], 27, 1)
#|        blob(x, 17 + rise[0], 27)
#|        if btn.down and not btn.done:                 # a ring closes in as you hold
#|            k = min(4, btn.ms() * 5 // HOLD_MS)
#|            ring(x - 6 + k, 11 + k + rise[0], 39 - 2 * k, 1)
#|        for i in range(4):
#|            symbol(i, 7 + i * 31, 20 + rise[i], 0 if abs(4 + i * 31 - x) < 13 else 1, board.now)
#|        box(0, 50, 128, 14, 0)
#|        ctext(NAMES[sel], 52, 1, TITLE)
#|        ev = frame()
#|        if ev == TAP:
#|            sel = (sel + 1) % 4
#|        elif ev == HOLD:
#|            if sel == 0:
#|                raise PowerOff()
#|            if sel == 1:
#|                raise PowerOff("restart")
#|            if sel == 2:
#|                nap()
#|            return
#> /apps/settings.py 7911
#|#: 80 Settings
#|#: f0f8fcfeffffff7f3f3f7f7f7f0f0f0f0f0f0f7f7f7f3f3f7ffffffffefcf8f0ffffffff1f1f1c0000000000c0e070303070e0c000000000001c1f1ffffffffffffffffff8f838000000000003070e0c0c0e0703000000000038f8f8ffffffff0f1f3f7ffffffffefcfcfefefef0f0f0f0f0f0fefefefcfcfeffffff7f3f1f0f
#|#: f0f8fcfeffffff7f3f1f1f1f3f7f7f0f0f0f0f0f0fffffff7ffffffffefcf8f0ffffffff0707070700000000c0e070303070e0c000010000006071ffffffffffffffffffff8e06000000800003070e0c0c0e070300000000e0e0e0e0ffffffff0f1f3f7ffffffffefffffff0f0f0f0f0f0fefefcf8f8f8fcfeffffff7f3f1f0f
#|#: f0f8fcfeffffffffff1f1f0f0f0f1f7f7f1f0f0f0f1f1ffffffffffffefcf8f0ffffffffc781810303010000c0e070303070e0c000000103038181c7ffffffffffffffffe38181c0c080000003070e0c0c0e0703000080c0c08181e3ffffffff0f1f3f7ffffffffffff8f8f0f0f0f8fefef8f0f0f0f8f8ffffffffff7f3f1f0f
#|#: f0f8fcfeffffff7fffffff0f0f0f0f0f0f7f7f3f1f1f1f3f7ffffffffefcf8f0ffffffffff71600000000100c0e070303070e0c00000000007070707ffffffffffffffffe0e0e0e00000000003070e0c0c0e07030080000000068effffffffff0f1f3f7ffffffffefcf8f8f8fcfefef0f0f0f0f0f0fffffffeffffff7f3f1f0f
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# Brightness, speed, lights and the rest. Changes are saved on the Pico.
#|from bb.core import *
#|from bb.ui import head, List, Sparks
#|
#|
#|def rows():
#|    return [("Brightness", str(cfg["bright"])), ("Turbo speed", bool(cfg["turbo"])), ("Fast screen", bool(cfg["fast"])),
#|            ("24 hour clock", bool(cfg.get("h24"))), ("Screensaver", bool(cfg["saver"])), ("Light on the Pico", bool(cfg["led"])),
#|            ("Button lesson", ">"), ("Erase scores", ">"), ("About", ">"), ("Back to home", "<")]
#|
#|
#|def sun(x, y, n):
#|    """A sun whose rays get longer with the brightness."""
#|    blob(x - 5, y - 5, 11)
#|    a0 = board.now // 40
#|    for k in range(8):
#|        a = a0 + k * 32
#|        for r in range(8, 9 + n // 2):
#|            box(x + (cs(a) * r >> 8), y + (sn(a) * r >> 8), 2, 2, 1)
#|
#|
#|def brightness():
#|    at = cfg["bright"] * 256
#|    btn.forget()
#|    while True:
#|        cls()
#|        at = glide(at, cfg["bright"] * 256, 60)
#|        sun(24, 36, cfg["bright"])
#|        for i in range(10):                       # ten bars, each a little taller
#|            h = 4 + i * 2
#|            x = 52 + i * 7
#|            if at >= i * 256 + 128:
#|                box(x, 46 - h, 5, h, 1)
#|            else:
#|                box(x, 45, 5, 1, 1)
#|        head("BRIGHTNESS", str(cfg["bright"]))
#|        ctext("TAP: BRIGHTER   HOLD: DONE", 57, 1, TINY)
#|        if btn.down and not btn.done:
#|            box(0, 63, btn.ms() * 128 // HOLD_MS, 1, 1)
#|        ev = frame()
#|        if ev == TAP:
#|            cfg["bright"] = cfg["bright"] % 10 + 1
#|            screen.bright()
#|        elif ev == HOLD:
#|            return
#|
#|
#|def fast_screen():
#|    """Talking to the screen faster looks smoother, but some screens can't keep up. So ask, and undo if nobody answers."""
#|    cfg["fast"] = not cfg["fast"]
#|    screen.connect()
#|    screen.power(1)
#|    screen.bright()
#|    if not cfg["fast"]:
#|        return
#|    btn.forget()
#|    t = board.now
#|    while since(t) < 9000:
#|        holes(board.now // 40)
#|        panel(8, 6, 112, 52, 5)
#|        ctext("Does this look right?", 13)
#|        ctext("HOLD TO KEEP IT", 30, 1, TINY)
#|        ctext("Going back in %d" % (9 - since(t) // 1000), 42)
#|        if frame() == HOLD:
#|            return
#|    cfg["fast"] = 0
#|    screen.connect()
#|    screen.power(1)
#|    screen.bright()
#|
#|
#|def erase():
#|    btn.forget()
#|    t = board.now
#|    while True:
#|        cls()
#|        head("SCORES")
#|        ctext("Erase all high scores?", 24)
#|        ctext("HOLD: ERASE    TAP: KEEP", 44, 1, TINY)
#|        ev = frame()
#|        if ev == HOLD:
#|            cfg["best"] = {}
#|            sparks = Sparks()
#|            sparks.burst(64, 28, 30, 110, 700)
#|            t = board.now
#|            while since(t) < 700:
#|                cls()
#|                sparks.draw(60)
#|                frame()
#|            return
#|        if ev and since(t) > 200:
#|            return
#|
#|
#|def large(s):
#|    """A picture of a word in letters twice as big as the title font."""
#|    w = width(s, TITLE)
#|    cls()
#|    text(s, 0, 0, 1, TITLE)
#|    p = framebuf.FrameBuffer(bytearray(w * 2 * 3), w * 2, 18, framebuf.MONO_VLSB)
#|    for y in range(9):
#|        for x in range(w):
#|            if pixel(x, y):
#|                p.fill_rect(x * 2, y * 2, 2, 2, 1)
#|    return p, w * 2
#|
#|
#|GLOW = bytes((23, 32, 44, 42, 86, 63, 221, 171, 216, 214, 242, 224, 235, 155, 241))
#|
#|
#|def spark_show():
#|    """Sparks for whoever keeps tapping."""
#|    s = "".join([chr(v ^ (90 + i * 7 & 255)) for i, v in enumerate(GLOW)])
#|    sparks = Sparks()
#|    btn.forget()
#|    t = board.now
#|    nxt = 0
#|    while True:
#|        cls()
#|        if since(t) > nxt:
#|            nxt = since(t) + 260
#|            sparks.burst(random.randint(10, 118), random.randint(8, 54), 16, 90, 900)
#|        sparks.draw(40)
#|        n = min(len(s), since(t) // 70)
#|        w = width(s, TITLE)
#|        y = 27 + (sn(board.now // 6) >> 6)
#|        box(62 - w // 2, y - 3, w + 4, 15, 0)
#|        text(s[:n], 64 - w // 2, y, 1, TITLE)
#|        if frame() and since(t) > 900:
#|            return
#|
#|
#|def about():
#|    from bb.boot import logo, LOGO_MS
#|    name, w = large(MAKER.upper())
#|    btn.forget()
#|    t = board.now
#|    taps = 0
#|    sparks = Sparks()
#|    sky = [(random.randint(0, 127), random.randint(0, 63), random.randint(0, 7)) for i in range(20)]
#|    while True:
#|        s = since(t)
#|        if s < LOGO_MS + 500:
#|            logo(min(s, LOGO_MS))
#|        else:                                     # then the credit, big
#|            p = ease_back(min(256, (s - LOGO_MS - 500) * 256 // 500))
#|            cls()
#|            for x, y, k in sky:
#|                if (board.now >> 8) + k & 7:
#|                    pixel(x, y, 1)
#|            box(20, 6, 88, 10, 0)
#|            ctext("Made By", 6 - 20 + (20 * p >> 8))
#|            y = 22 + (50 * (256 - p) >> 8)
#|            box(62 - w // 2, y - 2, w + 4, 22, 0)
#|            blit(name, 64 - w // 2, y, 0)
#|            x = (s // 6) % 260 - 40                # a glint passes over the letters
#|            for k in range(5):
#|                line(x + k + 8, y - 1, x + k - 4, y + 19, 0)
#|            box(20, 49, 88, 7, 0)
#|            ctext("BREADBOARD OS " + VERSION, 50, 1, TINY)
#|            if s % 4000 > 2400:
#|                box(20, 57, 88, 7, 0)
#|                ctext("HOLD TO LEAVE", 58, 1, TINY)
#|        sparks.draw(60)
#|        ev = frame()
#|        if ev == HOLD:
#|            return
#|        if ev == TAP:
#|            taps += 1
#|            sparks.burst(random.randint(20, 108), 32, 12, 90, 600)
#|            if taps == 5:
#|                taps = 0
#|                spark_show()
#|
#|
#|def main():
#|    ui = List(rows())
#|    while True:
#|        cls()
#|        ui.draw()
#|        head("SETTINGS")
#|        ev = frame()
#|        if ev == TAP:
#|            ui.step()
#|        elif ev == HOLD:
#|            i = ui.sel
#|            if i == 9:
#|                break
#|            if i == 0:
#|                brightness()
#|            elif i == 1:
#|                cfg["turbo"] = not cfg["turbo"]
#|                set_speed()
#|                screen.connect()                  # the screen's timing depends on the chip's speed
#|                screen.power(1)
#|                screen.bright()
#|            elif i == 2:
#|                fast_screen()
#|            elif i == 3:
#|                cfg["h24"] = not cfg.get("h24")
#|            elif i == 4:
#|                cfg["saver"] = not cfg["saver"]
#|            elif i == 5:
#|                cfg["led"] = not cfg["led"]
#|                led.set(160)
#|                t = board.now
#|                while since(t) < 160:
#|                    frame()
#|                led.set(0)
#|            elif i == 6:
#|                from bb import tour
#|                tour.lesson()
#|            elif i == 7:
#|                erase()
#|            else:
#|                about()
#|            ui.items = rows()
#|            btn.forget()
#|            save_cfg()
#|    save_cfg()
#> /apps/terminal.py 7094
#|#: 5 Terminal
#|#: f0f8fcfe3f1f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f1f3ffefcf8f0ffffffff00000018b0e0400000000000000000000000000000000000ffffffffffffffff000000030100000000030303030000000000000000000000ffffffff0f1f3f7ffcf8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8fc7f3f1f0f
#|#: f0f8fcfe3f1f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f1f3ffefcf8f0ffffffff00000018b0e0400000000000000000000000000000000000ffffffffffffffff000000030100000000000000000000000000000000000000ffffffff0f1f3f7ffcf8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8fc7f3f1f0f
#|#: f0f8fcfe3f1f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f1f3ffefcf8f0ffffffff00000018b0e0400000808080000000000000000000000000ffffffffffffffff000000030100000000010101000303030300000000000000ffffffff0f1f3f7ffcf8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8fc7f3f1f0f
#|#: f0f8fcfe3f1f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f1f3ffefcf8f0ffffffff00000018b0e0400000808080008080800000000000000000ffffffffffffffff000000030100000000010101000101010003030303000000ffffffff0f1f3f7ffcf8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8fc7f3f1f0f
#|#: f0f8fcfe3f1f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f1f3ffefcf8f0ffffffff00000018b0e0400000808080008080800000000000000000ffffffffffffffff000000a3a1a0a0a0a0a1a121202121010003030303000000ffffffff0f1f3f7ffcf8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8fc7f3f1f0f
#|#: f0f8fcfe3f1f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f9f1f3ffefcf8f0ffffffff00000018b0e0400000808080008080800000000000000000ffffffffffffffff000000a3a1a0a0a0a0a1a1a1a0a1a1818000000000000000ffffffff0f1f3f7ffcf8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8f8fc7f3f1f0f
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# A real command line with one button: tap to pick a command, hold to run it.
#|from bb.core import *
#|
#|LINE = 9                         # height of a line
#|ROWS = 6                         # full lines on the screen above the prompt
#|
#|
#|def size(n):
#|    return "%d" % n if n < 1000 else "%dK" % (n // 1024) if n > 99999 else "%d.%dK" % (n // 1024, n % 1024 * 10 // 1024)
#|
#|
#|def uptime():
#|    s = ticks_ms() // 1000
#|    return "%dh %dm %ds" % (s // 3600, s // 60 % 60, s % 60)
#|
#|
#|def c_help():
#|    yield "tap   next command"
#|    yield "hold  run it"
#|    yield "exit  go home"
#|
#|
#|def c_fetch():
#|    yield "\tbreadboardOS " + VERSION
#|    yield "\tcpu RP2040 %dMHz" % (machine.freq() // 1000000)
#|    yield "\tram %dK free" % (gc.mem_free() // 1024)
#|    yield "\tup " + uptime()
#|    yield "\tby " + MAKER
#|
#|
#|def c_ls():
#|    for d in ("/apps/", "/games/"):
#|        for f in os.ilistdir(d):
#|            yield f[0], size(os.stat(d + f[0])[6])
#|
#|
#|def c_credits():
#|    yield "breadboardOS " + VERSION
#|    yield "Made By " + MAKER
#|    yield "one button, one breadboard"
#|
#|
#|def c_free():
#|    gc.collect()
#|    a, b = gc.mem_alloc(), gc.mem_free()
#|    yield "used", size(a)
#|    yield "free", size(b)
#|    n = a * 20 // (a + b)
#|    yield "[" + "#" * n + "-" * (20 - n) + "]"
#|
#|
#|def c_df():
#|    s = os.statvfs("/")
#|    yield "disk", size(s[2] * s[0])
#|    yield "free", size(s[3] * s[0])
#|
#|
#|def c_temp():
#|    t = temperature()
#|    yield "chip is %d.%d\x7fC" % (int(t), int(t * 10) % 10)
#|    yield "that is %d\x7fF" % int(t * 1.8 + 32.5)
#|
#|
#|def c_uptime():
#|    yield "up " + uptime()
#|
#|
#|def c_bench():
#|    yield "counting for a second..."
#|    n = 0
#|    t = ticks_ms()
#|    while ticks_diff(ticks_ms(), t) < 1000:
#|        for i in range(500):
#|            n += 1
#|    yield "%d,%03d loops a second" % (n // 1000, n % 1000)
#|    t = ticks_ms()
#|    for i in range(10):
#|        screen.all = True
#|        screen.show()
#|    yield "screen: %d full frames/s" % (10000 // max(1, ticks_diff(ticks_ms(), t)))
#|
#|
#|def c_i2c():
#|    yield "looking for chips..."
#|    for a in screen.i2c.scan():
#|        yield "found 0x%02x%s" % (a, "  (the screen)" if a == screen.addr else "")
#|
#|
#|def c_id():
#|    yield "this Pico's serial number:"
#|    yield "".join(["%02x" % b for b in machine.unique_id()])
#|
#|
#|def c_hexdump():
#|    d = os.urandom(96)
#|    for i in range(0, 96, 6):
#|        yield "%02x: " % i + " ".join(["%02x" % b for b in d[i:i + 6]])
#|
#|
#|def c_exit():
#|    yield "bye"
#|
#|
#|CMDS = (("help", c_help), ("fetch", c_fetch), ("ls apps games", c_ls), ("credits", c_credits), ("free", c_free), ("df", c_df),
#|        ("temp", c_temp), ("uptime", c_uptime), ("bench", c_bench), ("i2c scan", c_i2c), ("id", c_id),
#|        ("hexdump", c_hexdump), ("exit", c_exit))
#|
#|
#|class Term:
#|    def __init__(self):
#|        self.log = []            # lines: text, or (text, right side text)
#|        self.roll = 0            # leftover scroll in 1/16 pixels
#|        self.typed = ""
#|        self.pic = -99           # line where the little chip picture sits
#|
#|    def put(self, s):
#|        self.log.append(s)
#|        if len(self.log) > 30:
#|            self.log.pop(0)
#|            self.pic -= 1
#|        if len(self.log) > ROWS:
#|            self.roll += LINE * 16
#|
#|    def draw(self, prompt=True):
#|        cls()
#|        self.roll = glide(self.roll, 0, 60)
#|        n = len(self.log)
#|        first = max(0, n - ROWS - 1)
#|        y = (first - max(0, n - ROWS)) * LINE + (self.roll >> 4)
#|        for i in range(first, n):
#|            s = self.log[i]
#|            if isinstance(s, str):
#|                if s[:1] == "\t":                 # leave room for the chip picture
#|                    text(s[1:], 30, y)
#|                else:
#|                    text(s, 1, y)
#|            else:
#|                text(s[0], 1, y)
#|                rtext(s[1], 126, y)
#|            if i == self.pic:
#|                for k in range(3):
#|                    box(5 + k * 6, y + 5, 2, 24, 1)
#|                rbox(1, y + 9, 22, 16, 3)
#|                text("OS", 5, y + 13, 0, TITLE)
#|            y += LINE
#|        if prompt:
#|            y = min(n, ROWS) * LINE
#|            box(0, y, 128, 10, 0)
#|            x = text("bb:~$ " + self.typed, 1, y) + 2
#|            if board.now >> 8 & 1 or btn.down:
#|                box(x, y, 4, 8, 1)
#|            if btn.down and not btn.done:
#|                box(0, y + 9, min(128, btn.ms() * 128 // HOLD_MS), 1, 1)
#|
#|
#|def main():
#|    t = Term()
#|    t.put("breadboardOS terminal")
#|    k = 0
#|    word = CMDS[0][0]
#|    clock = 0
#|    while True:
#|        if since(clock) > 26:                     # erase and type like a person would
#|            clock = board.now
#|            if t.typed != word:
#|                if word.startswith(t.typed):
#|                    t.typed = word[:len(t.typed) + 1]
#|                else:
#|                    t.typed = t.typed[:-2]
#|        t.draw()
#|        ev = frame()
#|        if ev == TAP:
#|            k = (k + 1) % len(CMDS)
#|            word = CMDS[k][0]
#|        elif ev == HOLD:
#|            t.typed = word
#|            t.put("bb:~$ " + word)
#|            if word == "fetch":
#|                t.pic = len(t.log)
#|            t.typed = ""
#|            for s in CMDS[k][1]():
#|                t.put(s)
#|                if word == "fetch" and t.pic >= len(t.log):
#|                    t.pic = len(t.log) - 1
#|                w = board.now
#|                while since(w) < 70:
#|                    t.draw(False)
#|                    frame()
#|            if word == "exit":
#|                return
#|            btn.forget()
#> /apps/visuals.py 10942
#|#: 4 Visuals
#|#: f0f8fc3ecfeff7f7ffffff7f7f3f3f3f3f3f3f7f7ffffffff7f7efcf3efcf8f0ffffffffffff1f0701e0f0f8fcfe7e3e3e7efefcf8f0e001071ffffffffffffffffffffffffff8e080070f1f3f7f7e7c7c7e7f3f3f1f0780c0f0ffffffffffff0f1f3f7cf3f7efeffffffffefefcfcfcfcfcfcfcfefeffffffeff7f37d3f1f0f
#|#: f0f8fcfeffffffff7f3f1f1f1f8f8f8f8f8f8f0f1f1f3f7f7ffffffffefcf8f0ffffffff1f0301e0f8fcfeff3f1f0f8f8f0f1f3ffffefcf8e001030ffffffffffffffffff0c080071f3f7ffffcf8f0f1f1f0f8fcff7f3f1f0700c0f0ffffffff0f1f3f7ffffffffefefcf8f8f0f1f1f1f1f1f1f0f8f8fcfcfeffffff7f3f1f0f
#|#: f0f8fcfeff7f3f1f0f8f87c7c7e7e7e7e7e7e7c7c7c78f0f1f3f7ffffefcf8f0ffffff0300e0f8feffff3f0f07c7e3e3e3e3c7070f1ffffffefcf00001ffffffffffffc000073f7ffffffcf0e0c3c7c7c7c7c3e0f0f8ffff7f3f0f0080ffffff0f1f3f7ffffefcf8f0e1e3e3e7e7e7e7e7e7e7e7e3e3e1f0f8fcfeff7f3f1f0f
#|#: f0f8fc3e1f0f87c7e7e7f7f7f7fffffffffffffff7f7e7e7c7870f1f3efcf8f0ffffffe0fcffffff1f0703c1f1f0f8f8f8f8f0f1c103071ffffffffcf0ffffffffffff0f3ffffffff8e0c0838f0f1f1f1f1f0f8f83c0e0f8ffffff3f0fffffff0f1f3f7cf8f0e1e3e7e7efefffffffffffffffffefefe7e7e3e1f0f87c3f1f0f
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# Things to look at. Tap for the next one. Also used as the screensaver.
#|from bb.core import *
#|
#|
#|class Sea:
#|    """An ocean made of breadboard holes."""
#|    name = "SEA"
#|
#|    def draw(self):
#|        cls()
#|        t = board.now
#|        a, b, c = t // 9, t // 13, t // 21
#|        for z in range(11, 0, -1):
#|            f = 700 // (z + 3)
#|            y0 = 14 + 26 * f // 100
#|            k = 1 if z > 5 else 2 if z > 1 else 3
#|            for x in range(-10, 11):
#|                px = 64 + x * f // 9
#|                if 0 <= px < 128:
#|                    h = sn(x * 19 + a + z * 12) + sn(z * 37 - b) + (sn(x * 9 - c) >> 1)
#|                    box(px, y0 - (h * f >> 12), k, k, 1)
#|        x = 98 + (sn(t // 90) >> 5)               # a low moon
#|        blob(x, 2, 13)
#|        blob(x - 4, 1, 12, 0)
#|
#|
#|class Warp:
#|    """Flying through stars."""
#|    name = "WARP"
#|
#|    def __init__(self):
#|        self.s = [self.new() for i in range(46)]
#|
#|    def new(self):
#|        return [random.randint(-900, 900), random.randint(-500, 500), random.randint(90, 255)]
#|
#|    def draw(self):
#|        cls()
#|        v = 3 + (sn(board.now // 40) + 256) // 60
#|        v = v * board.dt // 25
#|        cx = 64 + (sn(board.now // 30) >> 5)
#|        for s in self.s:
#|            x, y, z = s
#|            x0, y0 = cx + x * 14 // z, 32 + y * 14 // z
#|            z -= v + 1
#|            if z < 6 or not (-12 < x0 < 140 and -12 < y0 < 76):
#|                s[:] = self.new()
#|                continue
#|            s[2] = z
#|            x1, y1 = cx + x * 14 // z, 32 + y * 14 // z
#|            line(x0, y0, x1, y1, 1)
#|            if z < 80:
#|                line(x0, y0 + 1, x1, y1 + 1, 1)
#|
#|
#|class Knot:
#|    """A knotted wire turning in space."""
#|    name = "KNOT"
#|
#|    def __init__(self):
#|        self.p = []
#|        n = 58
#|        for i in range(n):
#|            a = i * 2 * math.pi / n
#|            r = 2 + math.cos(3 * a)
#|            self.p.append((int(r * math.cos(2 * a) * 60), int(r * math.sin(2 * a) * 60), int(math.sin(3 * a) * 80)))
#|
#|    def draw(self):
#|        cls()
#|        t = board.now
#|        a, b = t // 14, t // 23
#|        ca, sa, cb, sb = cs(a), sn(a), cs(b), sn(b)
#|        lx = None
#|        for x, y, z in self.p + self.p[:1]:
#|            x, z = (x * ca - z * sa) >> 8, (x * sa + z * ca) >> 8
#|            y, z = (y * cb - z * sb) >> 8, (y * sb + z * cb) >> 8
#|            d = 420 + z
#|            px, py = 64 + x * 66 // d, 32 + y * 66 // d
#|            if lx is not None:
#|                if z < 40:
#|                    line(lx, ly, px, py, 1)
#|                    if z < -30:
#|                        line(lx + 1, ly, px + 1, py, 1)
#|                        line(lx, ly + 1, px, py + 1, 1)
#|                else:
#|                    pixel(px, py, 1)
#|                    pixel((lx + px) >> 1, (ly + py) >> 1, 1)
#|            lx, ly = px, py
#|
#|
#|class Plasma:
#|    """Slow lava made of dots."""
#|    name = "PLASMA"
#|
#|    def draw(self):
#|        t = board.now
#|        a, b, c = t // 11, t // 17, t // 23
#|        col = [sn(x * 7 + a) + sn(x * 4 - b) for x in range(32)]
#|        low = [bytes([d & 15 for d in p]) for p in DOTS]
#|        buf = screen.buf
#|        i = 0
#|        for y in range(8):
#|            r = sn(y * 23 + c) + sn(y * 11 + a) + 1024
#|            k = y * 9 + b
#|            row = [DOTS[min(16, max(0, (col[x] + r + sn(x * 8 + k) - 330) // 74))] for x in range(32)]
#|            buf[i:i + 128] = b"".join(row)
#|            i += 128
#|
#|
#|class Tunnel:
#|    """Falling through turning squares."""
#|    name = "TUNNEL"
#|
#|    def draw(self):
#|        cls()
#|        t = board.now
#|        z = t // 5 % 100
#|        cx, cy = 64 + (sn(t // 21) >> 4), 32 + (sn(t // 15) >> 5)
#|        for i in range(10):
#|            d = i * 100 + 100 - z
#|            r = 7400 // d
#|            if r > 130:
#|                continue
#|            a = t // 26 + (i * 100 - z + 100) * 7 // 60 + (t // 500) * 0
#|            x0, y0 = cs(a) * r >> 8, sn(a) * r >> 8
#|            f = d * 100 // 1000
#|            x, y = cx + (64 - cx) * f // 100, cy + (32 - cy) * f // 100
#|            q = ((x0, y0), (-y0, x0), (-x0, -y0), (y0, -x0))
#|            for k in range(4):
#|                u, v = q[k], q[(k + 1) & 3]
#|                line(x + u[0], y + u[1], x + v[0], y + v[1], 1)
#|                if r > 26:
#|                    line(x + u[0], y + u[1] + 1, x + v[0], y + v[1] + 1, 1)
#|
#|
#|class Life:
#|    """Conway's Game of Life on every pixel, 128 cells at a time using big numbers."""
#|    name = "LIFE"
#|
#|    def __init__(self):
#|        self.pic = bytearray(1024)
#|        self.fb = framebuf.FrameBuffer(self.pic, 128, 64, framebuf.MONO_HLSB)
#|        self.new()
#|
#|    def new(self):
#|        self.rows = [random.getrandbits(32) << 96 | random.getrandbits(32) << 64 | random.getrandbits(32) << 32
#|                     | random.getrandbits(32) for i in range(64)]
#|        self.rows = [a & (a >> 7 | a << 121) & ((1 << 128) - 1) | a >> 64 & a for a in self.rows]
#|        self.age = 0
#|
#|    def draw(self):
#|        full = (1 << 128) - 1
#|        rows = self.rows
#|        out = []
#|        mv = memoryview(self.pic)
#|        # each row: the sum of a cell and its left and right neighbors, as two bit planes
#|        ones, twos = [], []
#|        for a in rows:
#|            r = a >> 1 | (a & 1) << 127
#|            q = (a << 1 & full) | a >> 127
#|            x = a ^ r
#|            ones.append(x ^ q)
#|            twos.append(a & r | x & q)
#|        for y in range(64):
#|            u, d = (y - 1) & 63, (y + 1) & 63
#|            a = rows[y]
#|            o1, o2, o3 = ones[u], ones[y], ones[d]
#|            t1, t2, t3 = twos[u], twos[y], twos[d]
#|            x = o1 ^ o2
#|            s1 = x ^ o3                           # bit 0 of the count
#|            c = o1 & o2 | x & o3
#|            x = t1 ^ t2
#|            e = x ^ t3
#|            s2 = e ^ c                            # bit 1
#|            s4 = (t1 & t2 | x & t3) ^ (e & c)     # bit 2
#|            # alive next if the block of nine holds 3, or 4 and the cell itself is alive
#|            v = s1 & s2 & (s4 ^ full) | a & ((s1 | s2) ^ full) & s4
#|            out.append(v)
#|            mv[y * 16:y * 16 + 16] = v.to_bytes(16, "big")
#|        self.rows = out
#|        blit(self.fb, 0, 0)
#|        self.age += 1
#|        if self.age > 420:
#|            self.new()
#|
#|
#|class Party:
#|    """Fireworks."""
#|    name = "FIREWORKS"
#|
#|    def __init__(self):
#|        self.a = []              # sparks: x, y, vx, vy, life
#|        self.up = []             # rockets: x, y, vy, fuse
#|        self.next = 0
#|        self.first = True
#|
#|    def draw(self):
#|        if self.first:
#|            cls()
#|            self.first = False
#|        veil(15, random.randint(0, 15))                          # old light wears away instead of vanishing
#|        dt = board.dt
#|        if since(self.next) > 0:
#|            self.next = ticks_add(board.now, random.randint(350, 1100))
#|            self.up.append([random.randint(20, 108) * 256, 64 * 256, -random.randint(64, 84) * 256, random.randint(520, 700)])
#|        for r in self.up:
#|            r[1] += r[2] * dt // 1000
#|            r[2] += 46 * 256 * dt // 1000
#|            r[3] -= dt
#|            box(r[0] >> 8, r[1] >> 8, 1, 2, 1)
#|            if r[3] <= 0:
#|                n = random.randint(18, 30)
#|                v0 = random.randint(30, 50)
#|                for i in range(n):
#|                    a = i * 256 // n
#|                    v = v0 if n > 25 else random.randint(12, v0)
#|                    self.a.append([r[0], r[1], cs(a) * v, sn(a) * v, random.randint(500, 950)])
#|        self.up = [r for r in self.up if r[3] > 0]
#|        for s in self.a:
#|            s[0] += s[2] * dt // 1000
#|            s[1] += s[3] * dt // 1000
#|            s[3] += 30 * 256 * dt // 1000
#|            s[4] -= dt
#|            if s[4] > 620:
#|                box(s[0] >> 8, s[1] >> 8, 2, 2, 1)
#|            elif s[4] > 260 or board.now >> 5 & 1:
#|                pixel(s[0] >> 8, s[1] >> 8, 1)
#|        self.a = [s for s in self.a if s[4] > 0]
#|
#|
#|SHOW = (Sea, Warp, Knot, Plasma, Tunnel, Life, Party)
#|
#|
#|def swap(old):
#|    """Fade the current picture out."""
#|    t = board.now
#|    while since(t) < 160:
#|        veil(15 - (part(t, 160) >> 4))
#|        frame()
#|
#|
#|def main():
#|    i = 0
#|    while True:
#|        v = SHOW[i]()
#|        gc.collect()
#|        t = board.now
#|        while True:
#|            v.draw()
#|            p = since(t)
#|            if p < 1500:                          # a caption that slides in and out
#|                w = width(v.name, TINY) + 8
#|                k = ease_out(min(256, p * 256 // 250)) if p < 1250 else 256 - ease_in(min(256, (p - 1250) * 256 // 250))
#|                x = 3 - (w + 6) + ((w + 6) * k >> 8)
#|                rbox(x - 1, 52, w + 2, 11, 4, 0)
#|                rbox(x, 53, w, 9, 3)
#|                text(v.name, x + 4, 55, 0, TINY)
#|            ev = frame()
#|            if ev == TAP:
#|                break
#|            if ev == HOLD:
#|                return
#|        swap(v)
#|        i = (i + 1) % len(SHOW)
#|
#|
#|def saver():
#|    """Screensaver: a new scene every half minute, until the button is pressed."""
#|    i = 0
#|    begin = board.now
#|    dim = False
#|    while True:
#|        v = SHOW[i]()
#|        gc.collect()
#|        t = board.now
#|        while since(t) < 30000:
#|            v.draw()
#|            c = clock()
#|            if c and i == 0:
#|                text("%d:%02d" % (c[0] if cfg.get("h24") else c[0] % 12 or 12, c[1]), 4, 3, 1, TITLE)
#|            if since(t) % 10000 < 3000:           # the credit comes by now and then
#|                s = "MADE BY " + MAKER
#|                w = width(s, TINY)
#|                box(124 - w, 56, w + 4, 8, 0)
#|                text(s, 126 - w, 57, 1, TINY)
#|            frame()
#|            if btn.down:
#|                return
#|            if not dim and since(begin) > 600000:   # after ten minutes, turn the brightness right down
#|                dim = True
#|                screen.level(1)
#|        swap(v)
#|        i = (i + 1) % len(SHOW)
#> /bb/__init__.py 77
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#> /bb/boot.py 16093
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# Everything between "plugged in" and "home screen": the power button, startup checks, logo and loading screen.
#|from bb.core import *
#|
#|
#|def _copy(w, h):
#|    return framebuf.FrameBuffer(bytearray((h + 7) // 8 * w), w, h, framebuf.MONO_VLSB)
#|
#|
#|# ---------------------------------------------------------------- the power button
#|def gate(p, t, art):
#|    """The power symbol filling up with energy. p goes from 0 to 256."""
#|    sym, liquid, rest = art
#|    cls()
#|    n = p * 48 // 256
#|    for i in range(48):
#|        a = i * 16 // 3 - 64
#|        x, y = 64 + (cs(a) * 25 >> 8), 28 + (sn(a) * 25 >> 8)
#|        if i < n:
#|            box(x - 1, y - 1, 3, 3, 1)
#|        else:
#|            pixel(x, y, 1)
#|    # Fill the disc from the bottom with a wavy surface, and flip the symbol wherever the liquid covers it
#|    liquid.fill(0)
#|    top = 37 - p * 41 // 256
#|    x = 0
#|    for a in curve(37):
#|        for k in (x, 36 - x):
#|            s = max(a, top + (sn(t // 3 + k * 14) >> 7))
#|            if s < 37 - a:
#|                liquid.vline(k, s, 37 - a - s, 1)
#|        x += 1
#|    rest.fill(0)
#|    rest.blit(sym, 0, 0)
#|    rest.blit(liquid, 0, 0, 1, INV)
#|    liquid.blit(sym, 0, 0, 1, INV)
#|    blit(liquid, 46, 10, 0)
#|    blit(rest, 46, 10, 0)
#|    ctext("HOLD TO START" if p < 90 else "KEEP HOLDING" if p < 190 else "HERE WE GO", 58, 1, TINY)
#|
#|
#|def standby():
#|    """Sit in the dark until the button is held for three seconds, like a real power button."""
#|    cls()
#|    power_icon(54, 18)
#|    sym = _copy(37, 37)
#|    sym.blit(fb, -46, -10)
#|    art = (sym, _copy(37, 37), _copy(37, 37))
#|    cls()
#|    screen.show()
#|    screen.power(0)
#|    held = 0
#|    lit = False
#|    t = ticks_ms()
#|    while held < POWER_MS:
#|        n = ticks_ms()
#|        d = ticks_diff(n, t)
#|        t = n
#|        if btn.pin.value() == 0:
#|            held += d
#|        else:
#|            held -= d * 7                    # let go too early and it drains away
#|        if held <= 0:
#|            held = 0
#|            if lit:
#|                lit = False
#|                cls()
#|                screen.show()
#|                screen.power(0)
#|            led.set(12 + (sn(t >> 4) + 256) // 9)   # slow breathing while it sleeps
#|            sleep_ms(20)
#|        elif held > 40:
#|            p = min(256, held * 256 // POWER_MS)
#|            gate(p, t, art)
#|            screen.show()
#|            if not lit:
#|                lit = True
#|                screen.power(1)
#|            screen.level(20 + p * 200 // 256)
#|            led.set(20 + p * 220 // 256)
#|            sleep_ms(4)
#|    btn.poll()
#|    btn.mute()                               # keep holding all you like, this press is spent
#|    screen.bright()
#|    board.now = ticks_ms()
#|
#|
#|def ignite():
#|    """The full disc bursts, squashes into a line, and the line slides up to become the first screen."""
#|    t = board.now
#|    while since(t) < 230:
#|        spot(64, 28, 19 + ease_in(part(t, 230)) * 60 // 256)
#|        frame()
#|    t = board.now
#|    while since(t) < 170:
#|        cls()
#|        h = mix(32, 1, ease_out(part(t, 170)))
#|        box(0, 32 - h, 128, 2 * h, 1)
#|        frame()
#|    led.set(0)
#|    t = board.now
#|    while since(t) < 200:
#|        cls()
#|        hline(0, mix(32, 9, ease(part(t, 200))), 128, 1)
#|        frame()
#|
#|
#|# ---------------------------------------------------------------- startup checks
#|class Checks:
#|    """A list of real checks on the left, and a little Pico whose 40 pins wake up on the right."""
#|
#|    def __init__(self, jobs):
#|        self.jobs = jobs
#|        self.rows = []
#|        self.pins = 0
#|        self.t = board.now
#|
#|    def draw(self):
#|        cls()
#|        text("BREADBOARD OS " + VERSION, 0, 1, 1, TINY)
#|        rtext("BY " + MAKER, 127, 1, 1, TINY)
#|        hline(0, 9, 128, 1)
#|        y = 14
#|        for name, val in self.rows:
#|            x = text(name, 0, y, 1, TINY) + 3
#|            if val is None:
#|                n = since(self.t) // 40 % 12
#|                for k in range(n):
#|                    pixel(x + k * 3, y + 4, 1)
#|            else:
#|                e = 92 - width(val, TINY)
#|                for k in range(x, e - 2, 3):
#|                    pixel(k, y + 4, 1)
#|                text(val, e, y, 1, TINY)
#|            y += 7
#|        rbox(103, 14, 19, 49, 2)
#|        rbox(104, 15, 17, 47, 1, 0)
#|        box(108, 12, 9, 6, 1)
#|        rbox(108, 33, 9, 9, 1)
#|        pixel(110, 35, 0)
#|        if board.now >> 7 & 1:
#|            box(107, 21, 2, 2, 1)
#|        rect(114, 23, 4, 5, 1)
#|        box(110, 57, 5, 2, 1)
#|        for i in range(self.pins):
#|            if i < 20:
#|                box(100, 15 + i * 12 // 5, 3, 1, 1)
#|            else:
#|                box(122, 61 - (i - 20) * 12 // 5, 3, 1, 1)
#|
#|    def wait(self, ms, upto):
#|        t = board.now
#|        a = self.pins
#|        while since(t) < ms:
#|            self.pins = mix(a, upto, part(t, ms))
#|            self.draw()
#|            frame()
#|        self.pins = upto
#|
#|    def run(self):
#|        n = len(self.jobs)
#|        for i, (name, job) in enumerate(self.jobs):
#|            self.t = board.now
#|            self.rows.append((name, None))
#|            self.wait(90, self.pins)
#|            try:
#|                val = job()
#|            except Exception as e:
#|                sys.print_exception(e)
#|                val = "FAILED"
#|            if isinstance(val, int):               # count memory up like an old computer
#|                t = board.now
#|                while since(t) < 260:
#|                    self.rows[-1] = (name, "%dK" % (val * part(t, 260) >> 8))
#|                    self.draw()
#|                    frame()
#|                val = "%dK" % val
#|            self.rows[-1] = (name, val)
#|            self.wait(100, 40 * (i + 1) // n)
#|        self.wait(320, 40)
#|        t = board.now
#|        while since(t) < 260:
#|            self.draw()
#|            veil(16 - (part(t, 260) >> 4))
#|            frame()
#|
#|
#|# ---------------------------------------------------------------- the logo
#|# Ten breadboard holes grow into the letters of "breadboard", then a chip marked OS plugs in below and powers up.
#|_word = "breadboard"
#|_xs = (9, 21, 29, 41, 53, 65, 77, 89, 101, 109)
#|LOGO_MS = 3700
#|LIFT = 4                         # rows the picture moves up, to leave room for the credit
#|
#|
#|def _go(t, start, ms):
#|    p = (t - start) * 256 // ms
#|    return 0 if p < 0 else 256 if p > 256 else p
#|
#|
#|def logo(t):
#|    """Draw the logo at a moment in time. It has no memory, so it can also run backward."""
#|    cls()
#|    if t < 860:
#|        for gy in range(8):
#|            dy = abs(gy * 2 - 7)
#|            for gx in range(16):
#|                d = abs(gx * 2 - 15) + dy
#|                a = t - d * 15
#|                if a > 0:
#|                    b = t - 520 - (22 - d) * 9
#|                    s = 1 if a < 50 or 70 > b > 0 else 0 if b > 0 else 4 if a < 120 else 3 if a < 170 else 2
#|                    if s:
#|                        box(gx * 8 + 4 - (s >> 1), gy * 8 + 4 - (s >> 1), s, s, 1)
#|    if t > 420:
#|        for i in range(10):
#|            ch = _word[i]
#|            x = _xs[i]
#|            m = ease(_go(t, 420 + i * 24, 330))
#|            g = ease_back(_go(t, 700 + i * 24, 300))
#|            s = ease_out(_go(t, 960 + i * 34, 260))
#|            cx = mix(28 + i * 8, x + (3 if ch == "r" else 5), m)
#|            cy = mix(28, 22 - LIFT, m)
#|            if ch == "r":
#|                if s:
#|                    h = s * 10 >> 8
#|                    box(x, 27 - LIFT - h, 2, h, 1)
#|                    if s > 200:
#|                        box(x + 3, 17 - LIFT, 3, 1, 1)
#|                        box(x + 2, 18 - LIFT, 4, 1, 1)
#|                        box(x + 2, 19 - LIFT, 1, 1, 1)
#|                else:
#|                    blob(cx - 1, cy - 1, 3)
#|                continue
#|            d = 3 + (g * 7 >> 8)
#|            ring(cx - (d >> 1), cy - (d >> 1), d, 2)
#|            if s:
#|                if ch == "b" or ch == "d":
#|                    h = s * 15 >> 8
#|                    box(x if ch == "b" else x + 8, 27 - LIFT - h, 2, h, 1)
#|                elif ch == "a":
#|                    box(x + 8, 17 - LIFT, 2, s * 10 >> 8, 1)
#|                elif ch == "e":
#|                    box(x + 2, 21 - LIFT, s * 6 >> 8, 2, 1)
#|                    if s > 128:
#|                        box(x + 8, 23 - LIFT, 2, 2, 0)
#|    # the chip
#|    if t > 1330:
#|        y = 40 - LIFT + (34 * (256 - ease_back(_go(t, 1330, 340))) >> 8)
#|        on = t > 2060 or 1990 > t > 1950
#|        for k in range(6):
#|            box(50 + k * 5, y - 3, 2, 21, 1)
#|        rbox(45, y, 38, 15, 2, 1)
#|        if not on:
#|            rbox(46, y + 1, 36, 13, 2, 0)
#|        blob(43, y + 5, 5, 0)
#|        text("OS", 57, y + 3, 0 if on else 1, TITLE)
#|        # two wires run from the letters to the chip, then pulses race down them
#|        p = _go(t, 1600, 260) * 54 >> 8
#|        if p:
#|            blob(8, 30 - LIFT, 4)
#|            blob(116, 30 - LIFT, 4)
#|            v = min(p, 14)
#|            box(9, 33 - LIFT, 2, v, 1)
#|            box(117, 33 - LIFT, 2, v, 1)
#|            if p > 14:
#|                h = min(p - 14, 35)
#|                box(9, 47 - LIFT, h, 2, 1)
#|                box(119 - h, 47 - LIFT, h, 2, 1)
#|        if t > 1800:
#|            for q in range(5):
#|                p = _go(t, 1800 + q * 420, 300)
#|                if 0 < p < 256:
#|                    p = p * 49 >> 8
#|                    x, y = (8, 32 - LIFT + p) if p < 15 else (p - 7, 46 - LIFT)
#|                    rbox(x - 1, y - 1, 6, 6, 1, 0)
#|                    box(x, y, 4, 4, 1)
#|                    rbox(123 - x - 1, y - 1, 6, 6, 1, 0)
#|                    box(123 - x, y, 4, 4, 1)
#|        if t > 2060:
#|            e = (t - 2060) // 5
#|            if e < 66:
#|                rect(45 - e, 40 - LIFT - e, 38 + 2 * e, 15 + 2 * e, 1)
#|    p = _go(t, 2300, 380)
#|    if 0 < p < 256:                               # a glint slides over the letters
#|        x = p * 140 >> 8
#|        for k in range(4):
#|            line(x + k + 5, 11 - LIFT, x + k - 5, 27 - LIFT, 0)
#|    if t > 2350:                                  # the credit types itself in
#|        s = "MADE BY " + MAKER.upper()
#|        n = min(len(s), (t - 2350) // 45)
#|        x = text(s[:n], 64 - width(s, TINY) // 2, 58, 1, TINY)
#|        if n < len(s) or t % 500 < 250:
#|            box(x + 2, 58, 3, 5, 1)
#|
#|
#|def play_logo():
#|    t = board.now
#|    while since(t) < LOGO_MS:
#|        logo(since(t))
#|        if frame():
#|            break
#|    t = board.now
#|    while since(t) < 220:
#|        logo(LOGO_MS)
#|        veil(16 - (part(t, 220) >> 4))
#|        frame()
#|
#|
#|# ---------------------------------------------------------------- the loading screen
#|_say = ("LAYING OUT THE BOARD", "PLUGGING IN THE CHIP", "BENDING RESISTOR LEGS", "WHICH WAY DOES THE LED GO",
#|        "UNTANGLING WIRES", "DOUBLE CHECKING", "LETTING THE POWER IN")
#|
#|
#|def _led(x, y, on):
#|    rbox(x, y, 9, 8, 4)
#|    box(x, y + 5, 9, 4, 1)
#|    box(x - 1, y + 8, 11, 2, 1)
#|    if not on:
#|        rbox(x + 1, y + 1, 7, 6, 3, 0)
#|        box(x + 1, y + 5, 7, 3, 0)
#|    vline(x + 2, y + 10, 5, 1)
#|    vline(x + 6, y + 10, 5, 1)
#|
#|
#|def loading(jobs):
#|    """Build a circuit piece by piece while the real work happens. When the LED lights up, the OS is ready."""
#|    cls()
#|    rbox(2, 10, 124, 41, 4)
#|    rbox(3, 11, 122, 39, 3, 0)
#|    for y in (15, 21, 26, 36, 41, 46):
#|        for x in range(9, 122, 5):
#|            pixel(x, y, 1)
#|    for x in range(6, 122, 2):
#|        pixel(x, 31, 1)
#|    base = _copy(128, 64)
#|    base.blit(fb, 0, 0)
#|    begin = board.now
#|    n = 7
#|    shown = 0
#|    stage = 0
#|    t = begin                # when the current stage started
#|    while True:
#|        # one stage is about 300 ms and does one real job
#|        if since(t) > 300 and stage < n:
#|            stage += 1
#|            t = board.now
#|            if stage <= len(jobs):
#|                jobs[stage - 1]()
#|        blit(base, 0, 0)
#|
#|        def p(s, ms=300):     # progress of the piece that arrives in stage s
#|            return 0 if stage < s else 256 if stage > s else part(t, ms)
#|
#|        lit = stage >= n
#|        a = p(1)
#|        if a:
#|            y = 26 - 46 + (46 * ease_bounce(a) >> 8)
#|            for k in range(5):
#|                box(52 + k * 5, y - 3, 2, 17, 1)
#|            rbox(49, y, 28, 11, 2)
#|            blob(47, y + 3, 5, 0)
#|            text("OS", 57, y + 3, 0, TINY)
#|        a = p(2)
#|        if a:
#|            y = 21 - 36 + (36 * ease_bounce(a) >> 8)
#|            hline(18, y, 25, 1)
#|            rbox(23, y - 3, 15, 7, 2)
#|            for k in (26, 29, 34):
#|                box(k, y - 3, 1, 7, 0)
#|        a = p(3)
#|        if a:
#|            _led(103, 12 - 34 + (34 * ease_bounce(a) >> 8), lit)
#|        a = p(4)
#|        if a:
#|            bolt(9, 45, 18, 21, 5, 0, a)
#|            if a > 60:
#|                bolt(41, 21, 52, 23, 7, 0, (a - 60) * 256 // 196)
#|        a = p(5)
#|        if a:
#|            bolt(74, 23, 105, 27, 9, 0, a)
#|            if a > 60:
#|                bolt(109, 27, 117, 45, 6, 0, (a - 60) * 256 // 196)
#|        if lit:
#|            a = part(t, 700)
#|            for k in range(3):                    # current races along the wires to the LED
#|                q = (a * 3 - k * 60)
#|                if 0 < q < 256:
#|                    if q < 100:
#|                        x, y = bolt(9, 45, 18, 21, 5, q * 256 // 100, q * 256 // 100, 1, 1)
#|                    elif q < 170:
#|                        x, y = 18 + (q - 100) * 36 // 70, 20
#|                    else:
#|                        x, y = bolt(74, 23, 105, 27, 9, (q - 170) * 256 // 86, (q - 170) * 256 // 86, 1, 1)
#|                    blob(x - 3, y - 3, 7, 0)
#|                    blob(x - 2, y - 2, 5)
#|            r = 10 + (sn(board.now // 2) >> 7)
#|            for k in range(5):
#|                b = 128 + k * 32
#|                line(107 + (cs(b) * (r - 2) >> 8), 16 + (sn(b) * (r - 2) >> 8),
#|                     107 + (cs(b) * (r + 2) >> 8), 16 + (sn(b) * (r + 2) >> 8), 1)
#|        # words and bar
#|        box(0, 0, 128, 9, 0)
#|        want = min(256, (stage * 300 + min(300, since(t))) * 256 // ((n + 1) * 300))
#|        shown = max(shown, glide(shown, want, 60))
#|        text("MADE BY " + MAKER if lit else _say[min(stage, 6)], 2, 2, 1, TINY)
#|        rtext("%d%%" % (shown * 100 >> 8), 126, 2, 1, TINY)
#|        rbox(2, 55, 124, 6, 3)
#|        rbox(3, 56, 122, 4, 2, 0)
#|        w = shown * 120 >> 8
#|        if w > 3:
#|            rbox(4, 57, w, 2, 0)
#|            x = 4 + (board.now // 12) % 12
#|            while x < w:                          # little gaps flow along the bar like current
#|                box(x, 57, 2, 2, 0)
#|                x += 12
#|        if frame() == TAP and stage < n:          # tap to hurry up
#|            while stage < n:
#|                stage += 1
#|                if stage <= len(jobs):
#|                    jobs[stage - 1]()
#|            t = board.now
#|            shown = 230
#|        if stage >= n and since(t) > 900:
#|            break
#|    t = board.now
#|    while since(t) < 240:                         # the LED gets brighter until it fills the screen
#|        spot(107, 17, 6 + ease_in(part(t, 240)) * 128 // 256)
#|        frame()
#|    cls()
#|    box(0, 0, 128, 64, 1)
#|
#|
#|# ---------------------------------------------------------------- going to sleep
#|def shutdown():
#|    """Everything unplugs itself: the logo runs backward, then the picture collapses like an old TV."""
#|    btn.mute()
#|    t = board.now
#|    while since(t) < 260:
#|        veil(16 - (part(t, 260) >> 4))
#|        frame()
#|    t = board.now
#|    while since(t) < 1650:
#|        logo(max(0, 3400 - since(t) * 21 // 10))
#|        if since(t) > 1350:
#|            screen.level(max(1, 200 - (since(t) - 1350)))
#|        frame()
#|    screen.bright()
#|    t = board.now
#|    while since(t) < 130:
#|        cls()
#|        w = mix(64, 2, ease_out(part(t, 130)))
#|        box(64 - w, 31, 2 * w, 2, 1)
#|        frame()
#|    t = board.now
#|    while since(t) < 260:
#|        cls()
#|        if since(t) < 200:
#|            blob(62, 30, 4 if since(t) < 90 else 2)
#|        screen.level(max(0, 180 - since(t)))
#|        frame()
#|    cls()
#|    screen.show()
#|    screen.power(0)
#|    while btn.pin.value() == 0:                   # wait for the button to be let go
#|        sleep_ms(20)
#|    btn.poll()
#|    btn.forget()
#> /bb/home.py 10494
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# The home screen: app icons, open and close animations, screensaver and crash screen.
#|from bb.core import *
#|
#|APPS = "/apps"
#|NEW = "f0f8fcfeffffff3f3f3fffff3f3f3fffff3f3f3fffff3f3f3ffffffffefcf8f0ffffffffffc7c38000000383808080838380808083838000000307ffffffffffffffffffffe3c3010000c0c1010101c1c1010101c1c1010000c0e0ffffffffff0f1f3f7ffffffffcfcfcfffffcfcfcfffffcfcfcfffffcfcfcffffff7f3f1f0f"
#|BACK = (
#|    "f0f8fcfefffffffffffffffffffffffffffffffffffffffffffffffffefcf8f0ffffffffffffff7f3f1f0f07030100001f1f1f1f1f1f1f1f1f1ffffffffffffffffffffffffffefefcf8f0e0c0800000f8f8f8f8f8f8f8f8f8f8ffffffffffff0f1f3f7ffffffffffffffffffffffffeffffffffffffffffffffffff7f3f1f0f",
#|    "f0f8fcfefffffffffffffffffffffffffffffffffffffffffffffffffefcf8f0ffffffffffff7f3f1f0f07030100001f1f1f1f1f1f1f1f1f1ffffffffffffffffffffffffffefefcf8f0e0c0800000f8f8f8f8f8f8f8f8f8f8ffffffffffffff0f1f3f7ffffffffffffffffffffffeffffffffffffffffffffffffff7f3f1f0f",
#|    "f0f8fcfefffffffffffffffffffffffffffffffffffffffffffffffffefcf8f0ffffffffff7f3f1f0f07030100001f1f1f1f1f1f1f1f1f1ffffffffffffffffffffffffffefefcf8f0e0c0800000f8f8f8f8f8f8f8f8f8f8ffffffffffffffff0f1f3f7ffffffffffffffffffffeffffffffffffffffffffffffffff7f3f1f0f",
#|    "f0f8fcfefffffffffffffffffffffffffffffffffffffffffffffffffefcf8f0ffffffffffff7f3f1f0f07030100001f1f1f1f1f1f1f1f1f1ffffffffffffffffffffffffffefefcf8f0e0c0800000f8f8f8f8f8f8f8f8f8f8ffffffffffffff0f1f3f7ffffffffffffffffffffffeffffffffffffffffffffffffff7f3f1f0f",
#|)
#|SAD = "f8fcfcffffdcbc7cbcdffffcfcfcfcffdfbc7cbcdcfffffcfcf8fffffffffffdfeffbeddefefefefefefddbefffefdffffffffff0103030f0f030303030f0f030303030f0f030303030f0f030301"
#|
#|
#|class App:
#|    """The name and icon of an app sit in the first lines of its file, each starting with '#:'."""
#|
#|    def __init__(self, folder, fname):
#|        self.mod = fname[:-3]
#|        self.name = self.mod
#|        self.order = 50
#|        self.pics = []
#|        with open(folder + "/" + fname) as f:
#|            s = f.readline()
#|            if s.startswith("#:"):
#|                w = s[2:].split(None, 1)
#|                self.order = int(w[0])
#|                self.name = w[1].strip()
#|                s = f.readline()
#|                while s.startswith("#:"):
#|                    self.pics.append(picture(s[2:].strip(), 32, 32))
#|                    s = f.readline()
#|        if not self.pics:
#|            self.pics.append(picture(NEW, 32, 32))
#|
#|
#|class Back:
#|    """The last tile inside a folder."""
#|    mod = None
#|    name = "Go back"
#|    order = 999
#|
#|    def __init__(self):
#|        self.pics = [picture(h, 32, 32) for h in BACK]
#|
#|
#|def scan(folder=APPS):
#|    """Find every app in a folder. Drop in a new file and it shows up here."""
#|    apps = []
#|    for f in os.listdir(folder):
#|        if f.endswith(".py"):
#|            try:
#|                apps.append(App(folder, f))
#|            except Exception as e:
#|                sys.print_exception(e)
#|    apps.sort(key=lambda a: (a.order, a.name))
#|    return apps
#|
#|
#|def crash(e):
#|    """An app broke. Show what happened, then carry on."""
#|    sys.print_exception(e)
#|    btn.forget()
#|    sad = picture(SAD, 26, 20)
#|    kind = type(e).__name__
#|    words = str(e).split(" ")
#|    lines = [""]
#|    for w in words:
#|        if width(lines[-1] + " " + w, TINY) > 90 and lines[-1]:
#|            lines.append("")
#|        lines[-1] = (lines[-1] + " " + w).strip()
#|    t = board.now
#|    while True:
#|        cls()
#|        x = 3 + (sn(since(t) // 2) >> 7 if since(t) < 500 else 0)
#|        blit(sad, x, 8 + (sn(board.now // 12) >> 7), 0)
#|        text("OOPS", 36, 3, 1, TITLE)
#|        text(kind, 36, 16)
#|        for i, s in enumerate(lines[:4]):
#|            text(s, 36, 28 + i * 7, 1, TINY)
#|        if board.now >> 9 & 1:
#|            ctext("TAP TO GO HOME", 58, 1, TINY)
#|        if frame() and since(t) > 400:
#|            return
#|
#|
#|class Home:
#|    def __init__(self, folder=APPS):
#|        self.apps = scan(folder)
#|        self.sub = folder != APPS                # a folder inside the home screen, like the arcade
#|        if self.sub:
#|            self.apps.append(Back())
#|        self.at = 0              # which app is in the middle; keeps counting when it wraps around
#|        self.pos = 0             # the same, 256 per app, gliding toward it
#|        self.dim = dots(32, 32, 8)
#|        self.half = dots(32, 32, 12)
#|        self.temp = "%d\x7fC" % temperature()
#|        self.next = 0
#|        cls()                    # white corners, so a tile can melt into a white screen
#|        box(0, 0, 32, 32, 1)
#|        rbox(0, 0, 32, 32, 7, 0)
#|        self.corner = framebuf.FrameBuffer(bytearray(128), 32, 32, framebuf.MONO_VLSB)
#|        self.corner.blit(fb, 0, 0)
#|        self.glyph = framebuf.FrameBuffer(bytearray(128), 32, 32, framebuf.MONO_VLSB)
#|
#|    def app(self):
#|        return self.apps[self.at % len(self.apps)]
#|
#|    def draw(self, tile=True):
#|        """The whole home screen. With tile=False the middle icon is left out."""
#|        now = board.now
#|        pos = self.pos
#|        n = len(self.apps)
#|        holes(pos * 15 >> 8)
#|        k0 = (pos + 128) >> 8
#|        for k in (k0 - 2, k0 + 2, k0 - 1, k0 + 1, k0):
#|            x = 48 + ((k * 256 - pos) * 44 >> 8)
#|            if not -32 < x < 128:
#|                continue
#|            far = abs(x - 48)
#|            y = 16 + min(5, far * 5 // 40)
#|            if far < 3:
#|                if not tile:
#|                    continue
#|                y += (sn(now // 10) + 256) >> 8
#|            a = self.apps[k % n]
#|            rbox(x - 2, y - 2, 36, 36, 8, 0)
#|            blit(a.pics[(now // 140) % len(a.pics) if far < 22 else 0], x, y, 0)
#|            if far > 22:
#|                blit(self.dim, x, y, 1)
#|            elif far > 9:
#|                blit(self.half, x, y, 1)
#|        # status strip
#|        box(0, 0, 128, 10, 0)
#|        c = clock()
#|        if self.sub:
#|            m = self.apps[k0 % n].mod
#|            b = cfg["best"].get({"livewire": "wire", "plugit": "plug"}.get(m, m), 0)
#|            text("BEST %d" % b if b else "NEW GAME" if m else "", 2, 2, 1, TINY)
#|        elif c:
#|            h = c[0] if cfg.get("h24") else c[0] % 12 or 12
#|            text("%d%s%02d" % (h, ":" if now >> 9 & 1 else " ", c[1]), 2, 2, 1, TINY)
#|        else:
#|            m = now // 60000
#|            text("UP %dH%02d" % (m // 60, m % 60) if m > 59 else "UP %dM" % m, 2, 2, 1, TINY)
#|        if ticks_diff(now, self.next) > 0:
#|            self.next = ticks_add(now, 2000)
#|            self.temp = "%d\x7fC" % temperature()
#|        rtext(self.temp, 126, 2, 1, TINY)
#|        if now % 12000 > 3000:                   # the maker's name takes turns with a full credit
#|            ctext(MAKER, 2, 1, TINY)
#|        elif not self.sub:
#|            box(0, 0, 100, 10, 0)
#|            text("MADE BY " + MAKER, 2, 2, 1, TINY)
#|        # name of the app, sliding along with the icons
#|        box(0, 51, 128, 13, 0)
#|        d = pos - k0 * 256
#|        ctext(self.apps[k0 % n].name.upper(), 51, 1, TITLE, 64 - d * 96 // 128)
#|        # the row of holes at the bottom, with a pill on the current one
#|        x0 = 64 - n * 3
#|        for i in range(n):
#|            box(x0 + i * 6 + 2, 62, 2, 2, 1)
#|        p = pos % (n * 256) * 6 >> 8
#|        for x in (x0 + p, x0 + p - n * 6):
#|            if x > x0 - 6:
#|                box(x - 1, 62, 8, 2, 0)
#|                box(x, 62, 6, 2, 1)
#|
#|    def zoom(self, p):
#|        """The middle tile on its way between its place (0) and filling the screen (256)."""
#|        rbox(mix(48, 0, p), mix(16, 0, p), mix(32, 128, p), mix(32, 64, p), mix(7, 0, p), 1)
#|        blit(self.glyph, 48, mix(16, 7, p), 1)
#|
#|    def pick(self):
#|        a = self.app()
#|        self.glyph.fill(0)
#|        self.glyph.blit(a.pics[0], 0, 0)
#|        self.glyph.blit(self.corner, 0, 0, 0)
#|        return a
#|
#|    def land(self, ms=300):
#|        """A white screen shrinks back into the icon it came from."""
#|        self.pick()
#|        t = board.now
#|        while since(t) < ms:
#|            self.draw(False)
#|            self.zoom(256 - ease(part(t, ms)))
#|            frame()
#|
#|    def open(self):
#|        a = self.pick()
#|        name = a.name.upper()
#|        t = board.now
#|        while since(t) < 420:
#|            p = ease(part(t, 270))
#|            if p < 256:
#|                self.draw(False)
#|            self.zoom(p)
#|            if p > 120:
#|                ctext(name, 64 - (19 * ease_out(part(ticks_add(t, 160), 240)) >> 8), 0, TITLE)
#|            frame()
#|        gc.collect()
#|        try:
#|            m = __import__(a.mod)
#|            board.reveal = True
#|            board.rx, board.ry = 64, 24
#|            m.main()
#|        except Exception as e:
#|            board.reveal = 0
#|            crash(e)
#|        finally:                                 # give the memory back, whatever happened
#|            board.reveal = 0
#|            if a.mod in sys.modules:
#|                del sys.modules[a.mod]
#|            m = None
#|            gc.collect()
#|        btn.forget()
#|        t = board.now
#|        while since(t) < 230:
#|            spot(64, 32, ease_in(part(t, 230)) * 74 >> 8)
#|            frame()
#|        self.land()
#|
#|    def saver(self):
#|        try:
#|            m = __import__("visuals")
#|            m.saver()
#|        except Exception as e:
#|            sys.print_exception(e)
#|        finally:
#|            if "visuals" in sys.modules:
#|                del sys.modules["visuals"]
#|            m = None
#|            gc.collect()
#|        btn.forget()
#|        screen.bright()
#|
#|    def run(self):
#|        """Tap for the next app, hold to open."""
#|        self.land(420)
#|        quiet = board.now
#|        while True:
#|            self.pos = glide(self.pos, self.at * 256, 95)
#|            self.draw()
#|            if btn.down and not btn.done and btn.ms() > 90:     # brackets close in while you hold
#|                g = mix(15, 3, ease_out(min(256, btn.ms() * 256 // HOLD_MS)))
#|                for x in (48 - g, 78 + g):
#|                    for y in (16 - g, 46 + g):
#|                        box(x if x < 64 else x - 5, y, 7, 2, 1)
#|                        box(x, y if y < 32 else y - 5, 2, 7, 1)
#|            ev = frame()
#|            if ev or btn.down:
#|                quiet = board.now
#|            if ev == TAP:
#|                self.at += 1
#|            elif ev == HOLD:
#|                self.pos = self.at * 256
#|                if self.app().mod is None:
#|                    return
#|                self.open()
#|                quiet = board.now
#|            elif cfg["saver"] and since(quiet) > 60000:
#|                self.saver()
#|                quiet = board.now
#> /bb/tour.py 3219
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# The first-run tour: learn the two button moves by doing them.
#|from bb.core import *
#|from bb.ui import Sparks
#|
#|STEPS = ((TAP, "TAP", "to go to the next thing"),
#|         (HOLD, "HOLD", "to open, choose or leave"))
#|WELL = ("NICE", "YOU GOT IT")
#|
#|
#|def scene(press, finger):
#|    """A push button seen from the side, and a finger above it."""
#|    y = 33 + press
#|    for x in (43, 82):
#|        box(x, 46, 3, 5, 1)
#|    rbox(55, y, 18, 12, 3)
#|    rbox(46, 40, 36, 10, 2)
#|    rbox(47, 41, 34, 8, 1, 0)
#|    if finger is not None:
#|        f = y - 23 - finger
#|        rbox(57, f, 14, 23, 7)
#|        rbox(58, f, 12, 22, 6, 0)
#|        rbox(61, f + 13, 6, 7, 3)
#|        rbox(62, f + 14, 4, 5, 2, 0)
#|
#|
#|def show(ev):
#|    """How far down the example finger is at this moment, for each move."""
#|    t = board.now % 1700
#|    if ev == TAP:
#|        return 4 if 500 < t < 640 else 0
#|    return 4 if 400 < t < 1250 else 0
#|
#|
#|def page(i, ev, title, words, sparks):
#|    done = 0
#|    t = board.now
#|    lift = 7 * 16
#|    while True:
#|        cls()
#|        p = 4 if btn.down else show(ev)
#|        lift = glide(lift, 0 if p or btn.down else 7 * 16, 50)
#|        scene(p, None if done else lift >> 4)
#|        box(0, 0, 128, 13, 0)
#|        slide = 70 - (70 * ease_out(part(t, 300)) >> 8)
#|        ctext(WELL[i] if done else title, 2, 1, TITLE, 64 + (0 if done else slide))
#|        if not done:
#|            ctext(words, 54, 1, BODY, 64 - slide)
#|            if ev == HOLD and btn.down and not btn.done:
#|                box(39, 52, btn.ms() * 50 // HOLD_MS, 1, 1)
#|        for k in range(2):
#|            ring(3, 20 + k * 9, 5, 1)
#|            if k < i or (k == i and done):
#|                blob(4, 21 + k * 9, 3)
#|        sparks.draw(90)
#|        e = frame()
#|        if not done and e == ev:
#|            done = board.now or 1
#|            for x in (40, 64, 88):
#|                sparks.burst(x, 26, 8, 70, 700)
#|        if done and since(done) > 850:
#|            return
#|
#|
#|def lesson():
#|    """Give the tour, then forget it again to save memory."""
#|    try:
#|        main()
#|    finally:
#|        import bb
#|        del bb.tour
#|        del sys.modules["bb.tour"]
#|        gc.collect()
#|
#|
#|def main():
#|    sparks = Sparks()
#|    t = board.now
#|    btn.forget()
#|    while True:                                  # hello
#|        cls()
#|        p = ease_back(part(t, 500))
#|        ctext("HELLO!", 12 - 30 + (30 * p >> 8), 1, TITLE)
#|        ctext("You only need one button.", 29)
#|        ctext("Here is how it works.", 40)
#|        if since(t) > 900 and board.now >> 9 & 1:
#|            ctext("TAP TO START", 56, 1, TINY)
#|        if frame() and since(t) > 500:
#|            break
#|    for i, (ev, title, words) in enumerate(STEPS):
#|        page(i, ev, title, words, sparks)
#|    t = board.now
#|    btn.forget()
#|    while True:
#|        cls()
#|        power_icon(54, 4)
#|        ctext("Hold for 3 seconds", 29)
#|        ctext("anywhere to switch off.", 40)
#|        if board.now >> 9 & 1:
#|            ctext("TAP TO FINISH", 56, 1, TINY)
#|        if frame() == TAP and since(t) > 300:
#|            break
#|    t = board.now
#|    while since(t) < 260:
#|        spot(64, 32, ease_in(part(t, 260)) * 74 >> 8)
#|        frame()
#> /bb/ui.py 4769
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# Shared interface parts for apps: headers, lists, sparks and the end card for games.
#|from bb.core import *
#|
#|
#|def head(title, right=""):
#|    """The title strip at the top of an app."""
#|    box(0, 0, 128, 14, 0)
#|    text(title, 2, 1, 1, TITLE)
#|    if right:
#|        rtext(right, 126, 4, 1, TINY)
#|    for x in range(0, 128, 4):
#|        box(x, 12, 2, 1, 1)
#|
#|
#|def switch(x, y, on):
#|    """A 15 x 8 on/off switch."""
#|    rbox(x, y, 15, 8, 4)
#|    if on:
#|        blob(x + 8, y + 1, 6, 0)
#|    else:
#|        rbox(x + 1, y + 1, 13, 6, 3, 0)
#|        blob(x + 2, y + 2, 4)
#|
#|
#|class List:
#|    """A list with a highlight that glides from row to row.
#|    Each item is a text, or (text, right side) where the right side is a text or True/False for a switch."""
#|
#|    def __init__(self, items, y=15, rows=4, h=12):
#|        self.items = items
#|        self.y = y
#|        self.rows = rows
#|        self.h = h
#|        self.sel = 0
#|        self.at = 0
#|        self.top = 0
#|
#|    def step(self, n=1):
#|        self.sel = (self.sel + n) % len(self.items)
#|
#|    def draw(self):
#|        n, h = len(self.items), self.h
#|        self.sel = min(self.sel, n - 1)
#|        self.at = glide(self.at, self.sel * h * 16, 70)
#|        self.top = glide(self.top, max(0, min(self.sel - 1, n - self.rows)) * h * 16, 90)
#|        oy = self.y - (self.top >> 4)
#|        for i in range(n):
#|            y = oy + i * h
#|            if self.y - h < y < 64:
#|                it = self.items[i]
#|                r = None
#|                if not isinstance(it, str):
#|                    it, r = it
#|                text(it, 6, y + 2)
#|                if r is True or r is False:
#|                    switch(105, y + 2, r)
#|                elif r:
#|                    rtext(r, 119, y + 2)
#|        y = oy + (self.at >> 4)
#|        invert(1, y, 122, h - 1)
#|        for x in (1, 122):
#|            pixel(x, y, 0)
#|            pixel(x, y + h - 2, 0)
#|        if btn.down and not btn.done:                     # fills up while you hold
#|            box(6, y + h - 3, min(112, btn.ms() * 112 // HOLD_MS), 1, 0)
#|        if n > self.rows:                                 # scroll bar
#|            for k in range(self.y + 1, 63, 3):
#|                pixel(126, k, 1)
#|            t = 47 * self.rows // n
#|            box(125, self.y + (47 - t) * (self.top >> 4) // max(1, (n - self.rows) * h), 3, t, 1)
#|
#|
#|class Sparks:
#|    """Bits that fly out from a point and burn away."""
#|
#|    def __init__(self):
#|        self.a = []
#|
#|    def burst(self, x, y, n=12, speed=70, ms=500):
#|        for i in range(n):
#|            a = random.randint(0, 255)
#|            v = random.randint(speed // 3, speed)
#|            self.a.append([x * 256, y * 256, cs(a) * v, sn(a) * v, random.randint(ms // 2, ms)])
#|
#|    def draw(self, gravity=0):
#|        dt = board.dt
#|        for s in self.a:
#|            s[0] += s[2] * dt // 1000
#|            s[1] += s[3] * dt // 1000
#|            s[3] += gravity * 256 * dt // 1000
#|            s[4] -= dt
#|            k = 2 if s[4] > 220 else 1
#|            box(s[0] >> 8, s[1] >> 8, k, k, 1)
#|        self.a = [s for s in self.a if s[4] > 0]
#|
#|
#|def quitting():
#|    """For games: True once the button has been held for a full second. A warning shows up first."""
#|    h = btn.ms()
#|    if h < 480 or btn.muted:
#|        return False
#|    rbox(27, 51, 74, 13, 5, 0)
#|    rbox(28, 52, 72, 11, 4)
#|    ctext("KEEP HOLDING TO QUIT" if h < 1000 else "BYE", 54, 0, TINY, 65)
#|    box(32, 60, min(64, (h - 480) * 64 // 520), 1, 0)
#|    return h >= 1000
#|
#|
#|def results(name, score):
#|    """The end card for a game. Returns True to play again, False to leave."""
#|    top, new = best(name, score)
#|    back = framebuf.FrameBuffer(bytearray(1024), 128, 64, framebuf.MONO_VLSB)
#|    veil(6)
#|    back.blit(fb, 0, 0)
#|    sparks = Sparks()
#|    btn.forget()
#|    t = board.now
#|    pop = 0
#|    while True:
#|        blit(back, 0, 0)
#|        y = 70 - (62 * ease_back(part(t, 420)) >> 8)
#|        panel(22, y, 84, 47, 5)
#|        n = score * ease_out(part(ticks_add(t, 300), 700)) >> 8
#|        ctext("SCORE", y + 5, 1, TINY)
#|        ctext(str(n), y + 13, 1, TITLE)
#|        if new:
#|            if since(t) > 900:
#|                if board.now >> 8 & 1:
#|                    ctext("NEW BEST", y + 26, 1, TINY)
#|                if since(t) > pop:
#|                    pop = since(t) + 420
#|                    sparks.burst(random.randint(20, 108), random.randint(6, 30), 9, 60, 600)
#|        else:
#|            ctext("BEST %d" % top, y + 26, 1, TINY)
#|        hline(28, y + 35, 72, 1)
#|        ctext("TAP AGAIN   HOLD QUIT", y + 38, 1, TINY)
#|        sparks.draw(60)
#|        ev = frame()
#|        if since(t) > 450:
#|            if ev == TAP:
#|                return True
#|            if ev == HOLD:
#|                return False
#> /games/firewall.py 7907
#|#: 5 Firewall
#|#: f0f8fcfeffffffffff7fffffffffffffffffff7ffffffffffffffffffefcf8f0ffffffff878f9fbfbf8081878fbf83878f9fbf8080838fbf878f9fbfbffffffffffffffff88888888f888888f88888888f888888f88888888f888888ffffffff0f1f3f7ff8f8f8f8fff8f8f8f8f8f8f8fff8f8f8f8f8f8f8fff8f8f87f3f1f0f
#|#: f0f8fcfeffffffffffffffffffff3f7ffffffffffffffffffffffffffefcf8f0ffffffff8181879fbf83838f9fbf80808187bf83838f9fbf8081838fbffffffffffffffff88888888f888888f88888888f888888f88888888f888888ffffffff0f1f3f7ff8f8f8f8fff8f8f8f8f8f8f8fff8f8f8f8f8f8f8fff8f8f87f3f1f0f
#|#: f0f8fcfeffffffffffff3ffffffffffffffffffffffffffffffffffffefcf8f0ffffffffbf878f9fbf8f8080839f9f81838fbf8f808187bf9f83878fbffffffffffffffff88888888f888888f88888888f888888f88888888f888888ffffffff0f1f3f7ff8f8f8f8fff8f8f8f8f8f8f8fff8f8f8f8f8f8f8fff8f8f87f3f1f0f
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# Things from the internet roll toward your computer. Tap to zap the bugs under the beam,
#|# and keep your finger still for everything else. Later on, some bugs wear a disguise.
#|from bb.core import *
#|from bb.ui import Sparks, results, quitting
#|
#|GOOD = [(picture("ff0305050909110909050503ff01010101010101010101010101", 13, 9), 13, 9), (picture("0e1f3f7ffefcfe7f3f1f0e0000000000010000000000", 11, 9), 11, 9),
#|        (picture("1e332121331e0c0c3c0c3c0c3c", 13, 6), 13, 6), (picture("ff81cdedc181e1f1f9f1e181ff01010101010101010101010101", 13, 9), 13, 9)]
#|BUG = [(picture("885079feacbcbcbcacfe79508800000100000100010000010000", 13, 9), 13, 9), (picture("50517afeacbcbcbcacfe7a515000010000000100010000000100", 13, 9), 13, 9)]
#|VIRUS = (picture("20fafcf67e7f7ef6fcfa200002010303070303010200", 11, 11), 11, 11)
#|GATE = 52                        # where the beam comes down
#|BELT = 50
#|
#|
#|def computer(mood, t):
#|    """Your computer, on the left. mood: 0 calm, 1 happy, 2 hurt."""
#|    dx = random.randint(-1, 1) if mood == 2 else 0
#|    rbox(2 + dx, 26, 26, 19, 3)
#|    rbox(4 + dx, 28, 22, 15, 2, 0)
#|    box(12 + dx, 45, 6, 3, 1)
#|    rbox(7 + dx, 47, 16, 3, 1)
#|    x = 15 + dx
#|    if mood == 2:
#|        for k in (-5, 5):
#|            line(x + k - 1, 32, x + k + 1, 34, 1)
#|            line(x + k + 1, 32, x + k - 1, 34, 1)
#|        ring(x - 2, 37, 5, 1)
#|    else:
#|        h = 1 if t % 2900 < 120 else 3
#|        box(x - 5, 32 + (3 - h) // 2, 2, h, 1)
#|        box(x + 4, 32 + (3 - h) // 2, 2, h, 1)
#|        hline(x - 2, 39 if mood else 38, 5, 1)
#|        if mood:
#|            pixel(x - 3, 38, 1)
#|            pixel(x + 3, 38, 1)
#|
#|
#|def play():
#|    sparks = Sparks()
#|    items = []                   # [x in 1/256 px, picture number, is it bad, wears a disguise]
#|    gap = 0
#|    made = 0
#|    score = 0
#|    lives = 3
#|    fired = -9999
#|    mood, moody = 0, 0
#|    note, noted = "", -9999
#|    turn = 0
#|    begin = board.now
#|    over = 0
#|    btn.forget()
#|    while True:
#|        dt = board.dt
#|        t = board.now
#|        speed = 32 + min(62, made * 9 // 10)
#|        if over:
#|            speed = 0
#|        step = speed * dt * 256 // 1000
#|        turn += step
#|
#|        gap -= step
#|        if gap < 0 and since(begin) > 500:
#|            made += 1
#|            bad = random.randint(0, 99) < 48
#|            trick = bad and made > 12 and random.randint(0, 99) < min(55, 15 + made)
#|            n = random.randint(0, 3) if trick or not bad else random.randint(4, 5)
#|            items.append([136 * 256, n, bad, trick])
#|            gap = (random.randint(28, 46) + speed // 9) * 256
#|
#|        # the beam
#|        zap = False
#|        if btn.hit and not over and since(fired) > 170:
#|            fired = t
#|            zap = True
#|            led.set(255)
#|        if zap:
#|            for it in items:
#|                if abs((it[0] >> 8) - GATE) <= 9:
#|                    x = it[0] >> 8
#|                    it[0] = -99 * 256
#|                    noted = t
#|                    if it[2]:
#|                        score += 1
#|                        note = "ZAP"
#|                        sparks.burst(x, 44, 14, 100, 500)
#|                    else:
#|                        lives -= 1
#|                        note = "THAT WAS GOOD"
#|                        mood, moody = 2, t
#|                        sparks.burst(x, 44, 6, 50, 400)
#|                    break
#|
#|        # the background: ones and zeros drifting down behind everything
#|        cls()
#|        for i in range(12):
#|            x = 34 + i * 8 + (i & 1) * 2
#|            q = 12 + (t // (34 + i * 7 % 23) + i * 31) % 34
#|            if q < 40:
#|                text("01"[(t >> 9) + i & 1], x, q, 1, TINY)
#|
#|        # the belt
#|        box(0, BELT, 128, 2, 1)
#|        a = turn >> 5
#|        for x in range(4, 130, 12):
#|            ring(x - 4, BELT + 3, 9, 1)
#|            pixel(x + (cs(-a) * 2 >> 8), BELT + 7 + (sn(-a) * 2 >> 8), 1)
#|        hline(0, 63, 128, 1)
#|
#|        # what is on it
#|        for it in items:
#|            it[0] -= step
#|            x = it[0] >> 8
#|            pic = None
#|            if it[3] and (92 < x < 99 or 74 < x < 79):  # the disguise slips for a moment
#|                pic = BUG[t >> 6 & 1]
#|            elif it[1] == 4:
#|                pic = BUG[t >> 7 & 1]
#|            elif it[1] == 5:
#|                pic = VIRUS
#|            else:
#|                pic = GOOD[it[1]]
#|            p, w, h = pic
#|            hop = abs(sn(t // 3 + it[1] * 40)) >> 7 if it[2] and not it[3] else 0
#|            box(x - w // 2 - 1, BELT - h - hop - 2, w + 2, h + 2, 0)
#|            blit(p, x - w // 2, BELT - h - hop - 1, 0)
#|            if x < 30 and it[0] > -50 * 256:           # it reached the computer
#|                it[0] = -99 * 256
#|                moody = t
#|                if it[2]:
#|                    lives -= 1
#|                    mood = 2
#|                    note, noted = "INFECTED", t
#|                    sparks.burst(22, 38, 12, 90, 500)
#|                else:
#|                    score += 1
#|                    mood = 1
#|        items = [it for it in items if it[0] > 0]
#|        if since(moody) > 600:
#|            mood = 0
#|        box(0, 24, 31, 26, 0)
#|        computer(mood, t)
#|
#|        # the gate
#|        s = since(fired)
#|        rbox(GATE - 8, 11, 17, 7, 2)
#|        rbox(GATE - 3, 17, 7, 3, 1)
#|        if s > 170:
#|            box(GATE - 6, 14, 13, 1, 0)
#|        else:
#|            box(GATE - 6, 14, 13 * s // 170, 1, 0)
#|        if s < 110:
#|            box(GATE - 1, 20, 3, BELT - 20, 1)
#|            for k in range(20, BELT, 4):
#|                pixel(GATE + random.randint(-4, 4), k, 1)
#|            rbox(GATE - 5, BELT - 2, 11, 3, 1)
#|        else:
#|            for k in range(22, BELT - 1, 5):
#|                pixel(GATE, k, 1)
#|            if s > 60:
#|                led.set(0)
#|        sparks.draw(60)
#|
#|        # score, lives and notes
#|        box(0, 0, 128, 10, 0)
#|        text(str(score), 2, 0, 1, TITLE)
#|        for i in range(3):
#|            x = 119 - i * 10
#|            if i < lives:
#|                blob(x, 1, 4)
#|                blob(x + 3, 1, 4)
#|                box(x + 1, 4, 5, 1, 1)
#|                box(x + 2, 5, 3, 1, 1)
#|                pixel(x + 3, 6, 1)
#|            else:
#|                pixel(x + 3, 4, 1)
#|        if since(noted) < 700 and note:
#|            w = width(note, TINY)
#|            q = 25 - since(noted) // 140
#|            box(85 - w // 2 - 2, q - 2, w + 4, 9, 0)
#|            ctext(note, q, 1, TINY, 85)
#|        elif since(begin) < 4500:
#|            ctext("TAP TO ZAP BUGS ONLY", 2, 1, TINY, 58)
#|        if mood == 2 and since(moody) < 200:
#|            screen.roll(random.randint(0, 1))
#|        else:
#|            screen.roll(0)
#|        if lives <= 0 and not over:
#|            over = t
#|        if over and since(over) > 900:
#|            led.set(0)
#|            return score
#|        bye = not over and quitting()
#|        frame()
#|        if bye:
#|            best("firewall", score)
#|            led.set(0)
#|            screen.roll(0)
#|            return None
#|
#|
#|def main():
#|    while True:
#|        score = play()
#|        screen.roll(0)
#|        if score is None or not results("firewall", score):
#|            return
#> /games/littlemoon.py 8403
#|#: 6 Little Moon
#|#: f0f8fcfeffffffffbfffffffefffffefffffffefffffffbffffffffffefcf8f0ffffffffeffffeffff1f0f070301317979310103070f1fffff3e1f1f1f1f3ffffffffffff6ff7ffffff8f0e0c0808080808080c0e0f0f8ffff7cf8f8f8f8fcff0f1f3f7ffffffffffdfffffff7ffffffeffffff7fffffffdffffffff7f3f1f0f
#|#: f0f8fcfeffffffffbfffffffefffffefffffffefffffffbffffffffffefcf8f0ffffffffeffffeffff1f0f07030101010101317b7f3f1ffffffeffeffffffffffffffffff6ff7ffffff8fcfcd8808080808080c06070787ffffffff7feffffff0f1f3f7ffffffffffdfffffff7ffffffeffffff0e0e0e0e0f0ffffff7f3f1f0f
#|#: f0f8fcfeffffffffbfffffffefffffefffffffefffffffbffffffffffefcf8f0ffffffffeffffeffff1f0f070301010101010103070f1ffffffeffeffffffffffffffffff6ff7fff7f787060c08098bcbc9880c0e0f0f8ffff7ffff7feffffff0f1f3f7ffffffff0e0e0e0e0f0ffffffeffffff7fffffffdffffffff7f3f1f0f
#|#: f0f8fcfeffffffffbfffffffefffffefffffffefffffffbffffffffffefcf8f0ff3f1f1f1f1f3effff1f0f070301010101010103070f1ffffffeffeffffffffffffcf8f8f8f87cfffffeffefc6808080808080ccecf0f8ffff7ffff7feffffff0f1f3f7ffffffffffdfffffff7ffffffeffffff7fffffffdffffffff7f3f1f0f
#|#: f0f8fcfeffffff0f070707070fffffefffffffefffffffbffffffffffefcf8f0ffffffffeffffffffe1e0e060301010101010103070f1ffffffeffeffffffffffffffffff6ff7ffffff8f0e0c080868f8f8680c0e0f0f8ffff7ffff7feffffff0f1f3f7ffffffffffdfffffff7ffffffeffffff7fffffffdffffffff7f3f1f0f
#|#: f0f8fcfeffffffffbfffffffefffffefffffff0f070707070ffffffffefcf8f0ffffffffeffffeffff3f7f7f3301010101010103060e1efeffffffeffffffffffffffffff6ff7ffffff8f0e0c0808080808080c3e3f0f8ffff7ffff7feffffff0f1f3f7ffffffffffdfffffff7ffffffeffffff7fffffffdffffffff7f3f1f0f
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# You are a small moon circling a planet. Tap to turn around.
#|# Dodge the comets that rain down, and pick up the stars that land on your path.
#|from bb.core import *
#|from bb.ui import Sparks, results, quitting
#|
#|CX, CY = 64, 37                  # middle of the planet
#|PATH = 21                        # how far out the moon circles
#|
#|
#|def star(x, y, k):
#|    """A twinkling four pointed star."""
#|    n = 3 if k else 2
#|    hline(x - n, y, 2 * n + 1, 1)
#|    vline(x, y - n, 2 * n + 1, 1)
#|    box(x - 1, y - 1, 3, 3, 1)
#|    pixel(x, y, 0)
#|
#|
#|def play():
#|    sparks = Sparks()
#|    a = 192 * 64                 # the angle of the moon, 256 * 64 is a full circle
#|    way = 1
#|    comets = []                  # [angle, distance in 1/256 px, speed]
#|    wait = 1400                  # ms until the next comet
#|    goal = None                  # the star: [angle, when it came]
#|    score = 0
#|    rings = []                   # shock waves: [when, x, y]
#|    quake = -9999
#|    begin = board.now
#|    dead = 0
#|    trail = [a] * 8
#|    sky = [(random.randint(0, 127), random.randint(12, 63), random.randint(0, 7)) for i in range(16)]
#|    pops = []
#|    btn.forget()
#|    while True:
#|        dt = board.dt
#|        t = board.now
#|        age = since(begin)
#|        turn = 74 + min(46, age // 1400)               # how fast the moon goes
#|        if btn.hit and not dead:
#|            way = -way
#|            x, y = CX + (cs(a >> 6) * PATH >> 8), CY + (sn(a >> 6) * PATH >> 8)
#|            sparks.burst(x, y, 5, 45, 260)
#|        if not dead:
#|            a += way * turn * dt * 64 // 1000
#|            trail.pop()
#|            trail.insert(0, a)
#|        mx, my = CX + (cs(a >> 6) * PATH >> 8), CY + (sn(a >> 6) * PATH >> 8)
#|
#|        # comets are aimed at where you are going to be, more or less
#|        wait -= dt
#|        if wait < 0 and not dead:
#|            v = 26 + min(34, age // 1500)
#|            eta = (80 - PATH) * 1000 // v
#|            b = (a >> 6) + way * turn * eta // 1000 + random.randint(-34, 34)
#|            comets.append([b & 255, 80 * 256, v])
#|            wait = max(560, 1900 - age // 40) + random.randint(-200, 300)
#|            if age > 20000 and random.randint(0, 3) == 0:   # sometimes one from the other side as well
#|                comets.append([b + 128 & 255, 86 * 256, v])
#|        if goal is None:
#|            if not dead:
#|                goal = [((a >> 6) + random.randint(60, 196)) & 255, t]
#|        elif since(goal[1]) > 7000:
#|            goal = None
#|
#|        cls()
#|        for x, y, k in sky:
#|            if (t >> 8) + k & 7:
#|                pixel(x, y, 1)
#|        for i in range(32):                            # the path
#|            pixel(CX + (cs(i * 8) * PATH >> 8), CY + (sn(i * 8) * PATH >> 8), 1)
#|
#|        # the planet turns, and shakes when it is hit
#|        q = random.randint(-1, 1) if since(quake) < 220 else 0
#|        blob(CX - 11 + q, CY - 11, 23, 0)
#|        blob(CX - 10 + q, CY - 10, 21)
#|        for i, (lat, size) in enumerate(((-5, 5), (1, 7), (6, 4), (-1, 3))):
#|            b = t // 26 + i * 78
#|            if cs(b) > 20:
#|                w = max(1, size * cs(b) >> 8)
#|                rbox(CX + (sn(b) * 8 >> 8) - w // 2 + q, CY + lat - size // 2, w, size, 1 if size > 3 and w > 2 else 0, 0)
#|
#|        # the star
#|        if goal:
#|            left = 7000 - since(goal[1])
#|            x, y = CX + (cs(goal[0]) * PATH >> 8), CY + (sn(goal[0]) * PATH >> 8)
#|            if left > 1800 or t >> 7 & 1:
#|                rbox(x - 4, y - 4, 9, 9, 3, 0)
#|                star(x, y, t >> 8 & 1)
#|            if not dead and abs(x - mx) + abs(y - my) < 9:
#|                score += 5
#|                goal = None
#|                pops.append([t, x, y])
#|                sparks.burst(x, y, 12, 80, 500)
#|                led.set(150)
#|
#|        # the comets
#|        for c in comets:
#|            c[1] -= c[2] * dt * 256 // 1000
#|            r = c[1] >> 8
#|            ca, sa = cs(c[0]), sn(c[0])
#|            x, y = CX + (ca * r >> 8), CY + (sa * r >> 8)
#|            for k in range(1, 7):                      # a flickering tail
#|                q = r + 3 + k * 2
#|                s = 3 - k // 2
#|                box(CX + (ca * q >> 8) + random.randint(-1, 1), CY + (sa * q >> 8) + random.randint(-1, 1), max(1, s), max(1, s), 1)
#|            blob(x - 3, y - 3, 7, 0)
#|            blob(x - 2, y - 2, 5)
#|            if r > PATH + 14 and t >> 7 & 1:           # a mark where it will cross your path
#|                wx, wy = CX + (ca * PATH >> 8), CY + (sa * PATH >> 8)
#|                ring(wx - 2, wy - 2, 5, 1)
#|            if r <= 11:
#|                c[1] = -1
#|                quake = t
#|                rings.append([t, x, y])
#|                sparks.burst(x, y, 9, 70, 420)
#|                if not dead:
#|                    score += 1
#|            elif not dead and (x - mx) * (x - mx) + (y - my) * (y - my) < 36:
#|                dead = t
#|                c[1] = -1
#|                rings.append([t, mx, my])
#|                sparks.burst(mx, my, 26, 120, 900)
#|                led.set(255)
#|        comets = [c for c in comets if c[1] > 0]
#|        for w in rings:
#|            d = since(w[0]) // 11
#|            if d < 60:
#|                ring(w[1] - d // 2, w[2] - d // 2, d + 3, 1)
#|        rings = [w for w in rings if since(w[0]) < 640]
#|
#|        # the moon and its trail
#|        if not dead:
#|            for i in range(2, 8):
#|                b = trail[i] >> 6
#|                x, y = CX + (cs(b) * PATH >> 8), CY + (sn(b) * PATH >> 8)
#|                if i < 5:
#|                    box(x - 1, y - 1, 2, 2, 1)
#|                else:
#|                    pixel(x, y, 1)
#|            blob(mx - 5, my - 5, 11, 0)
#|            blob(mx - 4, my - 4, 9)
#|            e = way * -sn(a >> 6) >> 7                 # it looks where it is going
#|            box(mx - 2 + e, my - 1, 1, 2, 0)
#|            box(mx + 1 + e, my - 1, 1, 2, 0)
#|        sparks.draw()
#|        for p in pops:
#|            text("+5", p[1] - 4, p[2] - 8 - since(p[0]) // 50, 1, TINY)
#|        pops = [p for p in pops if since(p[0]) < 600]
#|
#|        box(0, 0, 40, 11, 0)
#|        text(str(score), 2, 1, 1, TITLE)
#|        if age < 3200:
#|            rtext("TAP TO TURN", 126, 3, 1, TINY)
#|        if since(quake) > 90 and not dead:
#|            led.set(0)
#|        if dead:
#|            s = since(dead)
#|            screen.roll(random.randint(-2, 2) if s < 260 else 0)
#|            if s < 50:
#|                box(0, 0, 128, 64, 1)
#|            if s > 200:
#|                led.set(0)
#|            if s > 950:
#|                return score
#|        bye = not dead and quitting()
#|        frame()
#|        if bye:
#|            best("littlemoon", score)
#|            return None
#|
#|
#|def main():
#|    while True:
#|        score = play()
#|        screen.roll(0)
#|        led.set(0)
#|        if score is None or not results("littlemoon", score):
#|            return
#> /games/livewire.py 7440
#|#: 1 Live Wire
#|#: f0f8fcfe3fffffff3f3f3f3f3fffffff3f3f3f3f3fffffff3f3f3f3ffefcf8f0ffffffffbfffffffbfffffff7f3f1f0f07032333bbfffffffffffffffffffffffffffffffffdffffffffffcfe7e3f1f0f8fcfeffffffffffffffffffffffffff0f1f3f7ffcfffffffcfcfcfcfcfffffffcfcfcfcfcfffffffcfcfcfc7f3f1f0f
#|#: f0f8fcfeffff3f3f3f3f3fffffff3f3f3f3f3fffffff3f3f3f3f3ffffefcf8f0ffffff7fffffff7fffffffffbf9f8f0703011199ddfffffffffffffffffffffffffffffffffffbffffffffe7f3f1f8f8fcfeffffffffffffffffffffffffffff0f1f3f7ffffffcfcfcfcfcfffffffcfcfcfcfcfffffffcfcfcfcfcff7f3f1f0f
#|#: f0f8fcfe3f3f3f3f3fffffff3f3f3f3f3fffffff3f3f3f3f3ffffffffefcf8f0ffffffffffffffffffffffff7f3f1f0f07032333bbfffffffffffffffffffffffffffffffef7fffffeffffcfe7e3f1f0f8fcfeffffffffffffffffffffffffff0f1f3f7ffcfcfcfcfcfffffffcfcfcfcfcfffffffcfcfcfcfcffffff7f3f1f0f
#|#: f0f8fcfe3f3f3fffffff3f3f3f3f3fffffff3f3f3f3f3fffffff3f3ffefcf8f0ffffffffffffbfffffffffffff7f3f1f0f07476777fffffffffffffffffffffffffffffdfffffffdffffff9fcec6e2e0f0f8fcfeffffffffffffffffffffffff0f1f3f7ffcfcfcfffffffcfcfcfcfcfffffffcfcfcfcfcfffffffcfc7f3f1f0f
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# You are a spark racing along a breadboard. Tap to flip between the + rail and the - rail.
#|# Dodge the parts, grab the loose electrons, and watch the voltage climb.
#|from bb.core import *
#|from bb.ui import Sparks, results, quitting
#|
#|PX = 26                          # where the spark sits on the screen
#|TOP, LOW = 19 * 256, 56 * 256    # its height on each rail, in 1/256 pixels
#|
#|
#|def both_ways(data, w, h):
#|    """A part standing on the bottom rail, and the same part hanging from the top rail."""
#|    a = picture(data, w, h)
#|    b = framebuf.FrameBuffer(bytearray((h + 7) // 8 * w), w, h, framebuf.MONO_VLSB)
#|    for y in range(h):
#|        for x in range(w):
#|            if a.pixel(x, y):
#|                b.pixel(x, h - 1 - y, 1)
#|    return a, b, w, h
#|
#|
#|PARTS = (
#|    both_ways("0e1fff111f1f111f1f111f1fff1f0e", 15, 8),
#|    both_ways("80fceef7fffffefc8001010f0101010f0101", 9, 12),
#|    both_ways("007ee36b63eb6b6be37e000000030000030000030000", 11, 10),
#|    both_ways("1e3ffbff3f3f3fffff3f3b3ffbff3b3f3fffff3f1e", 21, 8),
#|    both_ways("feffffffffffff03fffe03073f070707073e0703", 10, 14),
#|)
#|
#|
#|def play():
#|    sparks = Sparks()
#|    parts = []                   # [x in 1/256 px, side, picture]
#|    loose = []                   # electrons to grab: [x, y]
#|    side = 0                     # 0 is the bottom rail, 1 the top
#|    y, v = LOW, 0
#|    trail = [LOW] * 6
#|    run = 0                      # distance in 1/256 px
#|    bonus = 0
#|    gap = 150 * 256              # distance until the next part
#|    last = 0
#|    pops = []                    # little "+10" texts
#|    begin = board.now
#|    dead = 0
#|    btn.forget()
#|    while True:
#|        dt = board.dt
#|        age = since(begin)
#|        speed = 72 + min(150, age // 480)              # pixels per second
#|        if dead:
#|            speed = speed * max(0, 500 - since(dead)) // 700
#|        step = speed * dt * 256 // 1000
#|        run += step
#|
#|        # the spark
#|        if btn.hit and not dead:
#|            side ^= 1
#|            v = -70 * 256 if side else 70 * 256
#|            sparks.burst(PX, y >> 8, 4, 40, 220)
#|        v += (-2300 if side else 2300) * 256 * dt // 1000
#|        y += v * dt // 1000
#|        if y <= TOP or y >= LOW:
#|            if (v > 90 * 256 or v < -90 * 256) and not dead:
#|                sparks.burst(PX, y >> 8, 5, 55, 260)
#|            y = TOP if y <= TOP else LOW
#|            v = 0
#|        trail.pop()
#|        trail.insert(0, y)
#|
#|        # new parts come in from the right, never closer together than you can react to
#|        gap -= step
#|        if gap < 0:
#|            kind = PARTS[random.randint(0, min(4, 1 + age // 9000))]
#|            s = random.randint(0, 1)
#|            if s == last and random.randint(0, 2) == 0:
#|                s ^= 1
#|            parts.append([132 * 256, s, kind])
#|            if random.randint(0, 3) == 0:
#|                loose.append([(132 + kind[2] + speed // 5) * 256, 38])
#|            tight = min(9, age // 9000)                # the parts creep closer together
#|            gap = (kind[2] + speed * (44 - tight if s != last else 30) // 100 + 12 + random.randint(0, 46 - 3 * tight)) * 256
#|            last = s
#|
#|        # draw the board
#|        holes(run >> 9)
#|        box(0, 0, 128, 12, 0)
#|        box(0, 12, 128, 2, 1)
#|        box(0, 61, 128, 2, 1)
#|        k = 15 - (run >> 8) % 16
#|        for x in range(k - 16, 128, 16):
#|            box(x, 12, 3, 2, 0)
#|            box(x, 61, 3, 2, 0)
#|
#|        hit = False
#|        for p in parts:
#|            p[0] -= step
#|            x = p[0] >> 8
#|            a, b, w, h = p[2]
#|            top = 14 if p[1] else 61 - h
#|            box(x - 1, top - (0 if p[1] else 1), w + 2, h + 1, 0)
#|            blit(b if p[1] else a, x, top, 0)
#|            c = y >> 8
#|            if PX + 2 > x and PX - 2 < x + w and c + 2 > top and c - 2 < top + h:
#|                hit = True
#|        if parts and parts[0][0] < -24 * 256:
#|            parts.pop(0)
#|        for e in loose:
#|            e[0] -= step
#|            x = e[0] >> 8
#|            r = 5 + (board.now >> 7 & 1) * 2
#|            ring(x - (r >> 1), e[1] - (r >> 1), r, 1)
#|            pixel(x, e[1], 1)
#|            if not dead and abs(x - PX) < 7 and abs((y >> 8) - e[1]) < 8:
#|                bonus += 10
#|                e[0] = -99 * 256
#|                sparks.burst(PX, e[1], 10, 80, 400)
#|                pops.append([board.now, e[1]])
#|        if loose and loose[0][0] < -10 * 256:
#|            loose.pop(0)
#|
#|        # the spark and its tail
#|        c = y >> 8
#|        if not dead:
#|            for i in range(5, 0, -1):
#|                q = 6 - i
#|                blob(PX - i * (3 + speed // 60) - (q >> 1), (trail[i] >> 8) - (q >> 1) + random.randint(-1, 1), q)
#|            blob(PX - 5, c - 5, 11, 0)
#|            blob(PX - 4, c - 4, 9)
#|            box(PX - 1, c - 2, 1, 3, 0)
#|            box(PX + 2, c - 2, 1, 3, 0)
#|            if board.now >> 5 & 1:
#|                a = random.randint(0, 255)
#|                line(PX + (cs(a) * 5 >> 8), c + (sn(a) * 5 >> 8), PX + (cs(a + 9) * 8 >> 8), c + (sn(a + 9) * 8 >> 8), 1)
#|        sparks.draw()
#|        for p in pops:
#|            text("+10", PX + 8, p[1] - since(p[0]) // 40, 1, TINY)
#|        if pops and since(pops[0][0]) > 600:
#|            pops.pop(0)
#|
#|        # score and voltage
#|        score = (run >> 8) // 10 + bonus
#|        text(str(score), 2, 1, 1, TITLE)
#|        volts = 33 + (speed - 72) * 87 // 150 if not dead else 0
#|        rtext("%d.%dV" % (volts // 10, volts % 10), 126, 3, 1, TINY)
#|        if age < 1900:
#|            panel(35, 30, 58, 13, 4)
#|            ctext("TAP TO FLIP", 34, 1, TINY)
#|
#|        if hit and not dead:
#|            dead = board.now
#|            sparks.burst(PX, c, 22, 130, 800)
#|            led.set(255)
#|        if dead:
#|            s = since(dead)
#|            screen.roll(random.randint(-2, 2) if s < 260 else 0)     # shake
#|            if s < 60:
#|                box(0, 0, 128, 64, 1)
#|            if s > 200:
#|                led.set(0)
#|            if s > 750:
#|                return score
#|        bye = not dead and quitting()
#|        frame()
#|        if bye:                                          # leave, but keep a good score
#|            best("wire", score)
#|            return None
#|
#|
#|def main():
#|    while True:
#|        score = play()
#|        screen.roll(0)
#|        led.set(0)
#|        if score is None or not results("wire", score):
#|            return
#> /games/loafleap.py 10869
#|#: 4 Loaf Leap
#|#: f0f8fcfefffffffffffffffffffffffffffffffffffffffffffffffffefcf8f0ffffffffffff0f070301010181810101010101818101010103070ffffffffffffffffffffffffe80000000000303000808080003030000000080feffffffffff0f1f3f7fffe7e7e7e7e7e7e7e0e0e7e7e7e7e0e0e7e7e7e7e7e7e7ff7f3f1f0f
#|#: f0f8fcfefffffffffffffffffffffffffffffffffffffffffffffffffefcf8f0ffffffffff3f1f1f0f0f0f0f0f0f0f0f0f0f0f0f0f0f0f0f1f1f3fffffffffffffffffffe0800000000000000e0e00202020000e0e000000000080e0ffffffff0f1f3f7fffe7e7e7e6e6e6e6e0e0e7e7e7e7e0e0e6e6e6e6e7e7e7ff7f3f1f0f
#|#: f0f8fcfeffffff1f0f0707070707070707070707070707070f1ffffffefcf8f0fffffffffffffffc000000001c1c00c0c0c0001c1c00000000fcfffffffffffffffffffffffffffff8f0f0f0f0f0f0f1f1f1f0f0f0f0f0f0f8ffffffffffffff0f1f3f7fffe7e7e7e7e7e7e7e7e7e7e7e7e7e7e7e7e7e7e7e7e7e7ff7f3f1f0f
#|#: f0f8fcfeffffff7f3f1f1f1f1f1f1f1f1f1f1f1f1f1f1f3f7ffffffffefcf8f0ffffffffffffe0000000000070700000000000707000000000e0fffffffffffffffffffffffffff0e0e0e0e0e0e0e0e1e1e1e0e0e0e0e0e0f0ffffffffffffff0f1f3f7fffe7e7e7e7e7e7e7e7e7e7e7e7e7e7e7e7e7e7e7e7e7e7ff7f3f1f0f
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# A slice of bread crosses the breakfast table. Hold to crouch, let go to leap.
#|# The longer you hold, the farther you fly. Land right in the middle for extra points.
#|from bb.core import *
#|from bb.ui import Sparks, results
#|
#|GRAVITY = 330
#|YUM = ("TOASTY", "CRUNCHY", "BUTTERY", "GOLDEN", "JAM TIME")
#|
#|
#|def loaf(x, y, s=0, mood=0):
#|    """The slice of bread. x is its middle, y its feet, s how far it is squashed."""
#|    w, h = 13 + (s & 14), 13 - s
#|    l, t = x - (w >> 1), y - h - 2
#|    b = w * 5 // 9 | 1
#|    rbox(l - 2, t - 1, w + 4, h + 3, 3, 0)
#|    blob(l - 1, t, b)
#|    blob(l + w - b + 1, t, b)
#|    box(l + b // 2, t, w - b, b // 2 + 1, 1)
#|    rbox(l, t + b // 2, w, h - b // 2, 2)
#|    vline(x - 3, y - 2, 2, 1)
#|    vline(x + 3, y - 2, 2, 1)
#|    e = t + h // 2 - 1
#|    if board.now % 2600 < 130 and not mood:            # blink
#|        hline(x - 4, e + 1, 2, 0)
#|        hline(x + 3, e + 1, 2, 0)
#|    else:
#|        box(x - 4, e, 2, 2 if s > 3 else 3, 0)
#|        box(x + 3, e, 2, 2 if s > 3 else 3, 0)
#|    if mood == 1:                                      # an open mouth in the air
#|        box(x - 1, e + 4, 3, 2, 0)
#|    elif s < 6:
#|        hline(x - 1, e + 4, 3, 0)
#|
#|
#|def spins():
#|    """The slice in four turns, for somersaults."""
#|    cls()
#|    loaf(8, 16, 0, 1)
#|    a = framebuf.FrameBuffer(bytearray(34), 17, 16, framebuf.MONO_VLSB)
#|    a.blit(fb, 0, 0)
#|    out = []
#|    for k in range(4):
#|        b = framebuf.FrameBuffer(bytearray(51), 17, 17, framebuf.MONO_VLSB)
#|        for y in range(16):
#|            for x in range(17):
#|                if a.pixel(x, y):
#|                    u, v = ((x, y), (16 - y, x), (16 - x, 16 - y), (y, 16 - x))[k]
#|                    b.pixel(u, v, 1)
#|        out.append(b)
#|    cls()
#|    return out
#|
#|
#|def stand(kind, x, w, y):
#|    """Something on the table to land on. y is its top."""
#|    rbox(x - 1, y - 1, w + 2, 70 - y, 2, 0)
#|    if kind == 0:                                      # toaster
#|        rbox(x, y, w, 66 - y, 4)
#|        hline(x + 4, y + 2, w - 8, 0)
#|        rbox(x + 4, y + 6, w - 8, 5, 1, 0)
#|        for k in range(x + 6, x + w - 5, 3):
#|            if (board.now >> 7) + k & 3:
#|                vline(k, y + 7, 3, 1)
#|        box(x + w, y + 7, 2, 3, 1)
#|    elif kind == 1:                                    # a pile of plates
#|        for k, q in enumerate(range(y, 64, 4)):
#|            d = 0 if k % 2 == 0 else 2
#|            rbox(x + d, q, w - 2 * d, 3, 1)
#|    elif kind == 2:                                    # jam jar
#|        rbox(x + 1, y, w - 2, 4, 1)
#|        rbox(x, y + 5, w, 62 - y, 3)
#|        box(x + 2, y + 9, w - 4, 8, 0)
#|        if w > 18:
#|            ctext("JAM", y + 11, 1, TINY, x + w // 2)
#|        else:                                          # a small jar only fits a berry
#|            blob(x + w // 2 - 2, y + 11, 5)
#|    else:                                              # milk carton
#|        rbox(x, y, w, 66 - y, 1)
#|        hline(x + 2, y + 3, w - 4, 0)
#|        for k in range(4):
#|            line(x + 3 + k * 4, y + 9, x + 5 + k * 4, y + 7, 0)
#|
#|
#|def tool(i, x):
#|    """Kitchen tools hanging in the background."""
#|    vline(x + 3, 13, 9, 1)
#|    if i == 0:                                         # ladle
#|        ring(x, 21, 8, 1)
#|    elif i == 1:                                       # spatula
#|        rect(x, 21, 7, 9, 1)
#|        vline(x + 2, 23, 5, 1)
#|        vline(x + 4, 23, 5, 1)
#|    else:                                              # whisk
#|        line(x + 3, 21, x, 26, 1)
#|        line(x + 3, 21, x + 6, 26, 1)
#|        vline(x + 3, 21, 10, 1)
#|        line(x, 26, x + 3, 31, 1)
#|        line(x + 6, 26, x + 3, 31, 1)
#|
#|
#|def play():
#|    sparks = Sparks()
#|    turns = spins()
#|    stands = [[8, 30, 47, 0, 0]]     # [x, width, top, kind, how far it slides around]
#|    made = 0
#|    cur = 0                          # the stand we are on
#|    on = 15                          # where on it
#|    x, y = 23 * 256, 47 * 256
#|    vx = vy = 0
#|    state = 0                        # 0 standing, 1 crouching, 2 flying, 3 falling
#|    power = 0
#|    t0 = board.now
#|    cam = 0
#|    score = 0
#|    streak = 0
#|    note, noted = "", 0
#|    land = 0
#|    begin = board.now
#|    btn.mute()
#|    while True:
#|        dt = board.dt
#|        t = board.now
#|        btn.muted = True                               # long presses are for crouching here
#|        while len(stands) < cur + 4:                   # set the table
#|            a = stands[-1]
#|            made += 1
#|            kind = random.randint(0, 3)
#|            w = max(15, (28, 26, 19, 19)[kind] - made // 5)
#|            move = 9 if made > 9 and random.randint(0, 2) == 0 else 0
#|            stands.append([a[0] + a[1] + random.randint(15, 26 + min(26, made)) + move, w,
#|                           max(38, min(54, a[2] + random.randint(-9, 9))), kind, move])
#|
#|        def left(i):                                   # where a stand is right now
#|            s = stands[i]
#|            return s[0] + (sn(t // 9 + i * 90) * s[4] >> 8)
#|
#|        # one press: crouch, leap
#|        if state == 0:
#|            x = (left(cur) + on) * 256
#|            if btn.hit or (btn.down and since(land) > 120 and not btn.done):
#|                state = 1
#|                t0 = t
#|        elif state == 1:
#|            x = (left(cur) + on) * 256
#|            q = since(t0) % 1700
#|            power = min(256, (q if q < 850 else 1700 - q) * 256 // 850)
#|            if not btn.down:
#|                state = 2
#|                vx = (42 + power * 92 // 256) * 256
#|                vy = -(98 + power * 56 // 256) * 256
#|                t0 = t
#|                sparks.burst(x // 256 - cam, y // 256, 5, 40, 260)
#|        else:
#|            old = y
#|            vy += GRAVITY * 256 * dt // 1000
#|            x += vx * dt // 1000
#|            y += vy * dt // 1000
#|            if state == 2:
#|                for i in range(cur, len(stands)):
#|                    a = left(i)
#|                    s = stands[i]
#|                    px = x >> 8
#|                    if a - 4 <= px <= a + s[1] + 4:
#|                        if vy > 0 and old <= (s[2] + 2) * 256 and y >= s[2] * 256:
#|                            state = 0                  # landed
#|                            y = s[2] * 256
#|                            on = max(3, min(s[1] - 3, px - a))
#|                            land = noted = t
#|                            off = abs(px - a - s[1] // 2)
#|                            if i > cur:
#|                                if off <= 2:
#|                                    streak += 1
#|                                    score += 2 + min(3, streak)
#|                                    note = YUM[random.randint(0, 4)]
#|                                    sparks.burst(px - cam, s[2], 14, 80, 500)
#|                                else:
#|                                    streak = 0
#|                                    score += 1
#|                                    note = ""
#|                                    sparks.burst(px - cam, s[2], 5, 45, 300)
#|                            cur = i
#|                            break
#|                        if y > (s[2] + 5) * 256:       # bumped into the side
#|                            state = 3
#|                            vx = -24 * 256
#|                            sparks.burst(px - cam + 5, y // 256 - 6, 6, 60, 300)
#|                            break
#|            if y > 76 * 256 and state != 4:
#|                state = 4
#|                t0 = t
#|                led.set(200)
#|                sparks.burst(max(4, min(124, (x >> 8) - cam)), 62, 20, 120, 700)
#|        cam = glide(cam * 16, (stands[cur][0] - 12) * 16, 130) // 16 if state < 2 else cam
#|        if state == 2:                                 # follow long leaps
#|            cam = max(cam, (x >> 8) - 92)
#|
#|        # the kitchen
#|        cls()
#|        for q in range(0, 128, 3):
#|            pixel(q, 12, 1)
#|        for i in range(4):
#|            q = (i * 47 + 20 - cam // 3) % 188 - 20
#|            tool((i + (i * 47 + 20 - cam // 3) // 188) % 3, q)
#|        for i, s in enumerate(stands):
#|            a = left(i) - cam
#|            if -36 < a < 130:
#|                stand(s[3], a, s[1], s[2])
#|        px, py = (x >> 8) - cam, y >> 8
#|        if state == 1:
#|            for k in range(1, 6):                      # shows only how the leap begins
#|                q = k * 70
#|                pixel(px + (42 + power * 92 // 256) * q // 1000, py - 8 - (98 + power * 56 // 256) * q // 1000 + GRAVITY * q * q // 2000000, 1)
#|                box(px + (42 + power * 92 // 256) * q // 1000, py - 8 - (98 + power * 56 // 256) * q // 1000 + GRAVITY * q * q // 2000000, 2 if k < 4 else 1, 2 if k < 4 else 1, 1)
#|            loaf(px + (random.randint(-1, 1) if power > 225 else 0), py, power * 7 >> 8)
#|        elif state == 0:
#|            q = since(land)
#|            loaf(px, py, (5 * (260 - q) // 260 if q < 260 else 0) if land else (sn(t // 7) + 256) >> 8)
#|        elif state < 4:
#|            k = since(t0) // 90
#|            if power < 90 and state == 2:
#|                loaf(px, py, 0, 1)
#|            else:
#|                blit(turns[k & 3], px - 8, py - 16, 0)
#|        sparks.draw(160)
#|
#|        # score and notes
#|        box(0, 0, 128, 11, 0)
#|        text(str(score), 2, 1, 1, TITLE)
#|        if streak > 1:
#|            rtext("MIDDLE X%d" % streak, 126, 3, 1, TINY)
#|        if note and since(noted) < 800:
#|            w = width(note, TINY)
#|            q = 24 - since(noted) // 90
#|            box(64 - w // 2 - 2, q - 2, w + 4, 9, 0)
#|            ctext(note, q, 1, TINY)
#|        if since(begin) < 4500 and score == 0:
#|            ctext("HOLD, THEN LET GO", 3, 1, TINY, 76)
#|        if state == 4:
#|            if since(t0) > 120:
#|                led.set(0)
#|            if since(t0) > 750:
#|                return score
#|        frame()
#|
#|
#|def main():
#|    while results("loafleap", play()):
#|        pass
#> /games/nightmoth.py 9486
#|#: 3 Night Moth
#|#: f0f8fcfeff0f0f03030303030303030f0f3f3f3f3ffffffffffffffffefcf8f0ffffffffff3c3c303003030000000000000000000003030f0f03033f3fffffffffffffffff0f0f0303303000000000000000000000f0f0fcfcf0f0ffffffffff0f1f3f7ffffcfcf0f0f0f0f0f0f0f0fcfcffffffffffffffffffffff7f3f1f0f
#|#: f0f8fcfeffffff7f7f7f7f7f7f7f7f7f7ffffffffffffffffffffffffefcf8f0ffffffffff7979606000000000000000000101010107071f1f07077f7fffffffffffffffff9e9e0606000000000000000080808080e0e0f8f8e0e0fefeffffff0f1f3f7ffffffffefefefefefefefefefeffffffffffffffffffffff7f3f1f0f
#|#: f0f8fcfefffffffffffffffffffffffffffffffffffffffffffffffffefcf8f0ffffffffffcfcf0f0f0f0f0f0f0f0f0f0f0f0f3f3f3f3f3f3f0f0fffffffffffffffffffffccccc0c0c0c0c0c0c0c0c0c0c0c0f0f0f0f0f0f0c0c0fcfcffffff0f1f3f7fffffffffffffffffffffffffffffffffffffffffffffffff7f3f1f0f
#|#: f0f8fcfeffffff7f7f7f7f7f7f7f7f7f7ffffffffffffffffffffffffefcf8f0ffffffffff7979606000000000000000000101010107071f1f07077f7fffffffffffffffff9e9e0606000000000000000080808080e0e0f8f8e0e0fefeffffff0f1f3f7ffffffffefefefefefefefefefeffffffffffffffffffffff7f3f1f0f
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# A moth carries the only light in a dark wood. Hold to fly up, let go to sink.
#|# Catch fireflies to keep your light big, and stay clear of thorns, reeds and anything with eyes.
#|from bb.core import *
#|from bb.ui import Sparks, results
#|
#|WINGS = [picture(h, 13, 13) for h in ("004e5ff7fffffefcfcf0e0f040000e1f1d1f1f0f070701000100", "00485cfcfcfcfcf8f8f0e0f04000020707070707030301000100", "0050f0f0f0f0f0f0e0e0e0f04000010101010101010000000100")]
#|BAT = [picture(h, 15, 7) for h in ("070e1c18383e743c743e38181c0e07", "7038180c1c1f3a3e3a1f1c0c183870")]
#|SPIDER = picture("552a1d763e761d2a55", 9, 7)
#|REED, VINE, WEB, WINGED = 0, 1, 2, 3
#|PX = 30                          # where the moth is on the screen
#|
#|
#|def night(cx, cy, r):
#|    """Black out everything the light can't reach. Every other row reaches a bit further, for a soft edge."""
#|    a, b = r * r, (r + 4) * (r + 4)
#|    for y in range(10, 64):
#|        k = (b if y & 1 else a) - (y - cy) * (y - cy)
#|        if k <= 0:
#|            hline(0, y, 128, 0)
#|        else:
#|            k = int(math.sqrt(k))
#|            if cx > k:
#|                hline(0, y, cx - k, 0)
#|            hline(cx + k + 1, y, 128, 0)
#|
#|
#|def play():
#|    sparks = Sparks()
#|    things = []                  # [kind, x in 1/256 px, height, a number of its own]
#|    flies = []                   # fireflies: [x in 1/256 px, y]
#|    y, v = 34 * 256, 0
#|    light = 48 * 256             # how far the light reaches, in 1/256 px
#|    run = 0
#|    bonus = 0
#|    gap = 96 * 256
#|    fly = 70 * 256
#|    flap = 0
#|    begin = board.now
#|    dead = 0
#|    note = ""
#|    btn.mute()
#|    while True:
#|        dt = board.dt
#|        t = board.now
#|        btn.muted = True                              # long presses are for flying here
#|        age = since(begin)
#|        speed = 44 + min(42, age // 1500)
#|        if dead:
#|            speed = speed * max(0, 600 - since(dead)) // 900
#|        step = speed * dt * 256 // 1000
#|        run += step
#|
#|        # fly
#|        v += (170 if dead else -330 if btn.down else 250) * 256 * dt // 1000
#|        v = max(-76 * 256, min(84 * 256, v))
#|        y += v * dt // 1000
#|        if y < 17 * 256 or y > 58 * 256:
#|            y = 17 * 256 if y < 17 * 256 else 58 * 256
#|            v = 0
#|        flap += dt * (4 if btn.down else 1)
#|        cy = y >> 8
#|        if not dead:
#|            light -= (240 + age // 400) * dt * 256 // 100000
#|
#|        # the wood grows in from the right
#|        gap -= step
#|        if gap < 0:
#|            n = random.randint(0, 99)
#|            late = age // 1000
#|            tall = min(14, late // 4)                  # everything grows as you get deeper into the wood
#|            if late > 14 and n < 26:
#|                th = [WINGED, 0, random.randint(22, 50)]
#|            elif late > 6 and n < 48:
#|                th = [WEB, 0, random.randint(22, 42)]
#|            elif n & 1:
#|                th = [REED, 0, random.randint(12, 21 + tall)]
#|            else:
#|                th = [VINE, 0, random.randint(10, 18 + tall)]
#|            th[1] = 136 * 256
#|            th.append(random.randint(0, 255))
#|            things.append(th)
#|            gap = (speed * 85 // 100 + random.randint(14, 36) + max(0, 24 - late)) * 256
#|        fly -= step
#|        if fly < 0:
#|            fly = random.randint(40, 80) * 256
#|            low, high = 20, 54
#|            if things and things[-1][1] > 112 * 256:   # don't hide it inside something
#|                k, h = things[-1][0], things[-1][2]
#|                if k == REED:
#|                    high = 63 - h - 9
#|                elif k == VINE:
#|                    low = 10 + h + 9
#|            flies.append([134 * 256, random.randint(low, max(low, high))])
#|
#|        # everything the light can show
#|        cls()
#|        k = run >> 8
#|        for x in range(36 - k // 2 % 37, 128, 37):     # far away trunks
#|            for q in range(12, 62, 3):
#|                pixel(x + (sn(q * 5 + x) >> 7), q, 1)
#|        hline(0, 63, 128, 1)
#|        for x in range(-(k % 9), 128, 9):
#|            line(x, 63, x + 2, 60, 1)
#|            vline(x + 5, 61, 2, 1)
#|        hit = False
#|        for th in things:
#|            th[1] -= step
#|            kind, x, h, own = th
#|            if kind == WINGED:
#|                th[1] -= 30 * dt * 256 // 1000
#|            x >>= 8
#|            if kind == REED:
#|                s = sn(t // 12 + own) >> 7
#|                for dx, dh in ((0, 6), (5, 0), (10, 10)):
#|                    q = 63 - h + dh
#|                    line(x + dx, 63, x + dx + s, q, 1)
#|                    rbox(x + dx + s - 1, q, 3, 8, 1)
#|                a, b, c, d = x - 1, 63 - h, x + 12, 64
#|            elif kind == VINE:
#|                for dx, dh in ((0, 5), (5, 0), (10, 9)):
#|                    vline(x + dx, 10, h - dh, 1)
#|                    for q in range(13, 10 + h - dh, 5):  # thorns
#|                        box(x + dx - 1 + (q & 1), q, 2, 1, 1)
#|                a, b, c, d = x - 1, 0, x + 12, 10 + h
#|            elif kind == WEB:
#|                q = h + (sn(t // 14 + own) * 11 >> 8)
#|                vline(x, 10, q - 10, 1)
#|                blit(SPIDER, x - 4, q, 0)
#|                a, b, c, d = x - 3, q, x + 4, q + 7
#|            else:
#|                q = h + (sn(t // 7 + own) * 8 >> 8)
#|                blit(BAT[t >> 7 & 1], x - 7, q - 3, 0)
#|                a, b, c, d = x - 6, q - 3, x + 7, q + 3
#|            if a < PX + 4 and c > PX - 4 and b < cy + 4 and d > cy - 4:
#|                hit = True
#|        if things and things[0][1] < -20 * 256:
#|            things.pop(0)
#|        if not dead:
#|            blit(WINGS[(0, 1, 2, 1)[flap // 60 % 4]], PX - 6, cy - 6, 0)
#|        else:
#|            blit(WINGS[2 if t >> 6 & 1 else 1], PX - 6, cy - 6, 0)
#|        r = light >> 8
#|        if dead:
#|            r = r * max(0, 900 - since(dead)) // 900
#|        r = max(0, r + (sn(t // 4) >> 7))
#|        night(PX + 2, cy, r)
#|        if r > 6:                                      # the edge of the light glitters
#|            for i in range(26):
#|                a = i * 128 // 13 + t // 45
#|                q = r - (sn(t // 3 + i * 70) >> 7)
#|                d = cy + (sn(a) * q >> 8)
#|                if d > 10:
#|                    pixel(PX + 2 + (cs(a) * q >> 8), d, 1)
#|
#|        # things that can be seen in the dark: stars, eyes and fireflies
#|        for i in range(9):
#|            x = (i * 47 + 9 - (k >> 4)) % 128
#|            q = 13 + i * 29 % 34
#|            if (x - PX) * (x - PX) + (q - cy) * (q - cy) > (r + 5) * (r + 5) and (t >> 8) + i & 7:
#|                pixel(x, q, 1)
#|        for kind, x, h, own in things:
#|            x >>= 8
#|            if kind > VINE and x - PX > r and (t + own * 20) % 1500 > 160:
#|                q = h + ((sn(t // 14 + own) * 11 >> 8) + 3 if kind == WEB else sn(t // 7 + own) * 8 >> 8)
#|                pixel(x - 1, q, 1)
#|                pixel(x + 2, q, 1)
#|        for f in flies:
#|            f[0] -= step
#|            x = f[0] >> 8
#|            q = f[1] + (sn(t // 5 + f[1] * 9) >> 7)
#|            box(x, q, 2, 2, 1)
#|            if (t + f[1] * 50) >> 7 & 3:
#|                pixel(x - 2, q, 1)
#|                pixel(x + 3, q + 1, 1)
#|                pixel(x + 1, q - 2, 1)
#|                pixel(x, q + 3, 1)
#|            if not dead and abs(x - PX) < 10 and abs(q - cy) < 9:
#|                f[0] = -99 * 256
#|                bonus += 5
#|                light = min(50 * 256, light + 9 * 256)
#|                sparks.burst(PX + 4, cy, 9, 60, 420)
#|        if flies and flies[0][0] < -6 * 256:
#|            flies.pop(0)
#|        sparks.draw()
#|
#|        # score and how much light is left
#|        box(0, 0, 128, 10, 0)
#|        score = k // 10 + bonus
#|        text(str(score), 2, 0, 1, TITLE)
#|        blob(93, 0, 7)
#|        box(95, 7, 3, 2, 1)
#|        rbox(103, 1, 24, 7, 2)
#|        rbox(104, 2, 22, 5, 1, 0)
#|        n = max(0, (light >> 8) - 13) * 20 // 37
#|        if n > 5 or t >> 7 & 1:
#|            box(105, 3, min(20, n), 3, 1)
#|        if age < 3000:
#|            ctext("HOLD TO FLY", 2, 1, TINY, 56)
#|
#|        if not dead and (hit or light < 13 * 256):
#|            dead = t
#|            note = "" if hit else "OUT OF LIGHT"
#|            sparks.burst(PX, cy, 16, 80, 700)
#|            led.set(220)
#|        if dead:
#|            if note:
#|                ctext(note, 34, 1, TINY)
#|            if since(dead) > 150:
#|                led.set(0)
#|            if since(dead) > 1150:
#|                return score
#|        frame()
#|
#|
#|def main():
#|    while results("nightmoth", play()):
#|        pass
#> /games/plugit.py 8360
#|#: 2 Plug It
#|#: f0f8fcfeffffffffff3f1f8fc7e3f8fcfefffffffffffffffffffffffefcf8f0ffffffffff8100141414140081ffffffffffffffffffffffffffffffffffffffffffffffffffffffe0e0ffffffffffffffffffffffffffffffffffffffffffff0f1f3f43dbdbdbc3ffffffffe1c0c0dedec0c0e1ffffffffc3dbdbdb433f1f0f
#|#: f0f8fcfeffffffffffffffff3f0fc1f0fcfffffffffffffffffffffffefcf8f0ffffffffffffffff0301292828290103fffffffffffffffffffffffffffffffffffffffffffffffffffefec0c0fefeffffffffffffffffffffffffffffffffff0f1f3f43dbdbdbc3ffffffffe1c0c0dedec0c0e1ffffffffc3dbdbdb433f1f0f
#|#: f0f8fcfefffffffffffffffffffffffef8c1071ffffffffffffffffffefcf8f0ffffffffffffffffffffffffffffffff0301292828290103fffffffffffffffffffffffffffffffffffffffffffffffffffefec0c0fefeffffffffffffffffff0f1f3f43dbdbdbc3ffffffffe1c0c0dedec0c0e1ffffffffc3dbdbdb433f1f0f
#|#: f0f8fcfefffffffffffffffffffffffffcf8f1e38f1f3f7ffffffffffefcf8f0ffffffffffffffffffffffffffffffffffffff8100141414140081ffffffffffffffffffffffffffffffffffffffffffffffffffffffe0e0ffffffffffffffff0f1f3f43dbdbdbc3ffffffffe1c0c0dedec0c0e1ffffffffc3dbdbdb433f1f0f
#|#: f0f8fcfefffffffffffffffffffffffef8c1071ffffffffffffffffffefcf8f0ffffffffffffffffffffffffffffffff0301292828290103fffffffffffffffffffffffffffffffffffffffffffffffffffefec0c0fefeffffffffffffffffff0f1f3f43dbdbdbc3ffffffffe1c0c0dedec0c0e1ffffffffc3dbdbdb433f1f0f
#|#: f0f8fcfeffffffffffffffff3f0fc1f0fcfffffffffffffffffffffffefcf8f0ffffffffffffffff0301292828290103fffffffffffffffffffffffffffffffffffffffffffffffffffefec0c0fefeffffffffffffffffffffffffffffffffff0f1f3f43dbdbdbc3ffffffffe1c0c0dedec0c0e1ffffffffc3dbdbdb433f1f0f
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# A plug swings on its wire while the board slides by. Tap to drop it into the marked hole.
#|# Every good drop adds a jumper wire to the chain. Three misses and the game is over.
#|from bb.core import *
#|from bb.ui import Sparks, results, quitting
#|
#|BOARD = 50                       # top edge of the board
#|PITCH = 12                       # distance between holes
#|
#|
#|def plug(x, y, bend=0):
#|    """A plug whose pin points down. y is the top of its body."""
#|    rbox(x - 5, y - 1, 11, 11, 3, 0)
#|    rbox(x - 4, y, 9, 8, 2)
#|    box(x - 2, y + 2, 5, 1, 0)
#|    box(x - 2, y + 4, 5, 1, 0)
#|    if bend:
#|        line(x, y + 8, x + bend, y + 11, 1)
#|    else:
#|        box(x - 1, y + 8, 3, 5, 0)
#|        box(x, y + 8, 1, 5, 1)
#|
#|
#|def play():
#|    sparks = Sparks()
#|    slide = 0                    # how far the board has moved, in 1/256 px
#|    goal = 12                    # number of the hole we are aiming for
#|    done = []                    # filled holes: [number, when, perfect]
#|    score = 0
#|    lives = 3
#|    streak = 0
#|    swing = 0                    # swing angle, in 1/16 of 1/256 turns
#|    state = 0                    # 0 swinging, 1 falling, 2 stuck in the board, 3 a new plug comes down
#|    t = board.now
#|    begin = t
#|    px = 64
#|    py = 30 * 256
#|    vy = 0
#|    good = False
#|    note, noted = "", 0
#|    btn.forget()
#|    while True:
#|        dt = board.dt
#|        speed = min(56, 20 + score * 2 // 3)
#|        if since(begin) > 700:
#|            slide += speed * dt * 256 // 1000
#|        swing += dt * (22 + min(12, score // 2)) // 10
#|        off = slide >> 8
#|
#|        def at(n):               # where hole n is on the screen
#|            return n * PITCH - off
#|
#|        # move the plug
#|        a = sn(swing >> 4)
#|        sx = 64 + (a * 27 >> 8)
#|        sy = 26 - (a * a >> 13)
#|        fail = False
#|        if state == 0:
#|            px = sx
#|            py = sy * 256
#|            if btn.hit:
#|                state = 1
#|                vy = 90 * 256
#|        elif state == 1:
#|            vy += 1500 * 256 * dt // 1000
#|            py += vy * dt // 1000
#|            if py >= (BOARD - 9) * 256:
#|                miss = abs(px - at(goal))
#|                good = miss <= 5
#|                state = 2
#|                t = board.now
#|                noted = t
#|                if good:
#|                    py = (BOARD - 9) * 256
#|                    streak += 1
#|                    n = 2 if miss <= 1 else 1
#|                    if (score + n) // 20 > score // 20 and lives < 3:
#|                        lives += 1               # a spare plug every 20 points
#|                    score += n + (streak >= 5)
#|                    note = "PERFECT" if n == 2 else "GOOD"
#|                    done.append([goal, t, n == 2])
#|                    sparks.burst(at(goal), BOARD - 2, 14 if n == 2 else 8, 80, 450)
#|                    led.set(200)
#|                    goal += random.randint(5, 8)
#|                else:
#|                    py = (BOARD - 13) * 256
#|                    note = "MISSED"
#|                    fail = True
#|                    sparks.burst(px, BOARD - 1, 12, 100, 400)
#|        elif state == 2:
#|            if since(t) > (160 if good else 420):
#|                state = 3
#|                t = board.now
#|        else:
#|            p = part(t, 260)
#|            px = sx
#|            py = (sy - 40 + (40 * ease_out(p) >> 8)) * 256
#|            if p >= 256:
#|                state = 0
#|        if state != 1 and at(goal) < 24:                  # it slid out of reach
#|            fail = True
#|            note = "TOO SLOW"
#|            noted = board.now
#|            goal += random.randint(4, 6)
#|        if fail:
#|            lives -= 1
#|            streak = 0
#|
#|        # jumper wires hang in the air behind the plug
#|        cls()
#|        while done and at(done[0][0]) < -100:
#|            done.pop(0)
#|        for i in range(1, len(done)):
#|            x0, x1 = at(done[i - 1][0]), at(done[i][0])
#|            if x1 > -4:
#|                bolt(x0, BOARD - 3, x1, BOARD - 3, 15, 0, ease_out(part(done[i][1], 380)), 1, 10)
#|                q = (board.now + i * 300) % 1400
#|                if q < 500 and since(done[i][1]) > 400:   # current runs down the wire now and then
#|                    x, y = bolt(x0, BOARD - 3, x1, BOARD - 3, 15, q * 256 // 500, q * 256 // 500, 1, 1)
#|                    blob(x - 3, y - 2, 6)
#|
#|        # the board
#|        box(0, BOARD, 128, 14, 1)
#|        hline(0, BOARD + 1, 128, 0)
#|        for x in range(PITCH - off % PITCH, 134, PITCH):
#|            box(x - 1, BOARD + 5, 3, 3, 0)
#|            box(x - 1, BOARD + 11, 3, 3, 0)
#|        for d in done:
#|            x = at(d[0])
#|            box(x - 1, BOARD - 5, 3, 7, 1)
#|            rbox(x - 3, BOARD - 4, 7, 5, 1)
#|            s = since(d[1])
#|            if d[2] and s < 500:
#|                r = s // 14
#|                for k in range(8):
#|                    b = k * 32 + 16
#|                    pixel(x + (cs(b) * r >> 8), BOARD - 4 + (sn(b) * r >> 8), 1)
#|        x = at(goal)
#|        rbox(x - 5, BOARD, 11, 10, 3, 0)
#|        ring(x - 4, BOARD + 1, 9, 2)
#|        b = BOARD - 9 + (sn(board.now // 3) >> 7)
#|        for k in range(4):
#|            hline(x - 3 + k, b + k, 7 - 2 * k, 1)
#|
#|        # the plug on its wire
#|        if state != 2 or not good:
#|            y = py >> 8
#|            if state != 1 and not (state == 2):
#|                line(64, 10, px, y, 1)
#|                line(65, 10, px + 1, y, 1)
#|            plug(px, y, 4 if state == 2 else 0)
#|        sparks.draw(120)
#|
#|        # score, lives and notes
#|        box(0, 0, 128, 11, 0)
#|        text(str(score), 2, 1, 1, TITLE)
#|        for i in range(3):
#|            x = 122 - i * 9
#|            if i < lives:
#|                rbox(x - 2, 1, 6, 5, 1)
#|                box(x, 6, 2, 3, 1)
#|            else:
#|                pixel(x, 5, 1)
#|        hline(56, 10, 17, 1)
#|        if since(noted) < 700 and note:
#|            w = width(note, TINY)
#|            y = 18 - since(noted) // 120
#|            box(64 - w // 2 - 2, y - 2, w + 4, 9, 0)
#|            ctext(note, y, 1, TINY)
#|        elif streak >= 5:
#|            ctext("STREAK %d" % streak, 2, 1, TINY)
#|        elif score == 0 and board.now >> 9 & 1:
#|            ctext("TAP TO DROP", 2, 1, TINY)
#|        if since(noted) > 120:
#|            led.set(0)
#|        screen.roll(random.randint(0, 1) if fail or (note == "MISSED" and since(noted) < 160) else 0)
#|        if lives <= 0 and since(noted) > 500:
#|            return score
#|        bye = quitting()
#|        frame()
#|        if bye:                                           # leave, but keep a good score
#|            best("plug", score)
#|            return None
#|
#|
#|def main():
#|    while True:
#|        score = play()
#|        screen.roll(0)
#|        led.set(0)
#|        if score is None or not results("plug", score):
#|            return
#> /main_new.py 2129
#|# breadboardOS v2 - Made By Jorge.M. Please ask before copying or reposting.
#|# breadboardOS. This file starts by itself when the Pico gets power.
#|import sys
#|import machine
#|try:
#|    machine.freq(200000000)             # full speed from the first moment
#|except Exception:
#|    pass
#|for folder in ("/apps", "/games"):
#|    if folder not in sys.path:
#|        sys.path.append(folder)
#|from bb import core
#|
#|core.load_cfg()
#|core.set_speed()
#|while not core.screen.connect():         # no screen? blink the light and keep trying
#|    core.led.set(255, True)
#|    core.sleep_ms(80)
#|    core.led.set(0, True)
#|    core.sleep_ms(300)
#|
#|from bb import boot
#|from bb.core import *
#|
#|
#|def kernel():
#|    import bb.ui
#|    import bb.home
#|    return "OK"
#|
#|
#|def storage():
#|    s = os.statvfs("/")
#|    return "%dK FREE" % (s[0] * s[3] // 1024)
#|
#|
#|def run():
#|    home = None
#|
#|    def find():
#|        nonlocal home
#|        from bb.home import Home
#|        home = Home()
#|        return "%d + %d GAMES" % (len(home.apps), len(os.listdir("/games")))
#|
#|    boot.Checks((
#|        ("CPU", lambda: "%d MHZ" % (machine.freq() // 1000000)),
#|        ("MEMORY", lambda: gc.mem_free() // 1024),
#|        ("STORAGE", storage),
#|        ("SCREEN", lambda: "0X%X OK" % screen.addr),
#|        ("SENSOR", lambda: "%d\x7fC" % temperature()),
#|        ("KERNEL", kernel),
#|        ("APPS", find),
#|    )).run()
#|    boot.play_logo()
#|    boot.loading((gc.collect,))
#|    if not cfg["tour"]:
#|        from bb import tour
#|        tour.lesson()
#|        cfg["tour"] = 1
#|        save_cfg()
#|    home.run()
#|
#|
#|restart = False
#|while True:
#|    if not restart:
#|        boot.standby()
#|        boot.ignite()
#|    restart = False
#|    try:
#|        run()
#|    except PowerOff as e:
#|        restart = bool(e.args) and e.args[0] == "restart"
#|        board.reveal = 0
#|        boot.shutdown()
#|        if restart:
#|            screen.power(1)
#|            screen.bright()
#|    except Exception as e:                # something deep went wrong: say what, then start again
#|        sys.print_exception(e)
#|        screen.power(1)
#|        screen.bright()
#|        from bb.home import crash
#|        crash(e)
#|    gc.collect()
#> end
