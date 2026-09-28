"""Registry of the diplomatic (line-preserving, abbreviation-preserving) medieval transcriptions used in series 2.

Every entry below was copied from the metadata published by the source dataset itself (README tables,
`data-registry.csv`, CorA headers). Nothing here is inferred from the text of the transcriptions.

Language codes are ISO 639-3 except `ibr` = Ibero-Romance: the HTRomance "Medieval Spain" and HTRogène Spanish
sets contain Castilian, Catalan and Navarro-Aragonese texts and the sources do not give a language per manuscript.

Inclusion rules (fixed before any statistic was computed; see PRE_REGISTRATIONS.md, registration R5):
  * `prose`: the source metadata type is 'prose'; or the type is unknown ('-', blank) and the source genre is
    'Treatises' or 'Documents of practice'; or (CREMMA Medii Aevi, which has no type column) the listed content is
    a prose work. Verse, 'mixed', and unknown-type narratives/poetry are excluded.
  * `century`: from the source metadata. Primary sets use the 14th and 15th century only.
  * MED set: medical, astrological, astronomical and natural-science manuscripts of any century 12-15, prose.
"""
from __future__ import annotations

SOURCES = {
    "HTRomance-LAT": {
        "dir": "HTRomance_medieval-latin",
        "url": "https://github.com/HTRomance-Project/medieval-latin",
        "commit": "fe25eb9ffaa37a32333fe0e3f4093ff4dd8186db",
        "license": "CC BY 4.0",
        "citation": "Clérice, T., Chagué, A. et al., HTRomance, Medieval Latin corpus of ground-truth for HTR and "
                    "Layout Segmentation, doi:10.5281/zenodo.8288817",
        "format": "ALTO v4 (SegmOnto), graphematic transcription, .chocomufin.xml normalisation",
    },
    "HTRomance-ITA": {
        "dir": "HTRomance-Project_medieval-italian",
        "url": "https://github.com/HTRomance-Project/medieval-italian",
        "commit": "af3644de3abf2aae544766675e15311aac1963c7",
        "license": "CC BY 4.0",
        "citation": "HTRomance, Medieval Italian corpus of ground-truth for HTR and Layout Segmentation",
        "format": "ALTO v4 (SegmOnto), graphematic transcription, .chocomufin.xml normalisation",
    },
    "HTRomance-SPA": {
        "dir": "HTRomance-Project_middle-ages-in-spain",
        "url": "https://github.com/HTRomance-Project/middle-ages-in-spain",
        "commit": "6a5f7d0a7b549e5afa458c8949b1e052e863e50d",
        "license": "CC BY 4.0",
        "citation": "HTRomance, Medieval Spain corpus of ground-truth for HTR and Layout Segmentation",
        "format": "ALTO v4 (SegmOnto), graphematic transcription, .chocomufin.xml normalisation",
    },
    "HTRomance-FRA": {
        "dir": "HTRomance-Project_medieval-french",
        "url": "https://github.com/HTRomance-Project/medieval-french",
        "commit": "b7a1a7dbc2d84027384f79a228e509b3010c1cbc",
        "license": "CC BY 4.0",
        "citation": "HTRomance, Medieval French corpus of ground-truth for HTR and Layout Segmentation",
        "format": "ALTO v4 (SegmOnto), graphematic transcription, .chocomufin.xml normalisation",
    },
    "CREMMA-LAT": {
        "dir": "HTR-United_CREMMA-Medieval-LAT",
        "url": "https://github.com/HTR-United/CREMMA-Medieval-LAT",
        "commit": "292525969ad98380b398e6606a9c2a36d51913ae",
        "license": "CC BY 4.0",
        "citation": "CREMMA Medii Aevi (Pinche, Clérice et al.); guidelines: Pinche 2023, JOHD, hal-03828353",
        "format": "ALTO v4 (SegmOnto), graphematic transcription, .chocomufin.xml normalisation",
    },
    "HTRogene-LAT": {
        "dir": "HTRogene_latin",
        "url": "https://github.com/HTRogene/latin",
        "commit": "c2bed97d415192e21461576a63b1d7c19c8370e9",
        "license": "CC BY 4.0",
        "citation": "Hermand, F., Brootcorne, M., Vlachou-Efstathiou, M., Boschetti, F., Fischer, F., Chagué, A., "
                    "Clérice, T., HTRogène, Medieval Latin corpus of ground-truth for HTR and Layout Segmentation",
        "format": "ALTO v4 (SegmOnto), graphematic transcription, .chocomufin.xml normalisation",
    },
    "HTRogene-ITA": {
        "dir": "HTRogene_italian",
        "url": "https://github.com/HTRogene/italian",
        "commit": "617dd9f2c653795545ac735a755aa63f151ce24d",
        "license": "CC BY 4.0",
        "citation": "HTRogène, Medieval Italian corpus of ground-truth for HTR and Layout Segmentation",
        "format": "ALTO v4 (SegmOnto), graphematic transcription, .chocomufin.xml normalisation",
    },
    "HTRogene-SPA": {
        "dir": "HTRogene_spanish",
        "url": "https://github.com/HTRogene/spanish",
        "commit": "febc846c3d54bd1465c61e78fbdaa28529cd9178",
        "license": "CC BY 4.0",
        "citation": "HTRogène, Medieval Spanish corpus of ground-truth for HTR and Layout Segmentation",
        "format": "ALTO v4 (SegmOnto), graphematic transcription, .chocomufin.xml normalisation",
    },
    "CIHAM-Liber": {
        "dir": "CIHAM-HTR_Liber",
        "url": "https://github.com/CIHAM-HTR/Liber",
        "commit": "c4d4d3e388f96639c44e9776674e279cc17e26fb",
        "license": "CC BY 4.0",
        "citation": "CIHAM-HTR, Liber: HTR ground truth (Pierre Bersuire, Nicholas Trevet)",
        "format": "ALTO v4 (SegmOnto), graphematic transcription, .chocomufin.xml normalisation",
    },
    "ReF": {
        "dir": "ReF-v1.0.2",
        "url": "https://www.linguistics.rub.de/ref/ (release ReF v1.0.2)",
        "commit": "ReF-v1.0.2 tarball",
        "license": "CC BY-SA 4.0",
        "citation": "Wegera, K.-P., Solms, H.-J., Demske, U., Dipper, S. (2021). Referenzkorpus Frühneuhochdeutsch "
                    "(1350-1650), Version 1.0. ISLRN 918-968-828-554-7",
        "format": "CorA-XML; diplomatic token layer (tok_dipl/@utf) with manuscript page/column/line layout",
    },
}

