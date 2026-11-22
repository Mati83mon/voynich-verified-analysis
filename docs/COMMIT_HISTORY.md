# Historia commitów (generowana: `git log --reverse`)

Wygenerowano 2026-11-22 — stan do commitu `a81a4f8` (koniec serii 10); późniejsze commity (dziennik, import audytu) w `git log`. Czasy UTC. Kolejność commitów dowodzi kolejności rejestracja → kod → wyniki w każdej serii.

| # | commit | data (UTC) | opis |
|---|---|---|---|
| 1 | `87ccba0` | 2026-09-28 12:11 | Register hypotheses H0-H12 before any analysis (pre-registration R1) |
| 2 | `b9968a3` | 2026-09-28 17:32 | Pre-registration amendment R2 (H12 design fix) and control corpora |
| 3 | `66b9af5` | 2026-09-28 17:39 | Amendment R3 (H12 decision statistic) + analysis code and unit tests |
| 4 | `f82357e` | 2026-09-28 17:55 | TRAIN stage results + amendment R4 (recorded before any TEST computation) |
| 5 | `61c36cc` | 2026-09-28 18:00 | TEST stage results and pre-registered decisions (no code or threshold changes) |
| 6 | `fd791ab` | 2026-09-28 18:23 | Exploratory post-TEST analyses E1-E3 (not pre-registered, no decision changed) |
| 7 | `fb9ce21` | 2026-09-28 18:23 | H0: blind readings of line-initial / line-final glyphs from Beinecke scans |
| 8 | `598ffbe` | 2026-09-28 18:24 | H0 comparison with ZL3b (after the readings commit) |
| 9 | `c353774` | 2026-09-28 18:30 | Findings, README, errata of the old repository, generated SUMMARY |
| 10 | `5201891` | 2026-09-28 18:36 | Fix 13 discrepancies found by an independent read-only fact-check |
| 11 | `a43f87e` | 2026-09-28 23:07 | Series 2: diplomatic medieval control corpora and pre-registration R5 |
| 12 | `3825979` | 2026-09-28 23:07 | R5: correct the registration timestamp to the commit time (text unchanged otherwise) |
| 13 | `dbea108` | 2026-09-28 23:20 | Series 2 analysis code, unit tests, amendment R6 (before any series-2 result) |
| 14 | `07c29b5` | 2026-09-28 23:24 | Series 2: interval quantiles with infinite enrichment values (inf-inf interpolation gave NaN); found at launch of the TRAIN stage, before any result was written |
| 15 | `530fef9` | 2026-09-28 23:59 | Series 2: TRAIN stage results (in-sample, report only), committed before the TEST stage |
| 16 | `2c22cae` | 2026-09-29 00:52 | Series 2: TEST stage results and decisions (no code or threshold change after TRAIN) |
| 17 | `6e86652` | 2026-09-29 01:03 | Series 2 report: exploratory E4-E7 (post hoc), generated SUMMARY_S2 / PER_MANUSCRIPT / MANUSCRIPTS, findings, README, CHANGELOG |
| 18 | `5026a21` | 2026-10-03 09:56 | Series 2: corrections from the independent fact-check (15 text discrepancies; no result changed) |
| 19 | `20fcd5e` | 2026-10-03 10:48 | Series 3: registration R7 (multi-seed NULL-SHUF rule MS-50, P4b metric) before any series-3 code or computation |
| 20 | `d5008f8` | 2026-10-03 10:56 | Series 3 code and tests (R7): P4b reset metric, NULL-SHUF-50, reclassification, gated runner |
| 21 | `9714cf5` | 2026-10-03 11:01 | Series 3: TRAIN stage (P4b on TRAIN halves, report only), committed before the TEST stage |
| 22 | `6151738` | 2026-10-03 11:38 | Series 3: TEST stage results and decisions (no code or threshold change after TRAIN) |
| 23 | `1553b85` | 2026-10-03 11:46 | Series 3: report generator and SUMMARY_S3 (registered results R7, TEST 6151738) |
| 24 | `47d9625` | 2026-10-03 11:50 | Series 3 exploratory E8 (not pre-registered): plan and code committed before running |
| 25 | `d0dbfc3` | 2026-10-03 12:03 | E8e (post hoc, added after reading E8a/E8b): marginal-permutation bias check of adj_a, committed before running |
| 26 | `3ce4b57` | 2026-10-03 12:19 | Series 3 exploratory E8 results (P4b-S, calibration, high-resolution Holm, E8e bias check) and report section 4 |
| 27 | `2609ab4` | 2026-10-03 12:39 | Series 3 documentation: findings S3-1/S3-2, N17-N19, README, CHANGELOG 1.5.0-1.8.0; independent fact-check corrections (14 items, no number changed) |
| 28 | `2359dfc` | 2026-10-03 12:55 | Gates: append-only registration check (recorded text must remain a byte prefix) |
| 29 | `025fab6` | 2026-10-03 12:56 | Series 4: registration R8 (line formulas and the mechanism of the line-break reset) before any series-4 code or computation |
| 30 | `9158b6c` | 2026-10-03 13:03 | Series 4 code and tests (R8): formula profile, repetition density, formula/continuation split test, NC-D, NC-S, gated runner |
| 31 | `630fa24` | 2026-10-03 13:26 | Series 4 results (R8) and report generator: formula profiles, mechanism split test, VMS sections P4b-S, NC-D/NC-S |
| 32 | `50bed13` | 2026-10-03 13:28 | Series 4 documentation: findings S4-1/S4-2, N20-N22, README, CHANGELOG 1.9.0-2.0.0 |
| 33 | `abaca80` | 2026-10-03 14:51 | Series 4: corrections from the independent fact-check (13 items; no JSON number changed); SUMMARY_S4 reports NC-S over all manuscripts |
| 34 | `eba8523` | 2026-10-03 15:45 | Series 5: registration R9 (within-line repeated phrases and the line-break reset) before any series-5 code or computation |
| 35 | `5bb44e9` | 2026-10-03 15:50 | Series 5 code and tests (R9): phrase sets C1/C2, masked P4b-S, NC-R/NC-F controls, decision and answer rules, git-chronology gate |
| 36 | `5b84596` | 2026-10-03 16:04 | Series 5 results (R9): phrase removal runs, NC-R/NC-F controls, population, decisions |
| 37 | `1a98f92` | 2026-10-03 16:06 | Series 5 report and documentation: SUMMARY_S5, N23-N25, README, CHANGELOG 2.1.0 |
| 38 | `56f9124` | 2026-10-03 16:20 | Series 5: corrections from the independent fact-check (16 items; no JSON number changed) |
| 39 | `dc4f18e` | 2026-10-03 16:49 | Series 6: registration R10 (positional-allography scripts as a control of P5) with the Hebrew/Arabic control data, before any series-6 analysis code or computation |
| 40 | `5e152b3` | 2026-10-03 16:51 | Series 6 code and tests (R10): Hebrew/Arabic token variants, Unicode-joining positional forms, planted positive control, P5 with NULL-SHUF-50 and BANANA-50, git-chronology gate |
| 41 | `b80d84a` | 2026-10-03 17:51 | Series 6 results (R10): P5 on Hebrew/Arabic variants, positive control, NULL-SHUF-50/BANANA-50, manuscripts; SUMMARY_S6 |
| 42 | `c2c11d8` | 2026-10-03 17:52 | Series 6 documentation: findings S6-1/S6-2, N26-N28, README, CHANGELOG 2.2.0 |
| 43 | `a0b33df` | 2026-10-03 17:52 | Annotate the series-4 limitation on positional-allography scripts with the series-6 result |
| 44 | `26c3d89` | 2026-10-03 18:07 | Series 6: corrections from the independent fact-check (16 items; null answer Q1 moved to negative findings N26; no JSON number changed) |
| 45 | `48fab9e` | 2026-10-03 18:36 | Registration R11 (series 7, file R10_AI_DECIPHERMENT.md): AI/cryptanalysis phase pre-registered before any code or computation; method review (task A) and image-collection inventory |
| 46 | `cd25481` | 2026-10-03 20:18 | Series 7 code and tests (R11): class HMM (B), KN char LM + annealing substitution solver with calibration ciphers (C), mechanism generators and PPC features (D), separate illustration module (E); implementation deviations D1-D8 recorded before any registered computation |
| 47 | `4b1dace` | 2026-10-03 20:21 | Series 7 report generator (SUMMARY_S7.md from the stage JSON files; claim -> evidence -> verdict table) |
| 48 | `3adac99` | 2026-10-03 20:25 | Fix NFD/NFC title matching in the Wellcome pool builder (implementation error E1, found before any part-E statistic); regression test; deviation D9 |
| 49 | `1ca8c69` | 2026-10-03 20:46 | Series 7: directory READMEs (methods, controls, calibration, illustration_analysis) |
| 50 | `7b938f6` | 2026-10-03 22:33 | Post-hoc exploratory ES7-1 (length-controlled self-citation D6b) written after the D6 TRAIN fit and before looking at any part-D TEST result; registered decision unchanged |
| 51 | `a64c9ae` | 2026-10-03 22:34 | Report generator: ES7-1 section |
| 52 | `952924f` | 2026-10-03 22:43 | Runner records the HEAD at stage start; implementation note E2 (manifest head of the calibrate stage) |
| 53 | `dd6bdc8` | 2026-10-03 22:44 | Report generator: escape pipes in table cells, fixed corpus order, compact D tables |
| 54 | `745868a` | 2026-10-03 22:52 | Series 7: one-command reproduction script; DINOv2 test uses the revision recorded by the part-E run |
| 55 | `883fcf0` | 2026-10-03 22:52 | Series 7 results (R11): calibration, structure, VMS solver runs, PPC, illustrations, ES7-1; SUMMARY_S7, CONCLUSIONS_S7, negative results, findings, README, CHANGELOG 3.0.0, DATA_PROVENANCE |
| 56 | `3b3500a` | 2026-10-03 23:14 | Fact-check fixes (series 7): criterion (b) independent of (a) (E3), specific level-2 status, manifest written before the report, stage history, --all = text stages, C7 points to the reproduction script; notes E3-E7 and post-computation remarks in R10 |
| 57 | `d7d719d` | 2026-10-03 23:15 | Report: start HEAD of older stage entries derived from git history; provenance of illustration features |
| 58 | `15c068c` | 2026-10-03 23:28 | Series 7 after the independent fact-check: calibration re-evaluated from cached runs (E3), illustration statistics recomputed from saved features (specific level-2 status), SUMMARY regenerated; conclusions, negative/positive findings, README, CHANGELOG corrected (scope of the negative solver result, page-layout interpretation of level 1, non-botanical CHN labels, 119/129 VMS-H pages, stability conditions, wording) |
| 59 | `3ff24b2` | 2026-10-04 14:13 | Registration R12 (series 8): verbose-cipher decoder (Naibbe family, K4/K5 calibration, five languages) and internal cribs (zodiac labels, sign/month-name isomorphs, Astra conditions map); feasibility prototypes disclosed |
| 60 | `13b8955` | 2026-10-04 14:23 | Series 8 code: verbose-cipher decoder VD (MDL segmentation, KL-penalised annealing grid + parallel tempering, LM re-segmentation), K4/K5 calibration ciphers with token truth, protocol (calibration, nulls, V1-V5), crib modules (zodiac loaders, H-K1, H-K2, H-K3, inventory, Astra map), runner with gate, tests; implementation deviations D1-D8 recorded before any registered computation |
| 61 | `a89cd6a` | 2026-10-04 16:26 | Series 8 report generator; DATA_PROVENANCE: series 8 uses no new data (sources and images inspected listed) |
| 62 | `9f2ece8` | 2026-10-04 16:37 | R12: exploratory ES8-1 (post hoc diagnosis of the DEU/HEB calibration failures) written before the null and VMS runs |
| 63 | `a1d47d5` | 2026-10-04 16:37 | ES8-1 script (post hoc diagnosis of DEU/HEB calibration failures; no decision changes) |
| 64 | `82e21d6` | 2026-10-04 17:59 | Series 8 calibration results (R12 §3.5): LAT, ITA, ARA pass (tau 0.071 / 0.355 / 0.212); DEU fails recovery (0/10 runs CER <= 0.20); HEB fails recovery (3/5) and separation; committed before any VMS run |
| 65 | `d9560cd` | 2026-10-04 18:23 | Series 8 VMS results (R12 §3.6): LAT, ITA, ARA — G_TEST negative in all 30 runs (ZL3b and IT2a); V1-V4 not met, V5 not computed |
| 66 | `49f0a40` | 2026-10-04 18:57 | H-K2: exact bitset maximum-clique search (deviation D9; same statistic, nulls and seeds) with an equivalence test against the reference search |
| 67 | `aae27c3` | 2026-10-04 19:12 | Series 8 crib results (R12 §4): H-K1 rejected (S1 0.188 ZL3b / 0.156 IT2a, below the background null); H-K2 calibration passed for all 10 lists, all 20 VMS tests negative (Holm p = 1.0); H-K3 not computed (no language met V1-V5) |
| 68 | `1894f2b` | 2026-10-04 19:17 | Series 8: report (legend, Polish H-K3 note, stage notes in manifest), ES8-1 results (DEU: decoder objective prefers a wrong key over the oracle key - model, not search; HEB seed 3: search failure; recomputation reproduces the registered CER) |
| 69 | `22c09ac` | 2026-10-04 19:33 | Series 8: conclusions, negative results NS8-1..NS8-8, implementation events I1-I6, post-computation remarks in R12 |
| 70 | `b2c85d0` | 2026-10-04 19:34 | Series 8 documentation: README (status, series 8 section, limitations, chronology, structure, reproduction, citations), CHANGELOG 4.0.0, findings N39-N45 and S8-1 |
| 71 | `b60d1a4` | 2026-10-04 19:55 | Series 8 after the independent fact-check: VMS position relative to nulls corrected (within wrong-language nulls for ITA), label occurrences vs signs, 'not found' instead of 'excluded', NAI-L positive-control failure disclosed, prototype DEU rate corrected, ES8-1 scoped to single runs, JS comparison incl. LAT, HEB prediction 'partly correct', D9 timing, chronology order, README D-statements and timings, CPU estimate; post-computation remarks in R12 |
| 72 | `caf2a0e` | 2026-10-04 19:55 | Series 8: report stage re-run after the fact-check (manifest history), full test suite log (156 passed, exit 0) |
| 73 | `56890bd` | 2026-10-04 21:22 | Series 9 phase 0: plan evaluation (PLAN_S9.md) and registration R13 (LM domain audit, plans 1 polyalphabetic periodicity, 5 quire split, 3 alternative units) before any code or computation |
| 74 | `b4df871` | 2026-10-04 21:30 | Series 9 phase 0.5: LM domain audit code (methods/lm_audit.py, calibration/protocol_s9.py, analysis/run_series9.py) with structural/synthetic tests (17 passed); R13 deviation D1 (corrected material counts, implementation details) before any measurement |
| 75 | `40c44c4` | 2026-10-04 21:41 | Series 9 plans 1, 5, 3a: code (column-IC periodicity test with calibration ciphers, quire split + series-1 pipeline, unit inventories + MDL gate) and synthetic/structural tests (12 + 15 passed); R13 deviation D2 before any plan computation |
| 76 | `6bf3b75` | 2026-10-04 23:07 | Series 9: report generator (section A, interim mode) |
| 77 | `b687f20` | 2026-10-04 23:22 | Series 9 PK2: phase 0.5 LM domain audit results (lm_audit.json: m1-m5; LAT-D passes calibration, LAT-DM fails; LAT-D on VMS: V1 not met, guard not met), cache, log, interim SUMMARY_S9 (section A), resume determinism check (2/2 identical) |
| 78 | `6416a10` | 2026-10-04 23:40 | Series 9: report stage (decision R13 §E, predictions, Astra map) and report sections B-E |
| 79 | `d6807e2` | 2026-10-04 23:40 | Series 9 plan 1 calibration (before VMS): no (variant, units) pair passes — variant C: power and C-MONO rules met, but NAI-L (Naibbe with line-edge rules) detected (U1 p=2/201, U2 p=1/201); variant W: C-MONO false positives 2/20 in ITA. C-ALB-W (ARA) and C-ALB-5/15 detected despite periods > 30 (D2 (v) remark was wrong) |
| 80 | `b66c754` | 2026-10-04 23:41 | Series 9 plan 1 VMS stage: not applied (no pair passed calibration); descriptive F, R(p), TTR, Kasiski only (R13 D2 iv) |
| 81 | `4fc2671` | 2026-10-04 23:46 | Series 9 plan 5: quire split (R13\|QUIRE: 15 quires TRAIN, 68.9% of tokens; TEST = quire T only) and series-1 pipeline on the quire TRAIN; split file added to data/SHA256SUMS |
| 82 | `ffae23d` | 2026-10-04 23:50 | Series 9 R13 deviation D3 (before viewing any plan-5 TEST result): H11 is undefined on the quire TEST (one quire, fewer than two sections) — marked not computable, p = 1 in the Holm family, excluded from the replication count; code and tests |
| 83 | `5422db8` | 2026-10-04 23:55 | Series 9 plan 5: series-1 pipeline on the quire TEST (quire T) and comparison with the series-1 decisions |
| 84 | `56878ab` | 2026-10-04 23:56 | Series 9 plan 3a: MDL morph counts under U1/U2/U3 — gate not opened for any inventory; 3b not run |
| 85 | `b0020b9` | 2026-10-04 23:56 | Series 9 report: effect sizes of the central hypotheses (series 1 vs quire split) |
| 86 | `04c545a` | 2026-10-04 23:57 | Series 9 report: F prediction verdict checks both registered clauses |
| 87 | `94b90c9` | 2026-10-04 23:57 | Series 9 report: effect criterion and negative-control flags for the central hypotheses |
| 88 | `9ff7e15` | 2026-10-04 23:57 | Series 9 report stage: decisions.json (conclusion 2, predictions, Astra map) and SUMMARY_S9.md |
| 89 | `8120f35` | 2026-10-04 23:58 | R13: post-computation remarks (D2 v remark wrong, quire TEST = one quire, D3 timing, phase 0.5 interruption) |
| 90 | `a62b7b7` | 2026-10-05 00:01 | Series 9 runner: results in label order (completion order made lm_audit.json byte-irreproducible) |
| 91 | `fe48a2a` | 2026-10-05 00:01 | Series 9: conclusions, negative results NS9-1..NS9-11, implementation events I1-I10; lm_audit.json regenerated in label order (content unchanged) |
| 92 | `acf80cb` | 2026-10-05 10:17 | Series 9 documentation: README (status, series 9 section, limitations, chronology, structure, reproduction), CHANGELOG 5.0.0, findings S9-1, S9-2, N46-N52, DATA_PROVENANCE (quire split, LM corpora), tools/reproduce_series9.sh |
| 93 | `30159f0` | 2026-10-10 15:51 | Series 9 plan 5: TRAIN summary regenerated with the D3 field (not_computable: {}), found by the one-command reproduction test (I11); no number changed |
| 94 | `68adbd2` | 2026-10-10 16:06 | Series 9 after the independent fact-check (20 remarks): test count, C-ALB detections and periods, NAI-L p as 2/201, G truth m2 vs m3, D2 timing caveat, non-detection vs evidence, DEU-0-15 subset, scope of the series-8 V1 statement, IM hedged, HU description, plan 5 without calibration, VMS-TEST length distributions caveat, README items, language; report header and wording; full test suite log (200 passed, exit 0); R13 fact-check remarks |
| 95 | `4269674` | 2026-10-10 16:06 | Series 9: report stage re-run after the fact-check (decisions.json wording, SUMMARY header with last-run and cached CPU times), reproduction_check.json (one-command reproduction: exit 0, results byte-identical) |
| 96 | `b3e3068` | 2026-10-10 16:15 | Series 9: full test suite on the final code (4269674): 200 passed, exit 0 |
| 97 | `fa6072d` | 2026-10-10 20:10 | Series 10 registration R14 (DIPL-15 generator of a 15th-century diplomatic cipher, descriptive/calibration part) with the structural transcription of the key card (ONB Cod. 2398, scan 17) — before any code or generated text |
| 98 | `7f2994e` | 2026-10-10 20:15 | Series 10: DIPL-15 generator (methods/dipl15.py), runner with calibration/VMS/report stages (analysis/run_series10.py), report generator, 14 structural/synthetic tests; R14 deviation D1 (implementation details) before any sample |
| 99 | `3e66d12` | 2026-10-10 20:16 | R14 deviation D2 (after seeing K4 only): K4 tolerance 1e-12 (bitwise comparison fails by <= 5.6e-17); bitwise result reported alongside |
| 100 | `a7e7b80` | 2026-10-10 21:09 | Series 10 calibration (before VMS): K1 13-16/16, K2 max 8 (<13), K3 max 7 (<13), K4 within 1e-12 (D2; bitwise run kept) — calibration passes; 1920 replicates cached |
| 101 | `5dcd019` | 2026-10-10 21:19 | Series 10 VMS comparison: best DIPL-15 configuration 5/16 features on ZL3b (LAT), TRAIN-selected LAT 5/16 and ITA 3/16; Phase-2 gate closed; DIPL-15-R within 1 feature; 480 TRAIN-size and 80 control samples cached |
| 102 | `0a4b1e9` | 2026-10-10 21:20 | Series 10 report: table-safe configuration keys |
| 103 | `a4a484e` | 2026-10-10 21:20 | Series 10 report stage: decisions.json (conclusion 2), SUMMARY_S10.md |
| 104 | `bcf3b57` | 2026-10-10 21:23 | Series 10 runner: fixed PYTHONHASHSEED (F9/F10 of ppc sum over a set; last-bit run-to-run variation made calibration.json/vms.json byte-irreproducible) — I8 |
| 105 | `4b16ad4` | 2026-10-10 21:24 | Series 10 documentation: conclusions, negative results NS10-1..NS10-8, R14 post-computation remarks, README section, reproduce script |
| 106 | `ad62321` | 2026-10-10 21:24 | Series 10 calibration re-run from cache with fixed hash seed (I8); passes unchanged |
| 107 | `dea1f9b` | 2026-10-10 21:24 | Series 10 VMS stage re-run from cache with fixed hash seed (I8); decisions unchanged |
| 108 | `f9333d0` | 2026-10-10 21:24 | Series 10 report stage re-run (fixed hash seed) |
| 109 | `1d08c85` | 2026-10-10 21:24 | Series 10 documentation: findings S10-1, N53-N56, CHANGELOG 6.0.0, conclusions limitation on the hash seed |
| 110 | `9d2b1e8` | 2026-10-10 21:30 | Series 10 runner: pool results in label order (calibration.json key order depended on completion order) — I9 |
| 111 | `b01d7ff` | 2026-10-10 21:31 | Series 10 calibration.json regenerated in label order (content unchanged, I9) |
| 112 | `6fa0e95` | 2026-10-10 21:31 | Series 10: VMS and report stages re-run after I9 (vms.json, decisions.json byte-identical) |
| 113 | `1ecff0f` | 2026-10-10 21:32 | Series 10: reproduction_check.json (one-command reproduction exit 0, results byte-identical) |
| 114 | `301167e` | 2026-10-10 21:47 | Series 10 after the independent fact-check: predictions wording, CHANGELOG I1-I9, 'Wniosek serii 10' (5/16 vs best family 4/16), rendering blind spot, DIPL-15-R affects F15, ranges, NS10-3 direction/ratios/causal hedge, F11 not predicted, K1 scope (4 configurations), E1 remark, Dante cantiche, K4 bitwise in SUMMARY, current report entry in SUMMARY header, undisclosed simplifications and implementation details recorded in R14 and the transcription |
| 115 | `512e155` | 2026-10-10 21:48 | Series 10 report stage re-run after the fact-check fixes |
| 116 | `ad69f43` | 2026-10-10 21:57 | Series 10: final reproduction check (exit 0) and full test suite (214 passed, exit 0) on 512e155 |
| 117 | `a81a4f8` | 2026-10-10 21:57 | Series 10: key-card structure JSON added to data/SHA256SUMS |
