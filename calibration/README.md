# calibration/ — kalibracja solvera przed jakimkolwiek użyciem na VMS

| plik | co robi |
|---|---|
| `ciphers.py` | szyfry o znanym kluczu: K1 monoalfabetyczny, K2 homofoniczny (S₂ = max(40, ⌈1,5·V⌉)), K3 pozycyjny (osobna bijekcja dla pozycji I/M/F/S na wspólnym zbiorze symboli), K4 Naibbe (kod Greshko) |
| `protocol.py` | przebiegi kalibracyjne i zerowe, kryteria (a) odzysk klucza, (b) separacja od przebiegów zerowych i próg τ, (c) brak fałszywie pozytywnych na Naibbe; zastosowanie do VMS i kryteria C1–C6 |

Kryteria i progi są zamrożone w `R10_AI_DECIPHERMENT.md` §C.5–C.6. Wyniki: `results/series7/calibration.json`,
pojedyncze przebiegi w `results/series7/cache/C/`.
