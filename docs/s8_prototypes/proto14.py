"""S8-B prototype 14: per-stage diagnostics of the pipeline on one case (CER after round 0, after reseg, after round 1)."""
import contextlib, io, sys, time
from collections import Counter
import numpy as np
sys.path.insert(0, "/tmp/claude-0/-home-claude/ea6d17bf-affd-560c-8933-5436cb582f6a/scratchpad")
import proto8 as P8
from proto4 import cer, decode, resegment, seg_new, stream, units_of
from proto_seg import MDLSeg
from proto_verbose2 import S, g_score
kind, lang, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
lm = P8.lm_of(lang, P8.halves(lang)[0], order=3 if lang == "HEB" else 4)
trt, tet, true_te = P8.cipher(kind, lang, seed)
m = MDLSeg(Counter(trt), 20, lex_weight=1.0)
with contextlib.redirect_stdout(io.StringIO()):
    seg = dict(m.fit(15, 1, init="rand"))
fb = S.most_frequent_letter(lm)
cache = {}
def te_seg(t):
    if t in seg: return seg[t]
    if t not in cache: cache[t] = seg_new(m, t)
    return cache[t]
t0 = time.time()
key = P8.solve(units_of(trt, lambda t: seg[t]), lm, None)
d = decode(units_of(tet, te_seg), key, fb)
print(f"round0 CER {cer(d, true_te):.3f} G {g_score(lm, stream(d)):.3f} ({time.time()-t0:.0f}s)", flush=True)
ch = resegment(trt, seg, key, lm, fb); cache.clear()
d = decode(units_of(tet, te_seg), key, fb)
print(f"after reseg ({ch} types) CER {cer(d, true_te):.3f}", flush=True)
key = P8.solve(units_of(trt, lambda t: seg[t]), lm, key)
d = decode(units_of(tet, te_seg), key, fb)
print(f"round1 CER {cer(d, true_te):.3f} G {g_score(lm, stream(d)):.3f}", flush=True)
