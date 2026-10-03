# Przegląd metod (zadanie A, seria 7 / rejestracja R11)

Data przeglądu: 2026-10-03. Przegląd powstał **przed** rejestracją R11 i przed napisaniem jakiegokolwiek kodu tej serii.
Każde twierdzenie o pracy źródłowej opiera się na abstrakcie lub stronie wydawcy otwartej w tej sesji (linki na końcu).
Tam, gdzie nie udało się otworzyć źródła, jest to zaznaczone. Nie korzystam z repozytorium `voynich-morphemic-decryption`,
plików z Vision API ani słowników YSHEDY.

Środowisko wykonawcze („Cowork”): 2 rdzenie CPU, 7 GB RAM, bez GPU; dostęp sieciowy do PyPI, Hugging Face, API
Wellcome Collection i części serwerów IIIF (Beinecke, Heidelberg, BSB, Vaticana, e-codices). Gallica i British Library
zwracają 403 przez proxy tej sesji.

Charakter VMS jako problemu (stan z serii 1–6 tego repozytorium): ok. 35 tys. tokenów tekstu akapitowego
(TRAIN 19 136, TEST 15 690 w ZL3b), nieznana jednostka pisma (glif EVA? ligatura? sylaba?), nieznana funkcja spacji,
silne efekty krawędzi wiersza (P1/P3/P5), zależność od sekcji i ręki, brak tekstu równoległego i brak cribów.

## 1. Tabela przeglądowa

Kolumny: **Z** — główne założenia; **Bez cribów/tekstu równoległego?**; **Język docelowy?** — czy metoda wymaga
znanego języka/korpusu tekstu jawnego; **Tryby błędu**; **Cowork** — czy da się uruchomić w tym środowisku w rozsądnym
czasie; **VMS** — czy ma sens dla krótkiego korpusu o nieznanej jednostce.

