#!/usr/bin/env python3
"""Compõe as trilhas originais dos Reels da Musca (livres de direitos: geradas aqui, sem amostras).

  python3 compor.py <pasta_saida>

Gera trilha-1-pulso.wav, trilha-2-clareza.wav e trilha-3-foco.wav (40 s, em loop).
"""
import sys, wave
import numpy as np

SR = 44100
NOTA = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}


def hz(nota, oit):
    return 440.0 * 2 ** ((NOTA[nota] + 12 * (oit + 1) - 69) / 12)


def acorde(raiz, menor):
    r = NOTA[raiz]
    return [r, r + (3 if menor else 4), r + 7]


def lowpass(x, alpha):
    y = np.empty_like(x)
    acc = 0.0
    for i in range(0, len(x), 1):
        acc += alpha * (x[i] - acc)
        y[i] = acc
    return y


def lowpass_rapido(x, k):
    # média móvel em cascata: filtro passa-baixa barato
    for _ in range(3):
        x = np.convolve(x, np.ones(k) / k, mode='same')
    return x


def saw(f, t):
    return 2 * (t * f - np.floor(0.5 + t * f))


def compor(bpm, progressao, oitava, drums, arp_padrao, semente, dur=40.0):
    rng = np.random.default_rng(semente)
    n = int(SR * dur)
    t = np.arange(n) / SR
    beat = 60.0 / bpm
    compasso = 4 * beat
    pad = np.zeros(n); bass = np.zeros(n); arp = np.zeros(n); kick = np.zeros(n); hat = np.zeros(n)
    c = 0
    pos = 0.0
    while pos < dur:
        raiz, menor = progressao[c % len(progressao)]
        notas = acorde(raiz, menor)
        i0, i1 = int(pos * SR), min(n, int((pos + compasso) * SR))
        tt = t[i0:i1] - pos
        env = np.minimum(1, tt / 0.6) * np.minimum(1, (compasso - tt) / 0.4)
        for k, semi in enumerate(notas):
            f = 440.0 * 2 ** ((semi + 12 * (oitava + 1) - 69) / 12)
            for det in (-0.004, 0.004):
                pad[i0:i1] += env * saw(f * (1 + det), tt) * 0.18
        fb = 440.0 * 2 ** ((notas[0] + 12 * (oitava - 1) + 12 - 69) / 12) / 2
        for b in range(4):
            bi0 = int((pos + b * beat) * SR); bi1 = min(n, bi0 + int(beat * SR))
            if bi0 >= n: break
            bt = t[bi0:bi1] - (pos + b * beat)
            bass[bi0:bi1] += np.sin(2 * np.pi * fb * bt) * np.exp(-bt * 3.0) * 0.55
        passo = beat / 2
        for s in range(8):
            si0 = int((pos + s * passo) * SR)
            if si0 >= n: break
            si1 = min(n, si0 + int(0.5 * SR))
            st = t[si0:si1] - (pos + s * passo)
            semi = notas[arp_padrao[s % len(arp_padrao)] % 3] + 12 * (arp_padrao[s % len(arp_padrao)] // 3)
            f = 440.0 * 2 ** ((semi + 12 * (oitava + 2) - 69) / 12)
            arp[si0:si1] += (np.sin(2 * np.pi * f * st) + 0.3 * np.sin(4 * np.pi * f * st)) * np.exp(-st * 7) * 0.22
        if drums:
            for b in range(4):
                ki0 = int((pos + b * beat) * SR); ki1 = min(n, ki0 + int(0.35 * SR))
                if ki0 >= n: break
                kt = t[ki0:ki1] - (pos + b * beat)
                fr = 50 + 90 * np.exp(-kt * 30)
                kick[ki0:ki1] += np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-kt * 9) * 0.7
                hi0 = int((pos + b * beat + beat / 2) * SR); hi1 = min(n, hi0 + int(0.06 * SR))
                if hi0 < n:
                    ruido = rng.standard_normal(hi1 - hi0)
                    hat[hi0:hi1] += np.diff(np.concatenate([[0], ruido])) * np.exp(-np.arange(hi1 - hi0) / SR * 60) * 0.08
        pos += compasso
        c += 1
    pad = lowpass_rapido(pad, 18)
    mix = pad * 0.9 + bass * 0.8 + arp * 0.7 + kick * (0.6 if drums else 0) + hat
    # eco suave
    d = int(beat * 0.75 * SR)
    eco = np.zeros_like(mix); eco[d:] = mix[:-d] * 0.28
    mix = mix + lowpass_rapido(eco, 6)
    mix *= np.minimum(1, t / 1.0) * np.minimum(1, (dur - t) / 1.5)
    mix = mix / np.max(np.abs(mix)) * 0.85
    return mix


def salvar(nome, x):
    est = np.stack([x, np.roll(x, int(0.012 * SR))], axis=1)
    pcm = (np.clip(est, -1, 1) * 32767).astype('<i2')
    with wave.open(nome, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    salvar(f'{out}/trilha-1-pulso.wav', compor(100, [('A', 1), ('F', 0), ('C', 0), ('G', 0)], 3, True, [0, 1, 2, 3, 2, 1, 0, 2], 1))
    salvar(f'{out}/trilha-2-clareza.wav', compor(90, [('C', 0), ('G', 0), ('A', 1), ('F', 0)], 3, False, [0, 2, 1, 3, 0, 2, 4, 2], 2))
    salvar(f'{out}/trilha-3-foco.wav', compor(112, [('D', 1), ('A#', 0), ('F', 0), ('C', 0)], 3, True, [0, 1, 2, 1, 3, 2, 1, 2], 3))
    print('ok')
