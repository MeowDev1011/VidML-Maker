import wave, json
import numpy as np

SR = 44100
rng = np.random.default_rng(3)

def read_voice(name):
    w = wave.open(name)
    n = w.getnframes()
    data = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    return data.reshape(-1, 2)

def place(buf, seg, start_s, gain=1.0):
    i = int(start_s * SR)
    seg = seg * gain
    end = min(len(buf), i + len(seg))
    if end > i:
        buf[i:end] += seg[: end - i]

def env_exp(n, tau):
    return np.exp(-np.arange(n) / (tau * SR))

def kick(buf, t, gain=0.9):
    n = int(0.22 * SR)
    tt = np.arange(n) / SR
    f = 120 * np.exp(-tt * 18) + 42
    sig = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(n, 0.06)
    place(buf, np.stack([sig, sig], 1), t, gain)

def hat(buf, t, gain=0.12):
    n = int(0.045 * SR)
    noise = rng.standard_normal(n)
    noise = np.diff(noise, prepend=0)
    sig = noise * env_exp(n, 0.012)
    sig /= np.abs(sig).max() + 1e-9
    place(buf, np.stack([sig, sig], 1), t, gain)

def snare(buf, t, gain=0.4):
    n = int(0.18 * SR)
    noise = np.diff(rng.standard_normal(n), prepend=0)
    tone = np.sin(2 * np.pi * 190 * np.arange(n) / SR) * 0.4
    sig = (noise * env_exp(n, 0.05) + tone * env_exp(n, 0.04))
    sig /= np.abs(sig).max() + 1e-9
    place(buf, np.stack([sig, sig], 1), t, gain)

def bass(buf, t, freq, dur, gain=0.25):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    sig = (np.sin(2 * np.pi * freq * tt)
           + 0.35 * np.sin(4 * np.pi * freq * tt)
           + 0.15 * np.sin(6 * np.pi * freq * tt))
    a = int(0.012 * SR)
    r = min(int(0.1 * SR), n - a)
    e = np.ones(n); e[:a] = np.linspace(0, 1, a); e[-r:] *= np.linspace(1, 0, r)
    sig *= e
    place(buf, np.stack([sig, sig], 1), t, gain)

def pad(buf, t, freqs, dur, gain=0.06):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    sig = sum(np.sin(2 * np.pi * f * tt + ph) for f, ph in zip(freqs, [0, 1.1, 2.3]))
    lfo = 0.8 + 0.2 * np.sin(2 * np.pi * 0.5 * tt)
    e = np.minimum(1, tt / (dur * 0.3)) * np.minimum(1, (dur - tt) / (dur * 0.3))
    sig *= lfo * e
    place(buf, np.stack([sig, sig], 1), t, gain)

def build_music(total, bpm, style):
    buf = np.zeros((int(total * SR), 2), dtype=np.float32)
    beat = 60 / bpm
    nbeats = int(total / beat)
    A1, C2, G1, E2 = 55.0, 65.41, 49.0, 82.41
    A2, C3, E3 = 110.0, 130.81, 164.81
    A3, C4, E4, A4 = 220.0, 261.63, 329.63, 440.0
    bassline = [A1, A1, C2, G1] if style == "dark" else [A1, A1, C2, E2]
    for b in range(nbeats):
        t = b * beat
        kick(buf, t, 0.85 if style == "dark" else 0.95)
        if style == "epic" and b % 4 in (1, 3):
            snare(buf, t, 0.35)
        hat(buf, t + beat / 2, 0.11)
        if style == "epic":
            hat(buf, t + beat / 4, 0.06)
        bass(buf, t, bassline[b % 4], beat * 0.9, 0.26)
        if b % 4 == 0:
            pad(buf, t, [A2, C3, E3], beat * 4, 0.07 if style == "dark" else 0.09)
        if style == "epic":
            arp = [A3, C4, E4, A4]
            for k in range(4):
                tt = t + k * beat / 4
                bass(buf, tt, arp[k % 4], beat / 4 * 0.8, 0.05)
    return buf

def mix_video(video_len, voice_segs, music_gain, style):
    total = video_len + 0.2
    master = np.zeros((int(total * SR), 2), dtype=np.float32)
    act = np.zeros(int(total * SR), dtype=np.float32)
    for name, start in voice_segs:
        v = read_voice(name)
        v /= max(1e-9, np.abs(v).max()) / 0.85
        place(master, v, start, 1.0)
        i0 = int(start * SR)
        act[i0:i0 + len(v)] = np.maximum(act[i0:i0 + len(v)], (np.abs(v).mean(1) > 0.02).astype(np.float32))
    k = int(0.12 * SR)
    kern = np.ones(k) / k
    act = np.convolve(act, kern, mode="same")
    music = build_music(total, 90 if style == "dark" else 122, style)
    music *= (1 - 0.55 * act[:, None]) * music_gain
    master += music
    master = np.tanh(master * 0.9) / 0.9
    master *= 0.95 / max(1e-9, np.abs(master).max())
    out = (master * 32767).astype(np.int16)
    w = wave.open(f"audio_{style}.wav", "wb")
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(out.tobytes()); w.close()
    print(f"audio_{style}.wav", round(total, 1), "s")

damas = json.load(open("damas_voice.json"))
starts = []
t = 0.25
for s in [3.9, 6.9, 8.8, 6.7, 11.6]:
    starts.append(t)
    t += s
segs = [(s["name"], st) for s, st in zip(damas, starts)]
mix_video(37.9, segs, 0.34, "dark")

mix_video(10.0, [("r1.wav", 0.5), ("r2.wav", 2.6), ("r3.wav", 7.3)], 0.38, "epic")