| Rodzina (przykładowe prace) | Z | Bez cribów? | Język docelowy? | Tryby błędu | Cowork | VMS |
|---|---|---|---|---|---|---|
| **Dekodowanie nienadzorowane, kanał szumowy + EM** (Knight & Yamada 1999; Knight i in. 2006; Ravi & Knight 2008/2009) | tekst = deterministyczne/probabilistyczne przekształcenie tekstu jawnego; znany model języka (n-gramy) | tak | **tak** (LM tekstu jawnego) | lokalne maksima EM; „rozwiązania” dopasowujące częstości bez sensu; zależność od jakości LM | tak (CPU) | tylko jako test hipotezy „VMS = przekształcenie języka X”; wynik musi przejść kontrolę fałszywie pozytywną |
| **Bayesowskie dekodowanie, MCMC, próbkowanie Gibbsa** (Ravi & Knight 2011 — Zodiac 408, szyfry homofoniczne; Chen & Rosenthal 2012 — Metropolis dla podstawienia i transpozycji) | jak wyżej + priory na klucz | tak | **tak** | wolne mieszanie łańcucha; dla krótkich tekstów słaby sygnał (Chen & Rosenthal: ok. 2000 znaków wystarcza dla podstawienia; teksty krótsze/nietypowe gorzej) | tak | jw.; VMS ma ~95 tys. znaków TRAIN — długość wystarcza dla podstawienia, **o ile** VMS jest podstawieniem |
| **Przeszukiwanie kombinatoryczne / restarty / wyżarzanie** (Berg-Kirkpatrick & Klein 2013; AZdecrypt w rozwiązaniu Z340, Oranchak i in. 2024; Lasry 2018) | jw.; problem traktowany jako optymalizacja | tak | **tak** | błędy przeszukiwania vs błędy modelu (Berg-Kirkpatrick & Klein); przy wielkiej przestrzeni wariantów (Z340: setki tysięcy transpozycji) rośnie ryzyko fałszywie pozytywnych fragmentów | tak (numba/C) | jw.; najlepiej zbadane narzędzie dla szyfrów podstawieniowych/homofonicznych |
| **Neuronowe LM w przeszukiwaniu** (Kambhatla i in. 2018 — beam search z neuronowym LM) | jw. | tak | **tak** | koszt obliczeń; poprawa głównie przy krótkich szyfrach | częściowo (CPU wolno) | brak przewagi nad n-gramami przy ~95 tys. znaków; nie wdrażam |
| **Seq2seq / transformery uczone na syntetycznych szyfrach** (Aldarrab & May 2021 — wielojęzyczny model, podstawienie 1:1 bez identyfikacji języka; Kambhatla i in. 2023 — „decipherment as regression”, homofoniczne, kodowanie powtórzeń; Korrapati i in. 2025 — in-context learning) | szyfr z rodziny widzianej w treningu (1:1 lub homofoniczny); tekst jawny w językach z treningu | tak | **tak** (języki treningu) | brak uogólnienia poza rodzinę szyfrów i długości z treningu; Kambhatla 2023: kwadratowy koszt atencji, długie szyfry (~1500 znaków) „extremely compute inefficient” | **nie** w rozsądnym czasie (GPU, miliony przykładów) | rodzina szyfru VMS nieznana → model z założoną rodziną przenosi to założenie do wyniku; nie wdrażam |
| **CipherGAN, CycleGAN dla danych dyskretnych** (Gomez i in. 2018) i następcy | tekst jawny i szyfrogram jako dwa niesparowane korpusy; mapowanie odwracalne | tak | **tak** (korpus tekstu jawnego) | niestabilność treningu GAN na danych dyskretnych (autorzy wprowadzają specjalne relaksacje); testowane na szyfrach przesunięcia i Vigenère'a; ogólniej Caccia i in. 2020: modele MLE z temperaturą przewyższają GAN-y językowe | **nie** niezawodnie (GPU, strojenie) | rodzina VMS ≠ przesunięcie/Vigenère; zadanie pozwala na GAN „tylko jeśli da się wiarygodnie wytrenować” — tu nie da się tego zagwarantować; nie wdrażam |
| **Odczyt języków zaginionych z językiem pokrewnym** (Snyder, Barzilay & Knight 2010 — ugarycki/hebrajski; Luo, Cao & Barzilay 2019 — przepływ o minimalnym koszcie, linearne B; Luo i in. 2021 — prior fonetyczny, brak segmentacji, iberyjski) | istnieje **znany język pokrewny** i kognaty; pismo fonetyczne | tak | **tak, i to pokrewny** | brak języka pokrewnego → metoda nie ma czego dopasować; Luo 2021 sama raportuje brak wystarczających dowodów dla iberyjski–baskijski | częściowo | wymaga założenia języka pokrewnego — zakazane w tej fazie jako punkt wyjścia; nie wdrażam |
| **Anagramy + identyfikacja języka** (Hauer & Kondrak 2016 — 380 języków UDHR, VMS → „sugeruje hebrajski”) | litery wewnątrz słów mogą być przestawione; język z puli UDHR | tak | **tak** (pula języków) | swoboda anagramowania + wybór języka z setek = duża przestrzeń dopasowań; wynik VMS bez kontroli fałszywie pozytywnej na tekstach losowych/generowanych | tak | ostrzeżenie metodologiczne dla tej fazy: każdy „najlepszy język” musi przejść kontrolę Naibbe/losową; nie wdrażam |
| **Identyfikacja typu szyfru** (Nuhn & Knight 2014 — 50 z 56 typów ACA, 58,49% trafności) | szyfr należy do katalogu ACA; cechy częściowo zależne od LM języka | tak | częściowo (cechy z LM angielskiego) | 58% trafności przy znanym katalogu; VMS może nie należeć do żadnego typu | tak | idea „dyskryminacji rodzin” wykorzystana w kalibracji C (który wariant solvera rozwiązuje który szyfr); klasyfikatora ACA nie wdrażam |
| **Nienadzorowana transliteracja znakowa** (Ravi & Knight 2009 — mapowania fonemów bez tekstu równoległego) | jw. kanał szumowy | tak | **tak** | jak dekodowanie | tak | formalnie to samo co solver podstawieniowy; nie osobna implementacja |
| **Nienadzorowana segmentacja słów/morfemów** (Goldwater i in. 2009 — model bayesowski; Mochihashi i in. 2009 — zagnieżdżony Pitman-Yor) | tekst = sekwencja jednostek z rozkładem Zipfa; brak spacji | tak | **nie** | segmentacja ≠ znaczenie; na VMS spacje już są (choć niepewne) | tak | przydatne opisowo (segmenty w słowach); w B wewnątrzsłowna struktura jest modelowana przez bigramy znaków w każdej klasie |
| **HMM** (klasy ukryte; Reddy & Knight 2011 — dwustanowe HMM na znakach VMS: ostatni znak słowa z jednego stanu, reszta z drugiego; klasy słów zgodne z językami Currier A/B) | stacjonarny łańcuch Markowa klas; emisje warunkowe | tak | **nie** | lokalne maksima EM; liczba klas; brak gwarancji, że klasy mają interpretację | tak | **wybrany do B** (w wersji klas słów z emisjami znakowymi, przejściami zależnymi od pozycji i sekcji/ręki) |
| **PCFG / indukcja gramatyki** (Klein & Manning 2004 — DMV; Kim, Dyer & Rush 2019 — compound PCFG) | zdania jako jednostki; drzewa rozbioru | tak | **nie** | wymaga granic zdań — w VMS nieznanych (wiersz ≠ zdanie); dużo danych | częściowo | struktura drzewiasta nieidentyfikowalna bez granic zdań; nie wdrażam |
| **VAE / MLM (BERT-podobne) na znakach** (Bowman i in. 2016; modele maskowane) | ciągła przestrzeń ukryta / predykcja maskowana | tak | **nie** | przeuczenie na ~35 tys. tokenów; perpleksja bez interpretowalnej struktury; trudna kontrola „czy to więcej niż n-gramy” | częściowo (CPU wolno) | nie wnosi nic ponad HMM z wiarygodnością na TEST; nie wdrażam |
| **Porównanie struktury bez tłumaczenia** (Montemurro & Zanette 2013 — informacja słów w skali ~800 słów; Amancio i in. 2013; Sterneck, Polish & Bowern 2021 — modele tematyczne zgodne z ręką i treścią ilustracji; Lindemann & Bowern 2020 — niska entropia warunkowa znaków; Gaskell & Bowern 2022 — bełkot pisany przez ludzi statystycznie podobny do VMS; Parisel 2026 — ilościowe potwierdzenie A/B Currier; Parisel 2025 — kierunkowość pisma) | cechy niezmiennicze względem alfabetu | tak | **nie** | wiele cech nie odróżnia języka od procedury (Gaskell & Bowern); interpretacja „to język” z cech zgodnych z językiem jest nieuprawniona | tak | **lista cech do D** (PPC); nie jako osobna „metoda odczytu” |
| **Kryptoanaliza neuronowa** (Gohr 2019 — dystynktory neuronowe dla zredukowanego Speck32/64) | znany algorytm szyfru blokowego, możliwość generowania par | — | — | nie dotyczy szyfrów ręcznych/nieznanego algorytmu | — | nie dotyczy VMS |
| **Modele procesu generatywnego** (Rugg 2004 — kratka Cardana; Timm & Schinner 2020 i Timm 2014 — „self-citation”; Greshko 2025 — szyfr Naibbe, Cryptologia, doi:10.1080/01611194.2025.2566408; Naibbe-L — wariant z regułą krawędzi z serii 2 tego repozytorium) | konkretna procedura produkcji tekstu | tak | Naibbe: tak (tekst jawny); self-citation: nie | dopasowanie wybranych statystyk ≠ dowód mechanizmu; Greshko sam pisze o niepełnej replikacji własności VMS B | tak | **D** (kontrole predykcyjne a posteriori dla kilku rodzin) |

