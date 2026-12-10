"""Mesure de la reconnaissance des noms de notes, par langue, avec voix de synthèse.

Chaque condition = (voix espeak-ng, textes des 7 notes, modèle Vosk, grammaire, table mot -> degré).
On génère des suites de 6 notes au hasard, prononcées comme dans l'app (mots séparés par de courtes
pauses), avec plusieurs timbres, deux débits et deux niveaux de bruit, puis on aligne le texte reconnu
sur la référence. Usage : python3 experience.py NOM_CONDITION  -> resultats/NOM.json
"""
import json, sys, random, numpy as np
from vosk import Model, KaldiRecognizer, SetLogLevel
from tts import synth
SetLogLevel(-1)
M = '/tmp/m/vosk-model-small-'
FR_VARIANTS = {0: ['do','dos','dot','dau'], 1: ['ré','re','rai','raie','rez','ray'], 2: ['mi','mie','mis','mit','mille'],
               3: ['fa','far','fat'], 4: ['sol','sole','saule','solle'], 5: ['la','là','las','lat'], 6: ['si','scie','six','ci','sie']}
def simple(words): return {i: [w] for i, w in enumerate(words)}
SOLF = ['do', 're', 'mi', 'fa', 'sol', 'la', 'si']
# nom : (voix, textes prononcés, modèle, variantes acceptées)
C = {
  'fr':        ('fr',    ['dô','ré','mi','fa','sol','la','si'], M+'fr-0.22', FR_VARIANTS),
  'es':        ('es',    SOLF, M+'es-0.3', simple(SOLF)),
  'it':        ('it',    SOLF, M+'it-0.4', simple(SOLF)),
  'pt':        ('pt-br', ['dó','ré','mi','fá','sol','lá','si'], M+'pt-0.3', {0:['do','dó'],1:['re','ré'],2:['mi'],3:['fá'],4:['sol'],5:['la','lá'],6:['si']}),
  'ca':        ('ca',    ['do','re','mi','fa','sol','là','si'], M+'ca-0.4', simple(SOLF)),
  'es>fr':     ('es',    SOLF, M+'fr-0.22', FR_VARIANTS),
  'it>fr':     ('it',    SOLF, M+'fr-0.22', FR_VARIANTS),
  'pt>fr':     ('pt-br', ['dó','ré','mi','fá','sol','lá','si'], M+'fr-0.22', FR_VARIANTS),
  'ca>fr':     ('ca',    ['do','re','mi','fa','sol','là','si'], M+'fr-0.22', FR_VARIANTS),
  'ro>fr':     ('ro',    SOLF, M+'fr-0.22', FR_VARIANTS),
  'ro>it':     ('ro',    SOLF, M+'it-0.4', simple(SOLF)),
  'en':        ('en-us', ['C','D','E','F','G','A','B'], M+'en-us-0.15', simple(list('cdefgab'))),
  'en-solf':   ('en-us', ['dough','ray','me','fah','so','lah','tee'], M+'en-us-0.15', {0:['do','dough','doe'],1:['re','ray'],2:['mi','me'],3:['fa','far'],4:['so','sol','sew'],5:['la','lah'],6:['ti','tea','tee']}),
  'de':        ('de',    ['C','D','E','F','G','A','H'], M+'de-0.15', simple(list('cdefgah'))),
  'nl>de':     ('nl',    ['C','D','E','F','G','A','B'], M+'de-0.15', simple(list('cdefgab'))),
  'pl>de':     ('pl',    ['C','D','E','F','G','A','H'], M+'de-0.15', simple(list('cdefgah'))),
  'de>fr':     ('de',    ['C','D','E','F','G','A','H'], M+'fr-0.22', simple(list('cdefgah'))),
}
TIMBRES = ['m1', 'm3', 'm5', 'm7', 'f1', 'f2', 'f4', 'f5']
DEBITS = [150, 220]           # mots par minute (lent / rapide)
BRUITS = [None, 15]           # sans bruit / bruit blanc à 15 dB de rapport signal sur bruit
N_SUITES, LONG = 6, 6

def align(ref, hyp):
    """Alignement de Levenshtein ; renvoie (correct, substitutions[(r,h)], omissions[r], insertions)."""
    n, m = len(ref), len(hyp); D = [[0]*(m+1) for _ in range(n+1)]
    for i in range(n+1): D[i][0] = i
    for j in range(m+1): D[0][j] = j
    for i in range(1, n+1):
        for j in range(1, m+1):
            D[i][j] = min(D[i-1][j]+1, D[i][j-1]+1, D[i-1][j-1] + (ref[i-1] != hyp[j-1]))
    i, j, ok, sub, dele, ins = n, m, 0, [], [], 0
    while i > 0 or j > 0:
        if i > 0 and j > 0 and D[i][j] == D[i-1][j-1] + (ref[i-1] != hyp[j-1]):
            if ref[i-1] == hyp[j-1]: ok += 1
            else: sub.append((ref[i-1], hyp[j-1]))
            i, j = i-1, j-1
        elif i > 0 and D[i][j] == D[i-1][j]+1: dele.append(ref[i-1]); i -= 1
        else: ins += 1; j -= 1
    return ok, sub, dele, ins

