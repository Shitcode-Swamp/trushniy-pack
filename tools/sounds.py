"""Synthesised mechanical camera sounds -> .ogg (mono, 44.1 kHz)."""
import os, subprocess, sys, wave
import numpy as np

SR = 44100
rng = np.random.default_rng(11)

def bandnoise(n, lo, hi):
    x = rng.normal(0, 1, n)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, n)
    return y / (np.abs(y).max() + 1e-9)

def click(dur=0.012, lo=1800, hi=9000, decay=0.0025, thump=0.0, tf=140, amp=1.0):
    n = int(SR * dur)
    t = np.arange(n) / SR
    y = bandnoise(n, lo, hi) * np.exp(-t / decay)
    if thump:
        y += thump * np.sin(2 * np.pi * tf * t) * np.exp(-t / 0.018)
    return y * amp

def place(buf, sig, at):
    i = int(at * SR)
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i]

def write_ogg(y, path):
    y = y / (np.abs(y).max() + 1e-9) * 0.7
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".wav"
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((y * 32767).astype(np.int16).tobytes())
    os.makedirs(os.path.dirname(path), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-c:a", "libvorbis", "-q:a", "5", path], check=True)
    os.remove(tmp)

def shutter():
    buf = np.zeros(int(SR * 0.85))
    place(buf, click(0.05, 600, 7000, 0.006, thump=0.9, tf=110), 0.0)    # mirror up
    place(buf, click(0.02, 2500, 11000, 0.002, amp=0.8), 0.012)          # first curtain
    place(buf, click(0.02, 2500, 11000, 0.0022, amp=0.9), 0.020 + 0.008)  # second curtain (1/125)
    place(buf, click(0.06, 500, 6000, 0.008, thump=0.7, tf=95, amp=0.9), 0.07)  # mirror down
    # film advance: ratchet
    for k in range(9):
        place(buf, click(0.01, 3000 + k * 250, 12000, 0.0012, amp=0.32 + 0.02 * k), 0.30 + k * 0.034)
    place(buf, click(0.03, 1200, 8000, 0.004, thump=0.4, tf=180, amp=0.75), 0.30 + 9 * 0.034 + 0.02)  # lever stop
    return buf

def focus():
    buf = np.zeros(int(SR * 0.45))
    place(buf, click(0.03, 800, 6000, 0.004, thump=0.5, tf=160, amp=0.7), 0.0)   # bring to eye / cap
    for k in range(7):  # helicoid focus detents
        place(buf, click(0.008, 4000, 12000, 0.0009, amp=0.22), 0.09 + k * 0.035 + rng.uniform(-0.004, 0.004))
    return buf

if __name__ == "__main__":
    out = sys.argv[1]
    write_ogg(shutter(), os.path.join(out, "shutter.ogg"))
    write_ogg(focus(), os.path.join(out, "focus.ogg"))