## 2. Wnioski z przeglądu

1. **Żadna metoda z literatury nie działa bez założenia o tym, czym jest tekst.** Metody „odczytu” (kanał szumowy, MCMC,
   wyżarzanie, seq2seq, CipherGAN, metody języków zaginionych) wymagają znanego języka tekstu jawnego albo języka
   pokrewnego, i zakładają rodzinę przekształcenia. Metody strukturalne (HMM, PCFG, modele tematyczne, cechy
   niezmiennicze) nie wymagają języka, ale **nie dają odczytu**.
2. Dlatego w tej fazie hipoteza językowa nie jest punktem wyjścia, tylko **zmienną testowaną**: solver uruchamiam z pięcioma
   modelami języka (łacina, włoski, niemiecki, hebrajski, arabski) i każdy wynik porównuję z tym samym solverem
   uruchomionym na tekście losowym, Naibbe i Naibbe-L. Brak tej kontroli jest najczęstszym błędem w publikowanych
   „odczytach” VMS (np. wybór „najlepszego języka” z setek bez rozkładu zerowego).
3. Długość VMS (~95 tys. znaków TRAIN) **nie** jest ograniczeniem dla klasycznych szyfrów podstawieniowych i homofonicznych
   (Chen & Rosenthal: ~2000 znaków wystarcza dla podstawienia). Jeżeli więc solver nie znajduje rozwiązania, które przechodzi
   kontrole, to nie z powodu zbyt krótkiego tekstu — o ile kalibracja na tekstach tej samej długości przejdzie.