# ------------------------------------------------------------------------------------------------------------
# ALTO manuscripts. Fields: ms (stable id), source, folder, lang (ISO 639-3), shelfmark, century, type (as given by
# the source), genre (as given), content (as given), link (catalogue / digitisation as given by the source),
# prose (inclusion rule above), med (medical/astro/natural-science genre).
# ------------------------------------------------------------------------------------------------------------
def _m(ms, source, folder, lang, shelfmark, century, type_, genre, content, link, prose, med=False, date=""):
    return {"ms": ms, "source": source, "folder": folder, "lang": lang, "shelfmark": shelfmark,
            "century": century, "date": date, "type": type_, "genre": genre, "content": content, "link": link,
            "prose": prose, "med": med}


ALTO_MANUSCRIPTS = [
    # ---- HTRomance, medieval Latin (BnF) ----
    _m("lat-bnf-nal-730", "HTRomance-LAT", "bnf-nal-730", "lat", "Paris, BnF, NAL 730", 14, "-", "Narratives", "",
       "https://gallica.bnf.fr/ark:/12148/btv1b10032547z", False),
    _m("lat-bnf-nal-775", "HTRomance-LAT", "bnf-nal-775", "lat", "Paris, BnF, NAL 775", 14, "prose", "Narratives",
       "Legenda aurea", "https://gallica.bnf.fr/ark:/12148/btv1b52509205f", True),
    _m("lat-bnf-lat-7720", "HTRomance-LAT", "bnf-lat-7720", "lat", "Paris, BnF, lat. 7720", 14, "prose", "Treatises",
       "Quintilian, Inst. 11.2.44 sqq.", "https://gallica.bnf.fr/ark:/12148/btv1b8446940n", True),
    _m("lat-bnf-lat-14137", "HTRomance-LAT", "bnf-lat-14137", "lat", "Paris, BnF, lat. 14137", 14, "vers", "Poetry",
       "Catullus", "https://gallica.bnf.fr/ark:/12148/btv1b52000994w", False),
    _m("lat-bnf-lat-14650", "HTRomance-LAT", "bnf-lat-14650", "lat", "Paris, BnF, lat. 14650", 15, "-", "Narratives",
       "Vita Gengulfi", "https://gallica.bnf.fr/ark:/12148/btv1b90683756", False),
    _m("lat-bnf-sl-12", "HTRomance-LAT", "bnf-smith-lesouëf-12", "lat", "Paris, BnF, Smith-Lesouëf 12", 15, "-",
       "Narratives", "", "https://gallica.bnf.fr/ark:/12148/btv1b525133052", False),
    _m("lat-bnf-nal-632", "HTRomance-LAT", "bnf-nal-632", "lat", "Paris, BnF, NAL 632", 15, "-", "Treatises", "",
       "https://gallica.bnf.fr/ark:/12148/btv1b525060135", True),
    _m("lat-bnf-lat-16204", "HTRomance-LAT", "bnf-lat-16204", "lat", "Paris, BnF, lat. 16204", 13, "prose",
       "Treatises", "Albumasar, De revolutionibus annorum mundi; Flores (astrology)",
       "https://gallica.bnf.fr/ark:/12148/btv1b52504905c", True, med=True),
    _m("lat-bnf-lat-16657", "HTRomance-LAT", "bnf-lat-16657", "lat", "Paris, BnF, lat. 16657", 13, "prose",
       "Treatises", "Almagesti minor (astronomy)", "https://gallica.bnf.fr/ark:/12148/btv1b52516888n", True, med=True),
    # ---- CREMMA Medii Aevi (data-registry.csv gives notBefore/notAfter) ----
    _m("lat-arras-861", "CREMMA-LAT", "Arras-861", "lat", "Arras, Bibliothèque municipale, 861", 14, "(content)",
       "Lit.", "Seneca, Ad Lucilium 121-122", "https://bvmm.irht.cnrs.fr/iiif/24540/manifest", True),
    _m("lat-bis-193", "CREMMA-LAT", "BIS-193", "lat", "Paris, Bibliothèque interuniversitaire de la Sorbonne, 193",
       14, "(content)", "Schol.", "Adam Wodeham, Ordinatio IV q.6", "https://nubis.bis-sorbonne.fr/ark:/15733/1t2h",
       True),
    _m("lat-phil-cpp-10a135", "CREMMA-LAT", "Phi_10a135", "lat",
       "Philadelphia, College of Physicians, 10a 135", 14, "(content)", "Medic.", "Tractatus de sterilitate",
       "https://openn.library.upenn.edu/Data/0027/html/cpp_10a_135.html", True, med=True),
    _m("lat-mazarine-915", "CREMMA-LAT", "Mazarine915", "lat", "Paris, Bibliothèque Mazarine, 915", 14, "(content)",
       "Schol.", "Adam Wodeham, Ordinatio", "https://bibnum.institutdefrance.fr/ark:/61562/mz2892", True),
    _m("lat-leipzig-ubl-758", "CREMMA-LAT", "UBL758", "lat", "Leipzig, Universitätsbibliothek, Ms 758", 14,
       "(content)", "Eccl.", "In annuntiatione Mariae (sermon)",
       "https://katalog.ub.uni-leipzig.de/urn/urn:nbn:de:bsz:15-0012-227346", True),
    _m("lat-bnf-lat-6395", "CREMMA-LAT", "Latin6395", "lat", "Paris, BnF, lat. 6395", 14, "(content)", "Lit.",
       "Seneca, Medea (verse drama)", "https://gallica.bnf.fr/ark:/12148/btv1b10720891d", False),
    _m("lat-laur-33-31", "CREMMA-LAT", "LaurentianusPluteus33.31", "lat", "Firenze, BML, Plut. 33.31", 14,
       "(content)", "Lit.", "Priapea (verse)", "http://mss.bmlonline.it/s.aspx?Id=AWOMTaB0I1A4r7GxMWe2", False),
    _m("lat-laur-39-34", "CREMMA-LAT", "LaurentianusPluteus39.34", "lat", "Firenze, BML, Plut. 39.34", 15,
       "(content)", "Lit.", "Priapea (verse)", "http://mss.bmlonline.it/s.aspx?Id=AWOIefvEI1A4r7GxMHus", False),
    _m("lat-vat-pal-lat-373", "CREMMA-LAT", "PalLat373", "lat", "Città del Vaticano, BAV, Pal. lat. 373", 15,
       "(content)", "Schol.", "Plaoul, De fide, lectio 1-2", "https://digi.vatlib.it/view/MSS_Pal.lat.373", True),
    _m("lat-laur-53-08", "CREMMA-LAT", "LaurentianusPluteus53.08", "lat", "Firenze, BML, Plut. 53.08", 15,
       "(content)", "Gramm.", "Donatus, In Phormionem Terenti commentum",
       "http://mss.bmlonline.it/s.aspx?Id=AWOIfbebI1A4r7GxMIYg", True),
    _m("lat-laur-53-09", "CREMMA-LAT", "LaurentianusPluteus53.09", "lat", "Firenze, BML, Plut. 53.09", 15,
       "(content)", "Gramm.", "Donatus, In Phormionem Terenti commentum",
       "http://mss.bmlonline.it/s.aspx?Id=AWOIfKr_I1A4r7GxMIMg", True),
    _m("lat-berlin-hdschr-25", "CREMMA-LAT", "SBB_PK_Hdschr25", "lat", "Berlin, Staatsbibliothek, Hdschr. 25", 15,
       "(content)", "Eccl.", "Book of Hours", "http://resolver.staatsbibliothek-berlin.de/SBB0000457600000000", True),
    _m("lat-berlin-germ-oct-511", "CREMMA-LAT", "BGO-511", "lat", "Berlin, Staatsbibliothek, Germ. Oct. 511", 15,
       "(content)", "Eccl.", "Psalm 6", "https://digital-beta.staatsbibliothek-berlin.de/", True),
    _m("lat-bnf-lat-8236", "CREMMA-LAT", "Latin8236", "lat", "Paris, BnF, lat. 8236", 15, "(content)", "Lit.",
       "Prudentius; Tibullus (verse)", "https://gallica.bnf.fr/ark:/12148/btv1b100353403", False),
    _m("lat-bl-egerton-821", "CREMMA-LAT", "Egerton821", "lat", "London, BL, Egerton MS 821", 12, "(content)",
       "Medic.", "Sortes sanctorum; charms against fever", "http://access.bl.uk/item/viewer/ark:/81055/vdc_100064384124.0x000001",
       True, med=True),
    _m("lat-montpellier-h318", "CREMMA-LAT", "H318", "lat", "Montpellier, BIU Médecine, H 318", 12, "(content)",
       "Medic.", "De urinis; recipes; Constantinus, Liber de coitu; Bartholomaeus Salernitanus, Practica",
       "https://bvmm.irht.cnrs.fr/consult/consult.php?REPRODUCTION_ID=17936", True, med=True, date="1100-1299"),
    _m("lat-munich-clm-13027", "CREMMA-LAT", "CLM13027", "lat", "München, BSB, Clm 13027", 13, "(content)", "Medic.",
       "Liber minor de coitu; Galen, De crisibus", "https://www.digitale-sammlungen.de/de/view/bsb00042773", True,
       med=True),
    _m("lat-bnf-lat-16195", "CREMMA-LAT", "Latin16195", "lat", "Paris, BnF, lat. 16195", 13, "(content)", "Medic.",
       "Questiones de coitu", "https://gallica.bnf.fr/ark:/12148/btv1b9067171j", True, med=True),
    # ---- HTRogène, Latin ----
    _m("lat-an-ll-106b", "HTRogene-LAT", "pierrefitte-sur-seine-archives-nationales-de-france-ll-106b", "lat",
       "Paris, Archives nationales, LL 106B", 14, "prose", "Documents of practice", "Chapter register of Notre-Dame (AN LL 105-128 series, see e-NDP)",
       "https://data.biblissima.fr/entity/Q411767", True),
    _m("lat-an-ll-108a", "HTRogene-LAT", "pierrefitte-sur-seine-archives-nationales-de-france-ll-108a", "lat",
       "Paris, Archives nationales, LL 108A", 14, "prose", "Documents of practice", "Chapter register of Notre-Dame (AN LL 105-128 series, see e-NDP)",
       "https://data.biblissima.fr/entity/Q411768", True),
    _m("lat-an-ll-108b", "HTRogene-LAT", "pierrefitte-sur-seine-archives-nationales-de-france-ll-108b", "lat",
       "Paris, Archives nationales, LL 108B", 14, "prose", "Documents of practice", "Chapter register of Notre-Dame (AN LL 105-128 series, see e-NDP)",
       "https://data.biblissima.fr/entity/Q411769", True),
    _m("lat-bnf-lat-15168", "HTRogene-LAT", "paris-bibliotheque-nationale-de-france-ms-latin-15168", "lat",
       "Paris, BnF, lat. 15168", 14, "prose", "Treatises", "", "https://data.biblissima.fr/entity/Q61002", True),
    _m("lat-an-ll-110", "HTRogene-LAT", "pierrefitte-sur-seine-archives-nationales-de-france-ll-110", "lat",
       "Paris, Archives nationales, LL 110", 15, "prose", "Documents of practice", "Chapter register of Notre-Dame (AN LL 105-128 series, see e-NDP)",
       "https://data.biblissima.fr/entity/Q411770", True),
    _m("lat-an-ll-125", "HTRogene-LAT", "pierrefitte-sur-seine-archives-nationales-de-france-ll-125", "lat",
       "Paris, Archives nationales, LL 125", 15, "prose", "Documents of practice", "Chapter register of Notre-Dame (AN LL 105-128 series, see e-NDP)",
       "https://data.biblissima.fr/entity/Q411771", True),
    _m("lat-biu-sante-5119", "HTRogene-LAT", "paris-biu-sante-5119", "lat", "Paris, BIU Santé, Médecine, 5119", 15,
       "prose", "Treatises", "Treatise held by the medical library (BIU Santé, Médecine); subject: diseases (aegritudines)", "https://data.biblissima.fr/entity/Q180306", True, med=True),
    _m("lat-bnf-fr-442", "HTRogene-LAT", "paris-bnf-fr-442", "lat", "Paris, BnF, fr. 442", 15, "prose", "Narratives",
       "", "https://data.biblissima.fr/entity/Q51207", True),
    # ---- CIHAM Liber (Latin part) ----
    _m("lat-lisboa-bn-il-134", "CIHAM-Liber", "Lisboa_bibl_nac_134", "lat",
       "Lisboa, Biblioteca Nacional, mss. illum. 134", 15, "(content)", "Commentary", "Nicolas Trevet, Commentaries",
       "https://data.biblissima.fr/entity/Q309089", True),
    _m("lat-lisboa-bn-il-135", "CIHAM-Liber", "Lisboa_bibl_nac_135", "lat",
       "Lisboa, Biblioteca Nacional, mss. illum. 135", 15, "(content)", "Commentary", "Nicolas Trevet, Commentaries",
       "https://data.biblissima.fr/entity/Q309089", True),
    # ---- Italian ----
    _m("ita-bnf-it-481", "HTRomance-ITA", "bnf-it-481", "ita", "Paris, BnF, it. 481", 14, "prose", "",
       "Boccaccio, Filocolo", "https://gallica.bnf.fr/ark:/12148/btv1b84268148", True),
    _m("ita-bnf-it-590", "HTRomance-ITA", "bnf-it-590", "ita", "Paris, BnF, it. 590", 14, "prose", "",
       "Virgil, Aeneid (volgarizzamento)", "https://gallica.bnf.fr/ark:/12148/btv1b8433319z", True),
    _m("ita-bnf-it-434", "HTRomance-ITA", "bnf-it-434", "ita", "Paris, BnF, it. 434", 14, "prose", "",
       "Marco Polo, Il Milione", "https://gallica.bnf.fr/ark:/12148/btv1b84363869", True),
    _m("ita-bnf-it-912", "HTRomance-ITA", "bnf-it-912", "ita", "Paris, BnF, it. 912", 14, "prose", "",
       "Cataloghi di prezzi delle merci", "https://gallica.bnf.fr/ark:/12148/btv1b52501692k", True),
    _m("ita-bnf-it-783", "HTRomance-ITA", "bnf-it-783", "ita", "Paris, BnF, it. 783", 14, "prose", "",
       "Dandolo, Cronica", "https://gallica.bnf.fr/ark:/12148/btv1b52515037r", True),
    _m("ita-rouen-leber-1158", "HTRogene-ITA", "rouen-leber-1158", "ita",
       "Rouen, Bibliothèque municipale, Ms. Leber 1158", 15, "prose", "Treatises", "",
       "https://data.biblissima.fr/entity/Q236850", True),
    _m("ita-harvard-typ-316", "HTRogene-ITA", "cambridge-harvard-typ-316", "ita",
       "Cambridge (MA), Harvard University, Houghton Library, MS Typ 316", 15, "prose", "Treatises", "", "", True),
    _m("ita-bodl-canon-ital-260", "HTRogene-ITA", "oxford-bodleian-canon-ital-260", "ita",
       "Oxford, Bodleian Library, MS. Canon. Ital. 260", 15, "prose", "Treatises", "", "", True),
    # ---- Castilian / Catalan ----
    _m("spa-bnf-esp-36", "HTRomance-SPA", "bnf-esp-36", "ibr", "Paris, BnF, esp. 36", 14, "prose", "",
       "Libro del caballero Zifar", "https://gallica.bnf.fr/ark:/12148/btv1b100295099", True),
    _m("spa-bnf-esp-563", "HTRomance-SPA", "bnf-esp-563", "ibr", "Paris, BnF, esp. 563", 14, "prose", "",
       "Canon of Avicenna (medicine)", "https://gallica.bnf.fr/ark:/12148/btv1b100335333", True, med=True),
    _m("spa-bnf-esp-44", "HTRomance-SPA", "bnf-esp-44", "ibr", "Paris, BnF, esp. 44", 14, "prose", "",
       "Legenda aurea", "https://gallica.bnf.fr/ark:/12148/btv1b52506309k", True),
    _m("spa-bnf-esp-65", "HTRomance-SPA", "bnf-esp-65", "ibr", "Paris, BnF, esp. 65", 14, "prose", "",
       "Fors de Navarre", "https://gallica.bnf.fr/ark:/12148/btv1b100361755", True),
    _m("spa-bnf-esp-440", "HTRomance-SPA", "bnf-esp-440", "ibr", "Paris, BnF, esp. 440", 14, "prose", "",
       "Siete Partidas", "https://gallica.bnf.fr/ark:/12148/btv1b10033502d", True),
    _m("spa-bnf-esp-285", "HTRomance-SPA", "bnf-esp-285", "ibr", "Paris, BnF, esp. 285", 15, "prose", "",
       "Linaje de Fernán Pérez de Ayala", "https://gallica.bnf.fr/ark:/12148/btv1b100345896", True),
    _m("cat-bnf-esp-98", "HTRomance-SPA", "bnf-esp-98", "ibr", "Paris, BnF, esp. 98", 15, "prose", "",
       "Ordinacions (Catalan)", "https://gallica.bnf.fr/ark:/12148/btv1b100327930", True),
    _m("spa-bnf-esp-110", "HTRomance-SPA", "bnf-esp-110", "ibr", "Paris, BnF, esp. 110", 15, "prose", "",
       "Suma de los reyes de España", "https://gallica.bnf.fr/ark:/12148/btv1b53158458z", True),
    _m("spa-bnf-esp-533", "HTRomance-SPA", "bnf-esp-533", "ibr", "Paris, BnF, esp. 533", 15, "prose", "",
       "Bursario", "https://gallica.bnf.fr/ark:/12148/btv1b52501946f", True),
    _m("spa-bnf-esp-33", "HTRogene-SPA", "paris-bnf-esp-33", "ibr", "Paris, BnF, esp. 33", 14, "prose", "Treatises",
       "", "https://data.biblissima.fr/entity/Q44326", True),
    _m("spa-bnf-esp-286", "HTRogene-SPA", "paris-bnf-esp-286", "ibr", "Paris, BnF, esp. 286", 15, "prose",
       "Treatises", "", "https://data.biblissima.fr/entity/Q44294", True),
    _m("spa-bnf-esp-458", "HTRogene-SPA", "paris-bnf-esp-458", "ibr", "Paris, BnF, esp. 458", 15, "prose",
       "Treatises", "", "https://data.biblissima.fr/entity/Q44390", True),
    # ---- French ----
    _m("fra-bnf-fr-12554", "HTRomance-FRA", "bnf-fr-12554", "fra", "Paris, BnF, fr. 12554", 14, "prose",
       "Narratives", "roman", "https://gallica.bnf.fr/ark:/12148/btv1b90615215", True),
    _m("fra-bnf-fr-5024", "HTRomance-FRA", "bnf-fr-5024", "fra", "Paris, BnF, fr. 5024", 14, "prose", "",
       "Formulaire d'Odart Morchesne", "https://gallica.bnf.fr/ark:/12148/btv1b9059518w", True),
    _m("fra-bnf-fr-13568", "HTRomance-FRA", "bnf-fr-13568", "fra", "Paris, BnF, fr. 13568", 14, "prose", "",
       "Joinville; Froissart", "https://gallica.bnf.fr/ark:/12148/btv1b8447868p", True),
    _m("fra-bnf-fr-619", "HTRomance-FRA", "bnf-fr-619", "fra", "Paris, BnF, fr. 619", 14, "prose", "",
       "Gaston Phébus, Livre de chasse", "https://gallica.bnf.fr/ark:/12148/btv1b55006072j", True),
    _m("fra-bnf-ars-3346", "HTRomance-FRA", "bnf-arsenal-ms-3346", "fra", "Paris, BnF, Arsenal, ms. 3346", 15,
       "prose", "", "Garin le Lorrain (prose)", "https://gallica.bnf.fr/ark:/12148/btv1b52503762d", True),
    _m("fra-bnf-fr-1357", "HTRomance-FRA", "bnf-fr-1357", "fra", "Paris, BnF, fr. 1357", 15, "prose", "",
       "Simon de Phares, Recueil des plus célèbres astrologues", "https://gallica.bnf.fr/ark:/12148/btv1b90599151",
       True, med=True),
    _m("fra-bnf-fr-2701", "HTRomance-FRA", "bnf-fr-2701", "fra", "Paris, BnF, fr. 2701", 15, "prose", "",
       "Épître de Juvénal des Ursins", "https://gallica.bnf.fr/ark:/12148/btv1b100327752", True),
    _m("fra-bnf-fr-11610", "HTRomance-FRA", "bnf-fr-11610", "fra", "Paris, BnF, fr. 11610", 15, "prose", "",
       "Roman du comte d'Artois", "https://gallica.bnf.fr/ark:/12148/btv1b8451110g", True),
    _m("fra-bnf-naf-27401", "CIHAM-Liber", "BnF_Naf_27401", "fra", "Paris, BnF, NAF 27401", 14, "(content)", "",
       "Pierre Bersuire, French translation of Livy", "https://gallica.bnf.fr/ark:/12148/btv1b10532600x", True),
    _m("fra-bnf-fr-263", "CIHAM-Liber", "BnF_fr_263", "fra", "Paris, BnF, fr. 263", 15, "(content)", "",
       "Pierre Bersuire, French translation of Livy", "https://gallica.bnf.fr/ark:/12148/btv1b8451118s", True),
]

# ReF texts excluded although they pass the header filter (reason recorded in the registry output).
REF_EXCLUDE = {
    "F094": "header: transcribed from an edition ('in Halle Auszug, nur Edition'), not from the manuscript",
    "F131": "header: no library and no shelfmark",
}
REF_MED = {"F001": "Konrad von Megenberg, Buch der Natur (natural history)",
           "F088": "Naturlehre Mainau (natural science)",
           "F116": "Iatromathematisches Hausbuch (astrological medicine)",
           "F120": "Ulmer Wundarznei (surgery)",
           "F137": "Johannes Hartlieb, Buch aller verbotenen Künste (divination, magic)"}

# Maximum number of text lines taken from one ReF text (whole pages in manuscript order until reached), so that
# the long ReF samples do not dominate pooled statistics. ALTO samples are far below this size.
REF_MAX_LINES = 1000
