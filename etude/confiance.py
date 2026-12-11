"""Seuil de confiance : un mot reconnu avec une confiance faible peut être traité comme « pas compris »
(un « hein ? » sans pénalité) plutôt que comme une erreur. Combien de fausses erreurs évite-t-on, et
combien de bonnes réponses perd-on ?"""
import json, random, sys, numpy as np, experience as E
from vosk import Model, KaldiRecognizer
def collect(name, n=96):
    v, texts, model, var = E.C[name]; w2s = {w: s for s, ws in var.items() for w in ws}
    g = json.dumps(list(w2s) + ['[unk]'], ensure_ascii=False); m = Model(model)
    rnd = random.Random(11); rnd2 = random.Random(12); nrng = np.random.default_rng(3); pts = []
    for k in range(n):
        t = E.TIMBRES[k % 8]; r = E.DEBITS[(k // 8) % 2]; b = E.BRUITS[(k // 16) % 2]
        ref = [rnd.randrange(7) for _ in range(6)]
        x = np.concatenate([np.zeros(4000, np.float32)] + [q for s in ref for q in (E.mot(texts[s], f'{v}+{t}', r), np.zeros(int(16000*rnd2.uniform(.15, .45)), np.float32))] + [np.zeros(8000, np.float32)])
        if b is not None:
            p = np.mean(x[x != 0]**2); x = x + nrng.normal(0, np.sqrt(p / 10**(b/10)), x.shape)
        x = np.clip(x, -32768, 32767).astype(np.int16)
        rec = KaldiRecognizer(m, 16000, g); rec.SetWords(True); res = []; bb = x.tobytes()
        for i in range(0, len(bb), 8000):
            if rec.AcceptWaveform(bb[i:i+8000]): res += json.loads(rec.Result()).get('result', [])
        res += json.loads(rec.FinalResult()).get('result', [])
        hyp = [w2s.get(w['word'], 7) for w in res]; conf = [w['conf'] for w in res]
        # alignement mot à mot pour savoir quels mots reconnus sont justes
        nn, mm = len(ref), len(hyp); D = [[0]*(mm+1) for _ in range(nn+1)]
        for i in range(nn+1): D[i][0] = i
        for j in range(mm+1): D[0][j] = j
        for i in range(1, nn+1):
            for j in range(1, mm+1): D[i][j] = min(D[i-1][j]+1, D[i][j-1]+1, D[i-1][j-1]+(ref[i-1] != hyp[j-1]))
        i, j = nn, mm
        while i > 0 and j > 0:
            if D[i][j] == D[i-1][j-1] + (ref[i-1] != hyp[j-1]):
                if hyp[j-1] != 7: pts.append((conf[j-1], ref[i-1] == hyp[j-1]))
                i, j = i-1, j-1
            elif D[i][j] == D[i-1][j] + 1: i -= 1
            else: j -= 1
    return pts
out = {}
for name in sys.argv[1:]:
    pts = collect(name); bons = [c for c, ok in pts if ok]; faux = [c for c, ok in pts if not ok]
    row = {}
    for s in [0.0, 0.6, 0.8, 0.9, 0.95, 0.99]:
        row[str(s)] = {'bonnes gardées %': round(100*sum(c >= s for c in bons)/max(1, len(bons)), 1),
                       'fausses erreurs gardées %': round(100*sum(c >= s for c in faux)/max(1, len(faux)), 1)}
    out[name] = {'bons': len(bons), 'faux': len(faux), 'seuils': row}
    print(name, len(bons), len(faux), {k: (v['bonnes gardées %'], v['fausses erreurs gardées %']) for k, v in row.items()})
json.dump(out, open('resultats/confiance.json', 'w'), ensure_ascii=False, indent=1)
