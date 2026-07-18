import pygame
import numpy as np
import wave
import os

pygame.mixer.init(frequency=44100, size=-16, channels=1)
os.makedirs('assets/sfx', exist_ok=True)

def generar_onda(tipo, freq, dur, vol=0.5):
    sample_rate = 44100
    t = np.linspace(0, dur, int(sample_rate * dur), False)
    if tipo == 'sine': 
        wave_data = np.sin(freq * 2 * np.pi * t)
    elif tipo == 'square': 
        wave_data = np.sign(np.sin(freq * 2 * np.pi * t))
    elif tipo == 'saw': 
        wave_data = 2 * (t * freq - np.floor(t * freq + 0.5))
    else: 
        wave_data = np.random.uniform(-1, 1, len(t))
    envelope = np.exp(-5 * t / dur)
    wave_data = wave_data * envelope * vol
    wave_data = (wave_data * 32767).astype(np.int16)
    return wave_data.tobytes()

def guardar_wav(nombre, datos):
    with wave.open(f'assets/sfx/{nombre}', 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(44100)
        wav_file.writeframes(datos)

def generar_todos():
    sonidos = {
        'shoot.wav': ('square', 880, 0.12, 0.5),
        'explosion.wav': ('noise', 0, 0.35, 0.7),
        'hit.wav': ('saw', 180, 0.18, 0.6),
        'click.wav': ('sine', 1200, 0.07, 0.4),
        'levelup.wav': ('sine', 523, 0.4, 0.6),
        'dash.wav': ('noise', 0, 0.25, 0.5),
        'boss_appear.wav': ('square', 400, 0.9, 0.6),
        'coin.wav': ('sine', 880, 0.15, 0.5),
        'asteroide_explosion.wav': ('noise', 0, 0.3, 0.8),
        'asteroide_rozar.wav': ('sine', 2000, 0.08, 0.3),
        'timer_beep.wav': ('sine', 1000, 0.1, 0.6)
    }
    for nombre, (tipo, freq, dur, vol) in sonidos.items():
        datos = generar_onda(tipo, freq, dur, vol)
        guardar_wav(nombre, datos)
    print("11 SFX generados en /assets/sfx/")

if __name__ == '__main__':
    generar_todos()
