import numpy as np
import wave

def save_wav(filename, data, framerate=44100):
    with wave.open(filename, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(framerate)
        f.writeframes(data.astype(np.int16).tobytes())

def shoot_sound():
    t = np.linspace(0, 0.08, int(44100 * 0.08), False)
    data = np.sin(2 * np.pi * 1800 * t) * np.exp(-t*20) * 0.7 * 32767
    return data

def hit_sound():
    t = np.linspace(0, 0.12, int(44100 * 0.12), False)
    data = np.random.uniform(-1, 1, t.shape) * np.exp(-t*25) * 0.7 * 32767
    return data

def bounce_sound():
    t = np.linspace(0, 0.18, int(44100 * 0.18), False)
    freq = 300 + 80 * np.sin(2 * np.pi * 4 * t)
    data = np.sin(2 * np.pi * freq * t) * np.exp(-t*8) * 0.7 * 32767
    return data

def win_sound():
    t1 = np.linspace(0, 0.12, int(44100 * 0.12), False)
    t2 = np.linspace(0, 0.18, int(44100 * 0.18), False)
    d1 = np.sin(2 * np.pi * 880 * t1) * np.exp(-t1*8)
    d2 = np.sin(2 * np.pi * 1320 * t1) * np.exp(-t1*8)
    d3 = np.sin(2 * np.pi * 1760 * t2) * np.exp(-t2*6)
    data = np.concatenate([d1, d2, d3]) * 0.7 * 32767
    return data

sounds = {
    "shoot.wav": shoot_sound,
    "hit.wav": hit_sound,
    "bounce.wav": bounce_sound,
    "win.wav": win_sound,
}

for name, func in sounds.items():
    data = func()
    save_wav(name, data)
    print(f"Generated {name}")

print("All game sounds generated!")