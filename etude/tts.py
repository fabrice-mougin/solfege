"""Synthèse espeak-ng via ctypes (bibliothèque fournie par espeakng_loader)."""
import ctypes, os, numpy as np
import espeakng_loader as L
from scipy.signal import resample_poly
os.environ['ESPEAK_DATA_PATH'] = L.get_data_path()
lib = ctypes.cdll.LoadLibrary(L.get_library_path())
SR = lib.espeak_Initialize(2, 0, L.get_data_path().encode(), 0)
_buf = []
CB = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(ctypes.c_short), ctypes.c_int, ctypes.c_void_p)
@CB
def _cb(wav, n, ev):
    if n > 0: _buf.append(np.ctypeslib.as_array(wav, shape=(n,)).copy())
    return 0
lib.espeak_SetSynthCallback(_cb)
def synth(text, voice, rate=170, pitch=50, rng=50):
    """Renvoie un signal int16 à 16 kHz."""
    _buf.clear()
    assert lib.espeak_SetVoiceByName(voice.encode()) == 0, voice
    lib.espeak_SetParameter(1, rate, 0); lib.espeak_SetParameter(3, pitch, 0); lib.espeak_SetParameter(4, rng, 0)
    t = text.encode('utf-8') + b'\0'
    lib.espeak_Synth(t, len(t), 0, 0, 0, 1, None, None)  # espeakCHARS_UTF8
    lib.espeak_Synchronize()
    x = np.concatenate(_buf) if _buf else np.zeros(1, np.int16)
    return resample_poly(x.astype(np.float32), 320, 441).astype(np.int16)
if __name__ == '__main__':
    import wave
    print('SR', SR)
    for v, t in [('fr', 'do ré mi'), ('de', 'C. D. E. G. H.'), ('en-us', 'C. D. E. B.'), ('pl', 'C. D. E. H.'), ('nl', 'C. D. E. B.'), ('ro', 'do re mi'), ('ca', 'do re mi'), ('pt-br', 'dó ré mi'), ('it', 'do re mi'), ('es', 'do re mi')]:
        y = synth(t, v); print(v, len(y)/16000)
lib.espeak_TextToPhonemes.restype = ctypes.c_char_p
def phon(text, voice):
    lib.espeak_SetVoiceByName(voice.encode())
    p = ctypes.c_char_p(text.encode()); pp = ctypes.pointer(p); out = []
    while p.value:
        r = lib.espeak_TextToPhonemes(pp, 1, 2)  # UTF8, IPA
        out.append(r.decode())
    return ' '.join(out)