4. Metody neuronowe wymagające GPU lub milionów syntetycznych przykładów (seq2seq, regresja Kambhatli, CipherGAN) nie dadzą się
   w tym środowisku wytrenować wiarygodnie; a nawet gdyby, przenoszą założenie o rodzinie szyfru z treningu.

## 3. Wybór (maksymalnie dwie metody do implementacji)

| # | Metoda | Zadanie | Dlaczego | Czego **nie** może dać |
|---|---|---|---|---|
| 1 | **HMM klas słów** z emisjami = modele bigramów znaków w klasie, przejściami zależnymi od pozycji w wierszu (P/F/M/L) i od sekcji lub ręki; EM z restartami; wiarygodność na TEST | B | nie zakłada języka; daje mierzalną predykcję TEST; pozwala oddzielić efekty pozycji, sąsiedztwa i sekcji/ręki; ma kontrolę niezmienniczości (szyfr monoalfabetyczny daje identyczny wynik) | żadnego znaczenia klas; klasy bez etykiet semantycznych |
| 2 | **Solver podstawieniowy: wyżarzanie symulowane (Metropolis z temperaturą) z n-gramowym modelem języka** — warianty: V1 monoalfabetyczny, V2 homofoniczny (wiele-do-jednego), V3 pozycyjny (jednostka = glif × pozycja w słowie) | C | najlepiej zbadana rodzina; działa na CPU; daje twarde kryterium kalibracji (odzysk znanego klucza) | odczytu, jeśli VMS nie jest podstawieniem jednostek tekstu jawnego; dla Naibbe (słowo → 1–2 litery) z założenia nie działa — to jest sprawdzane jako kontrola |

Zadanie D (kontrole predykcyjne kilku rodzin mechanizmów) nie jest trzecią metodą „uczenia”, tylko ramą oceny prostych
generatorów (część z nich istnieje w repozytorium od serii 1–2: Naibbe, Naibbe-L). Zadanie E jest osobnym modułem
obrazowym. Oba są wykonywane, bo zadanie je wprost wymienia.

## 4. Źródła (otwarte w tej sesji; dla prac oznaczonych † otwarto tylko metadane/stronę wydawcy)