_cache = {}
def mot(text, voice, rate):
    """Un nom de note synthétisé seul, silences de début et de fin retirés."""
    k = (text, voice, rate)
    if k not in _cache:
        w = synth(text, voice, rate=rate).astype(np.float32); nz = np.nonzero(np.abs(w) > 20)[0]
        _cache[k] = w[max(0, nz[0]-480):nz[-1]+480] if len(nz) else w   # 30 ms de marge : on garde les consonnes faibles (f, s)
    return _cache[k]

def decode(rec, x):
    """Envoie le son par tranches de 0,25 s, comme un micro, et garde tous les segments reconnus."""
    words, b = [], x.tobytes()
    for i in range(0, len(b), 8000):
        if rec.AcceptWaveform(b[i:i+8000]): words += json.loads(rec.Result()).get('text', '').split()
    return words + json.loads(rec.FinalResult()).get('text', '').split()

def run(name):
    voice, texts, model, variants = C[name]
    w2s = {w: s for s, ws in variants.items() for w in ws}
    grammar = json.dumps(list(w2s) + ['[unk]'], ensure_ascii=False)
    mdl = Model(model); rnd = random.Random(7); rnd2 = random.Random(8); nrng = np.random.default_rng(7)
    tot = {'mots': 0, 'ok': 0, 'sub': 0, 'omis': 0, 'ins': 0}
    conf = [[0]*8 for _ in range(7)]
    pb = {str(b): [0, 0] for b in BRUITS}; pd = {str(r): [0, 0] for r in DEBITS}   # exactitude par bruit / par débit          # ligne = note dite, colonne = note reconnue (7 = non comprise)
    for t in TIMBRES:
        for r in DEBITS:
            for b in BRUITS:
                for _ in range(N_SUITES):
                    ref = [rnd.randrange(7) for _ in range(LONG)]
                    parts = [np.zeros(4000, np.float32)]
                    for s in ref:   # chaque nom dit séparément, suivi d'une pause de 0,15 à 0,45 s (« si… sol… fa… »)
                        parts += [mot(texts[s], f'{voice}+{t}', r), np.zeros(int(16000*rnd2.uniform(.15, .45)), np.float32)]
                    x = np.concatenate(parts + [np.zeros(8000, np.float32)])
                    if b is not None:
                        p = np.mean(x[x != 0]**2) if np.any(x) else 1
                        x = x + nrng.normal(0, np.sqrt(p / 10**(b/10)), x.shape)
                    x = np.clip(x, -32768, 32767).astype(np.int16)
                    rec = KaldiRecognizer(mdl, 16000, grammar)
                    words = decode(rec, x)
                    hyp = [w2s.get(w, 7) for w in words]
                    ok, sub, dele, ins = align(ref, hyp)
                    tot['mots'] += len(ref); tot['ok'] += ok; tot['sub'] += len(sub); tot['omis'] += len(dele); tot['ins'] += ins
                    for a, h in sub: conf[a][h] += 1
                    for a in dele: conf[a][7] += 1
                    pb[str(b)][0] += ok; pb[str(b)][1] += len(ref); pd[str(r)][0] += ok; pd[str(r)][1] += len(ref)
    # bonnes réponses par note = nombre de fois où la note a été dite - ses erreurs
    # (on rejoue le même tirage pour savoir combien de fois chaque note a été dite)
    rnd = random.Random(7); dites = [0]*7
    for _ in range(len(TIMBRES)*len(DEBITS)*len(BRUITS)*N_SUITES):
        for _ in range(LONG): dites[rnd.randrange(7)] += 1
    for s in range(7): conf[s][s] = dites[s] - sum(conf[s][h] for h in range(8) if h != s)
    res = {'condition': name, 'voix': voice, 'modele': model.split('/')[-1], 'textes': texts, **tot,
           'exactitude': round(100*tot['ok']/tot['mots'], 1),
           'par_bruit': {k: round(100*a/n, 1) for k, (a, n) in pb.items()}, 'par_debit': {k: round(100*a/n, 1) for k, (a, n) in pd.items()},
           'confusion': conf}
    json.dump(res, open(f'resultats/{name}.json', 'w'), ensure_ascii=False, indent=1)
    print(name, res['exactitude'], res['par_bruit'], res['par_debit'])

if __name__ == '__main__':
    for n in sys.argv[1:]: run(n)
