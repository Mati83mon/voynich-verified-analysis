# controls/ — kontrole i dane językowe serii 7

| plik | co robi |
|---|---|
| `languages.py` | normalizacja tekstów jawnych i korpusów modeli języka dla LAT, ITA, DEU, HEB, ARA; podział TRAIN/TEST tekstów kalibracyjnych (19 136 / 15 690 słów albo 55% / 45%) |
| `corpora_s7.py` | BANANA-V (losowe ciągi o długościach tokenów VMS), MONO-LAT (szyfr monoalfabetyczny o znanym kluczu), NAI-L (Naibbe + reguły krawędzi z VMS TRAIN), obcinanie kontrol do rozmiarów VMS, pseudo-sekcje i pseudo-ręce, tasowanie w wierszach, permutacja etykiet stron |

Mapa kontrol wymaganych regułą 4 dla każdej części: `R10_AI_DECIPHERMENT.md` §2.
Żadnych danych z `voynich-morphemic-decryption`, z Vision API ani słowników YSHEDY.