- Knight & Yamada 1999, *A Computational Approach to Deciphering Unknown Scripts* — https://aclanthology.org/W99-0906/ †
- Knight, Nair, Rathod, Yamada 2006, *Unsupervised Analysis for Decipherment Problems* — https://aclanthology.org/P06-2065/ †
- Ravi & Knight 2009, *Learning Phoneme Mappings for Transliteration without Parallel Data* — https://aclanthology.org/N09-1005/ †
- Ravi & Knight 2011, *Bayesian Inference for Zodiac and Other Homophonic Ciphers* — https://aclanthology.org/P11-1025/ †
- Snyder, Barzilay, Knight 2010, *A Statistical Model for Lost Language Decipherment* — https://aclanthology.org/P10-1107 †
- Luo, Cao, Barzilay 2019, *Neural Decipherment via Minimum-Cost Flow* — https://arxiv.org/abs/1906.06718
- Luo, Hartmann, Santus, Barzilay, Cao 2021, *Deciphering Undersegmented Ancient Scripts Using Phonetic Prior*, TACL — https://aclanthology.org/2021.tacl-1.5/
- Gomez, Huang, Zhang, Li, Osama, Kaiser 2018, *Unsupervised Cipher Cracking Using Discrete GANs*, ICLR — https://arxiv.org/abs/1801.04883
- Caccia i in. 2020, *Language GANs Falling Short*, ICLR — https://arxiv.org/abs/1811.02549
- Kambhatla, Mansouri Bigvand, Sarkar 2018, *Decipherment of Substitution Ciphers with Neural Language Models*, EMNLP — https://aclanthology.org/D18-1102/ †
- Kambhatla, Born, Sarkar 2023, *Decipherment as Regression*, Findings EACL — https://aclanthology.org/2023.findings-eacl.160
- Aldarrab & May 2021, *Can Sequence-to-Sequence Models Crack Substitution Ciphers?*, ACL — https://aclanthology.org/2021.acl-long.561/
- Korrapati, Mendoza, Tomar, Abraham 2025, *Can Transformers Break Encryption Schemes via In-Context Learning?* — https://arxiv.org/html/2508.10235
- Berg-Kirkpatrick & Klein 2013, *Decipherment with a Million Random Restarts*, EMNLP — https://aclanthology.org/D13-1087/
- Chen & Rosenthal 2012, *Decrypting classical cipher text using Markov chain Monte Carlo*, Statistics and Computing 22:397–413 — https://linode.probability.ca/jeff/ftpdir/decipherartpub.pdf
- Oranchak, Blake, Van Eycke 2024, *The Solution of the Zodiac Killer's 340-Character Cipher* — https://arxiv.org/pdf/2403.17350
- Lasry 2018, *A Methodology for the Cryptanalysis of Classical Ciphers with Search Metaheuristics* (rozprawa, Kassel) — https://kobra.uni-kassel.de/handle/123456789/15274 (strona zablokowana przez zabezpieczenie anty-bot; cytuję tylko tytuł i rodzaj pracy)
- Nuhn & Knight 2014, *Cipher Type Detection*, EMNLP — https://aclanthology.org/D14-1185/
- Hauer & Kondrak 2016, *Decoding Anagrammed Texts Written in an Unknown Language and Script*, TACL 4 — https://aclanthology.org/Q16-1006/
- Goldwater, Griffiths, Johnson 2009, *A Bayesian framework for word segmentation*, Cognition † — https://researchers.mq.edu.au/en/publications/a-bayesian-framework-for-word-segmentation-exploring-the-effects-/
- Mochihashi, Yamada, Ueda 2009, *Bayesian Unsupervised Word Segmentation with Nested Pitman-Yor Language Modeling* — https://aclanthology.org/P09-1012/ †
- Reddy & Knight 2011, *What We Know About the Voynich Manuscript*, LaTeCH — https://aclanthology.org/W11-1511/
- Kim, Dyer, Rush 2019, *Compound Probabilistic Context-Free Grammars for Grammar Induction*, ACL — https://aclanthology.org/P19-1228/ †
- Montemurro & Zanette 2013, PLoS ONE 8(6):e66344 — https://pmc.ncbi.nlm.nih.gov/articles/PMC3689824
- Amancio, Altmann, Rybski, Oliveira, Costa 2013, PLoS ONE — https://pmc.ncbi.nlm.nih.gov/articles/PMC3699599 †
- Lindemann & Bowern 2020, *Character Entropy in Modern and Historical Texts* — https://arxiv.org/abs/2010.14697
- Sterneck, Polish, Bowern 2021, *Topic Modeling in the Voynich Manuscript* — https://arxiv.org/abs/2107.02858v1
- Gaskell & Bowern 2022, *Gibberish after all?*, CEUR-WS Vol-3313 — https://ceur-ws.org/Vol-3313/paper4.pdf
- Parisel 2026, *A Quantitative Confirmation of the Currier Language Distinction* — https://arxiv.org/html/2604.25979v2
- Parisel 2025, *Directionality of the Voynich Script* — https://arxiv.org/html/2509.10573v2
- Gohr 2019, *Improving Attacks on Round-Reduced Speck32/64 Using Deep Learning* — https://eprint.iacr.org/2019/037 †
- Rugg 2004, *An elegant hoax? A possible solution to the Voynich manuscript*, Cryptologia † — https://en.wikipedia.org/wiki/Gordon_Rugg
- Timm 2014, *How the Voynich Manuscript was created* — https://arxiv.org/abs/1407.6639v3 (reguły I–IX, s. 17–18, otwarte przez export.arxiv.org)
- Timm & Schinner 2020, *A possible generating algorithm of the Voynich manuscript*, Cryptologia † — lista prac: https://independent.academia.edu/TorstenTimm
- Greshko 2025, szyfr Naibbe, Cryptologia, doi:10.1080/01611194.2025.2566408 — https://www.sci.news/othersciences/linguistics/voynich-manuscript-cipher-14466.html (oraz kod w `third_party/naibbe/`)
- Bowman i in. 2016, *Generating Sentences from a Continuous Space*; Lample i in. 2018, *Unsupervised Machine Translation Using Monolingual Corpora Only* — https://mlanthology.org/iclr/2018/lample2018iclr-unsupervised †
- Strona autora na arXiv (`arxiv.org/a/timm_t_1`) — **nie odczytana** (HTTP 429 od proxy).
