"""Grammaire réduite aux notes du niveau : un niveau à 2 notes (ex. Mi Sol = E G) est-il plus sûr ?"""
import json, random, numpy as np, experience as E
from vosk import Model, KaldiRecognizer
def test(name, notes, reps=40):
    v, texts, model, var = E.C[name]; m = Model(model); rnd = random.Random(5); rnd2 = random.Random(6)
    w2s = {w: s for s, ws in var.items() for w in ws if s in notes}
    out = {}
    for label, g in [('7 notes', json.dumps([w for ws in var.values() for w in ws] + ['[unk]'], ensure_ascii=False)),
                     ('notes du niveau', json.dumps(list(w2s) + ['[unk]'], ensure_ascii=False))]:
        ok = sub = n = 0
        for t in E.TIMBRES:
            for r in E.DEBITS:
                for _ in range(reps // 8):
                    ref = [rnd.choice(notes) for _ in range(6)]
                    x = np.concatenate([np.zeros(4000, np.float32)] + [q for s in ref for q in (E.mot(texts[s], f'{v}+{t}', r), np.zeros(int(16000*rnd2.uniform(.15, .45)), np.float32))] + [np.zeros(8000, np.float32)]).astype(np.int16)
                    full = {w: s for s, ws in var.items() for w in ws}
                    a = E.align(ref, [full.get(w, 7) for w in E.decode(KaldiRecognizer(m, 16000, g), x)])
                    ok += a[0]; sub += len(a[1]); n += 6
        out[label] = (round(100*ok/n, 1), round(100*sub/n, 1))
    print(name, [E.C[name][1][s] for s in notes], out)
test('en', [2, 4]); test('en', [1, 6]); test('de', [5, 6]); test('de', [1, 4]); test('fr', [2, 4])
