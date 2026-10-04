"""S8-B prototype 12: inspect a wrong optimum (K5 DEU 2): decoded vs true TRAIN text, letter confusion of units."""
import sys
from collections import Counter
import numpy as np
sys.path.insert(0, "/tmp/claude-0/-home-claude/ea6d17bf-affd-560c-8933-5436cb582f6a/scratchpad")
from proto10 import setup2
from proto7 import objective
from proto_verbose2 import S, anneal_kl
from proto8 import alpha_of
kind, lang, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
lm, lm2, prob, okey, stream, starts = setup2(kind, lang, seed)
uw, powv = S.owner_weights(prob, lm.V, lm.order)
k, sc, _ = anneal_kl(prob.grams, prob.counts, prob.unit_ptr, prob.unit_grams, prob.unit_counts, uw, powv,
                     S.initial_key(prob, lm), lm.flat(), lm.V, lm.order, 1_000_000, 500, 12, prob.unit_freq,
                     lm.log_uni.astype(np.float64), 2.0, 0.3)
inv = {i + 1: c for i, c in enumerate(alpha_of(lang))}
print("found:", "".join(inv[k[u]] for u in stream[:150]))
print("truth:", "".join(inv[okey[u]] for u in stream[:150]))
conf = Counter()
for u in range(1, prob.U + 1):
    conf[(inv[okey[u]], inv[k[u]])] += prob.unit_freq[u]
tot = sum(conf.values())
print("top confusions (true->found, token share):", [(a + ">" + b, round(c / tot, 3)) for (a, b), c in conf.most_common(25)])
roles = Counter()
for i, u in enumerate(prob.units):
    roles[(u[0], okey[i + 1] == k[i + 1])] += prob.unit_freq[i + 1]
print("agreement by role:", {r: round(roles[(r, True)] / (roles[(r, True)] + roles[(r, False)]), 3) for r in "UPS"})
