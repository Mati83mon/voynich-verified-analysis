# V6 — ytedy / yshedy: repository LLM file vs human transliterations vs image

| folio | repo_image | raw_ytedy | ZL3b_ytedy | IT2a_ytedy | other_transcribers_ytedy | image_ytedy | raw_yshedy | ZL3b_yshedy | image_yshedy | ZL3b_y_gallows | image_y_gallows | raw_repeats | ZL3b_repeats | image_repeats_seen | ZL3b_longest_run | image_longest_run | raw_tokens | ZL3b_tokens | image_word_blobs | blind |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| f108r | page-194.jpg | 298 | 0 | 0 | F=0, H=0, T=0 | 0 | 0 | 0 | 0 | 10 | 12 | 138 | 7 | 3 | 2 | 2 | 1124 | 493 | 382 | True |
| f112v | page-199.jpg | 842 | 0 | 0 | F=0, H=0, T=0, U=0 | 0 | 0 | 0 | 0 | 6 | 0 | 682 | 1 | 3 | 2 | 2 | 1074 | 418 | 439 | False |
| f114v | page-203.jpg | 993 | 0 | 0 | F=0, H=0, U=0 | 0 | 0 | 0 | 0 | 6 | 7 | 746 | 1 | 1 | 2 | 2 | 1440 | 373 | 354 | True |
| f115r | page-204.jpg | 1014 | 0 | 0 | F=0, H=0, U=0 | 0 | 0 | 0 | 0 | 3 | 3 | 816 | 4 | 4 | 2 | 2 | 1291 | 460 | 388 | True |
| f115v | page-205.jpg | 954 | 0 | 0 | F=0, H=0 | 0 | 0 | 1 | 1 | 10 | 11 | 772 | 2 | 4 | 2 | 2 | 1214 | 408 | 494 | True |
| f26r | page-052.jpg | 48 | 4 | 3 | C=4, F=3, H=3 | 4 | 0 | 0 | 0 | 9 | 7 | 26 | 2 | 2 | 2 | 2 | 183 | 89 | — | False |
| f67v | page-123.jpg | 0 | 0 | 0 | C=0, H=0, U=0, V=0 | 0 | 6 | 0 | 0 | 7 | 3 | 0 | 0 | 0 | 1 | 1 | 94 | 132 | — | True |
| f81v | page-149.jpg | — | 4 | 4 | — | 3 | — | 0 | 0 | 12 | None | — | 3 | 1 | 2 | 2 | — | 254 | — | False |
| f75r | page-136.jpg | 0 | 0 | 0 | — | None | 0 | 2 | None | 2 | None | None | 7 | 1 | 4 | 4 | 97 | 418 | — | False |


Notes:
- f108r: 7 strips; y+gallows shapes mostly y+k; no 5-glyph y-t-e-d-y word confirmed
- f112v: first page read = calibration: first pass missed all 6 y+k words (read 'y' as 'g'); 1 of 3 flagged repeats real
- f114v: 6 strips; near-forms yteedy / ytedshedy present per ZL3b; flagged repeat likely false positive
- f115r: 6 strips; repeats daiin daiin, qokain qokain, qokchedy qokchedy seen
- f115v: 7 strips; yshedy at line 19 confirmed on zoom (zoom made after ZL3b lookup)
- f26r: positive control: 4 ytedy visible at ZL3b lines 2, 4 (x2), 8
- f67v: foldout, 6 crops of radial/ring/label text; no y-sh-e-d-y word
- f81v: positive control, only lines 11-14 inspected: ytedy at line 12 and the manuscript's only 'ytedy ytedy' (line 13) are visible and are in ZL3b/IT2a
- f75r: positive control, only lines ~10-16 inspected: 'qokedy x4' (line 13, split by the drawing) visible and in ZL3b/IT2a
