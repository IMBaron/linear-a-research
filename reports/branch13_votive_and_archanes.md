# Branch 13 — Deep Votive Grammar & `CH Archanes ↔ LA Libation` Bridge

- **Seed:** `20261203` | **Runtime:** `21.58s` | **Stdlib-only Python 3.13** | **Zero semantic leakage**
- **Corpus Scope:** `kaphtor_corpus.json` (`1719` docs: `1517` Admin/Non-Z + `202` Z-series [`45` Core Libation + `157` Non-Core Z]), `kaphtor_sigla_db.json`, `cretan_hieroglyphic_inscriptions.json` (`331` unique `CHIC_*` + `54` post-CHIC; synthetic `ARCHANES_FORMULA` & `ARKALOCHORI_AXE` strictly excluded from statistics).

## Task 13.1 — Admin-vs.-Votive Register Spectrum & Secondary Formula Mining (`202` Z-Series)

### 1. Partition & Admin-vs.-Votive Register Spectrum

| Group | Docs | In Core 45 | Clean Types | % Num | % Frac | % Logo | % Any Acct | Admin Lex Overlap (Z, p) | Core Lex Overlap (Z, p) | Mean Log-Odds (Admin > 0) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|---:|
| `Admin_NonZ` | 1517 | 0 | 548 | 21.8% | 9.6% | 15.4% | 26.2% | 548/548 (100.0%, Z=+0.00, p=1.0000) | 4/548 (0.7%, Z=-13.19, p=1.0000) | +0.504 |
| `All_Zb` | 79 | 2 | 47 | 6.3% | 1.3% | 16.5% | 19.0% | 6/47 (12.8%, Z=-12.10, p=1.0000) | 7/47 (14.9%, Z=+2.12, p=0.0448) | -0.106 |
| `NonCore_Zb` | 77 | 0 | 40 | 5.2% | 1.3% | 15.6% | 18.2% | 4/40 (10.0%, Z=-11.64, p=1.0000) | 0/40 (0.0%, Z=-1.79, p=1.0000) | -0.146 |
| `All_Zd` | 3 | 0 | 4 | 33.3% | 33.3% | 0.0% | 33.3% | 0/4 (0.0%, Z=-3.94, p=1.0000) | 0/4 (0.0%, Z=-0.56, p=1.0000) | +1.287 |
| `All_Zg` | 24 | 1 | 11 | 8.3% | 4.2% | 25.0% | 37.5% | 2/11 (18.2%, Z=-5.20, p=1.0000) | 2/11 (18.2%, Z=+1.41, p=0.1852) | +0.177 |
| `All_Zc` | 9 | 2 | 12 | 0.0% | 0.0% | 0.0% | 0.0% | 0/12 (0.0%, Z=-6.86, p=1.0000) | 1/12 (8.3%, Z=+0.15, p=0.5997) | -0.567 |
| `All_Ze` | 6 | 0 | 5 | 0.0% | 0.0% | 0.0% | 0.0% | 0/5 (0.0%, Z=-4.39, p=1.0000) | 0/5 (0.0%, Z=-0.62, p=1.0000) | -0.567 |
| `All_Zf` | 22 | 3 | 23 | 0.0% | 0.0% | 0.0% | 0.0% | 0/23 (0.0%, Z=-9.89, p=1.0000) | 3/23 (13.0%, Z=+1.11, p=0.2198) | -0.567 |
| `NonCore_Z_157` | 157 | 0 | 98 | 4.5% | 2.5% | 11.5% | 15.9% | 6/98 (6.1%, Z=-19.49, p=1.0000) | 1/98 (1.0%, Z=-2.57, p=0.9992) | -0.190 |
| `Unaligned_Za` | 22 | 0 | 9 | 0.0% | 4.5% | 0.0% | 4.5% | 0/9 (0.0%, Z=-6.12, p=1.0000) | 0/9 (0.0%, Z=-0.84, p=1.0000) | -0.418 |
| `All_Za` | 59 | 37 | 47 | 1.7% | 1.7% | 1.7% | 3.4% | 2/47 (4.3%, Z=-13.53, p=1.0000) | 38/47 (80.8%, Z=+20.41, p=0.0002) | -0.444 |
| `Core_Libation_45` | 45 | 45 | 49 | 4.4% | 0.0% | 4.4% | 4.4% | 4/49 (8.2%, Z=-13.04, p=1.0000) | 49/49 (100.0%, Z=+0.00, p=1.0000) | -0.391 |

### 2. Separating Administrative vs. Ritual `Zb` Vessels (`n = 79`)
- **Administrative-like `Zb` (pithoi/jars with numerals, fractions, or commodity logograms `VIN`/`OLE`/`FIC`/`GRA`):** `14` (`17.7%`).
- **Votive / Dedicatory `Zb` (Core Libation `IOZb10`, `ZAZb3` + accounting-free multi-sign clay vessel inscriptions):** `39` (`49.4%`).
- **Short / Single-sign / Fragmentary `Zb` (no accounting markers and no clean multi-sign words):** `26` (`32.9%`).

### 3. Secondary Formula Mining (`157` Non-Core Z-Series Records)
- **Recurring multi-sign words (`freq >= 2` across distinct Non-Core Z objects):** `3` types.

| Word | Objects (n) | Sites | In Admin Corpus (doc freq) | In Core 45 |
|---|---:|---|---|---|
| `pi-mi-ti-ta-ra2` | 2 (`TROZg1, TROZg2`) | Troy | False (0) | False |
| `ja-si` | 2 (`KNZb4, PEZc4`) | Knossos, Petras | False (0) | False |
| `nu-ro` | 2 (`INZb1, KAMZb1`) | Inatos, Kamilari | False (0) | False |

- **Recurring word bigrams (`freq >= 2` across distinct Non-Core Z objects):** `0`.
- **Top recurring 3-sign motifs (`freq >= 2` across distinct Non-Core Z objects, total `5`):**
  - `ma-ti-ti` (2 objects: `HTZd155, HTZd157+156`; examples: `na-ma-ma-ti-ti-*319, wi-ja-su-ma-ti-ti-*319`)
  - `mi-ti-ta` (2 objects: `TROZg1, TROZg2`; examples: `pi-mi-ti-ta-ra2`)
  - `pi-mi-ti` (2 objects: `TROZg1, TROZg2`; examples: `pi-mi-ti-ta-ra2`)
  - `ti-ta-ra2` (2 objects: `TROZg1, TROZg2`; examples: `pi-mi-ti-ta-ra2`)
  - `ti-ti-*319` (2 objects: `HTZd155, HTZd157+156`; examples: `na-ma-ma-ti-ti-*319, wi-ja-su-ma-ti-ti-*319`)

### 4. Branch 10 S2-Calibrated 2-Part MDL & Kober 2×2 Test on Non-Core Z-Series

| Subcorpus | Types (N) | MDL bits/word (obs vs S2 mean, Z, p) | Kober 2×2 Total (obs vs S2 mean, Z, p) | Beats S2? |
|---|---:|---|---|---|
| `All_Zb_79` | 47 | 0.3166 vs 0.7587 (Z=-1.56, p=0.9303) | 0 vs 0.04 (Z=-0.22, p=1.0000) | **NO** |
| `NonCore_Zb_77` | 40 | 0.2601 vs 0.6660 (Z=-1.41, p=0.9403) | 0 vs 0.06 (Z=-0.25, p=1.0000) | **NO** |
| `NonCore_Z_157` | 98 | 0.7923 vs 0.5115 (Z=+1.59, p=0.0647) | 0 vs 0.13 (Z=-0.39, p=1.0000) | **NO** |
| `Core_Libation_45` | 49 | 3.3233 vs 1.6534 (Z=+3.67, p=0.0050) | 1 vs 0.04 (Z=+4.89, p=0.0448) | **YES** |

## Task 13.2 — Systematic `CH Archanes ↔ LA Libation` Cross-Script Structural Bridge

- **Deduplicated Witness Inventory:** `16` unique `CHIC_*` witnesses (`8` carrying BOTH `042-019` and `019-095-052`; `8` carrying `042-019` only/fragmentary) + `2` post-CHIC witnesses (`KN_S_4_4_001` fused `042-019-019-095-052` and `CR_S_1_1_007` `042-019`). FMV-2021 merger `175 -> 042` changes witness count from `16` to `16` (unchanged).
- **CH Sites (`CHIC_*`):** `{'Knossos': 3, 'Samothrace': 3, 'Crete (provenance uncertain)': 2, 'Archanes': 4, 'Crete (provenance unknown)': 2, 'Gouves': 1, 'Moni Odigitria': 1}` | **Categories:** `{'empreintes': 5, 'sceaux': 11}` | **Dates:** `{'Undated': 9, 'MM II ?-[III]': 3, 'MM II': 1, 'MM I A': 3}`.

| Witness ID | Layer | Site | Category | Date | Sequences | 2-Seg Complete? |
|---|---|---|---|---|---|---|
| `CHIC_134` | CHIC | Knossos | empreintes | Undated | `042-019` | no |
| `CHIC_135` | CHIC | Samothrace | empreintes | MM II ?-[III] | `042-019` | no |
| `CHIC_136` | CHIC | Samothrace | empreintes | MM II ?-[III] | `042-019` | no |
| `CHIC_137` | CHIC | Samothrace | empreintes | MM II ?-[III] | `042-019` | no |
| `CHIC_179` | CHIC | Knossos | empreintes | MM II | `042-019 | | 019-095[` | no |
| `CHIC_201` | CHIC | Crete (provenance uncertain) | sceaux | Undated | `X 042-019-•-•` | no |
| `CHIC_202` | CHIC | Archanes | sceaux | Undated | `042-019 | 019-095-052` | YES |
| `CHIC_203` | CHIC | Knossos | sceaux | MM I A | `042-019 | 019-095-052` | YES |
| `CHIC_205` | CHIC | Crete (provenance unknown) | sceaux | Undated | `X 042-019 | 019-095-052` | YES |
| `CHIC_222` | CHIC | Crete (provenance unknown) | sceaux | Undated | `042-019-070-009 ><` | no |
| `CHIC_251` | CHIC | Archanes | sceaux | Undated | `019-095-052 | 042-019 | 094-038 ><` | YES |
| `CHIC_252` | CHIC | Archanes | sceaux | MM I A | `019-095-052 | 042-019 | 062-•-•-•` | YES |
| `CHIC_292` | CHIC | Gouves | sceaux | Undated | `042-019 | ⋋ | Σ | 019-095-052 | Ϙ | Δ` | YES |
| `CHIC_301` | CHIC | Crete (provenance uncertain) | sceaux | Undated | `X 044-049 | X 044-005 | X 018-046 | X 042-019-031` | no |
| `CHIC_313` | CHIC | Moni Odigitria | sceaux | Undated | `042-019 | 019-095-052` | YES |
| `CHIC_315` | CHIC | Archanes | sceaux | MM I A | `042-019 | 019-095-052` | YES |
| `KN_S_4_4_001` | post_CHIC | Knossos | post_chic_seal | Undated | `042-019-019-095-052 | 042-010 | 302-308-309 | *181-*164-*165` | YES |
| `CR_S_1_1_007` | post_CHIC | Crete (post-CHIC) | post_chic_seal | Undated | `042-019` | no |

### Statistical Collocation Strength Inside CH (`CHIC_*` Strictly Deduplicated, `10,000` Permutations)

| Motif | Obs Count | PMI (bits) | Null Mean ± SD | Z-score | Perm p (`10,000`) |
|---|---:|---:|---|---:|---:|
| `042-019` | 16 | +3.302 | 1.620 ± 1.248 | +11.52 | 0.00010 |
| `019-095` | 9 | +5.346 | 0.215 ± 0.458 | +19.17 | 0.00010 |
| `095-052` | 8 | +7.498 | 0.049 ± 0.222 | +35.81 | 0.00010 |
| `019-095-052` | 8 | +13.511 | 0.001 ± 0.024 | +326.66 | 0.00010 |

- **Cross-Face Document-Level Co-Occurrence (`042-019` × `019-095-052`):** `2×2 = [[8, 8], [0, 284]]` (`both = 8`, `only 042-019 = 8`, `only 019-095-052 = 0`, `neither = 284`), Fisher exact `p = 8.690e-12`.
- **Geographic & Support Shift:** CH Archanes (`16/16` portable seals/impressions, reaching off-Crete Samothrace on `CHIC_135, CHIC_136, CHIC_137`) → LA `S3` (`19/19` vessels/tables/votive objects: `{'Stone libation table/vessel': 15, 'Clay/painted vessel': 2, 'Silver pin': 1, 'Terracotta statuette': 1}`), Fisher exact `p = 2.463e-10`.
- **Structural Transformation:** `042-019 | 019-095-052  ->  a-sa | sa-ra-ne` → Neopalatial bridge `KN_S_4_4_001: 042-019-019-095-052 (single face, Neopalatial Knossos Bougada Metochi)` → LA `S3` `A/JA-SA-SA-RA-ME (13x), -MA-NA (1x), -MI (1x), -RA (1x)`.

## Task 13.3 — Votive Sanctuary Dialect Map & The `A- ~ JA-` Sandhi/Hiatus vs. Morphology Test (`45` Core Vessels)

### 1. Sanctuary Dialect Geography (`5,000` Permutations)
- **Overall `NMI(sanctuary; slot_variant)` (`n = 85` tokens across `17` sanctuaries):** `NMI = 0.4726` vs. null `0.4309 ± 0.0201` (`Z = +2.07`, `p = 0.02080`).

| Slot | n | Obs NMI | Null Mean ± SD | Z-score | Perm p (`5,000`) |
|---|---:|---:|---|---:|---:|
| `S1` | 18 | 0.5498 | 0.4738 ± 0.0751 | +1.01 | 0.16937 |
| `S2` | 5 | 1.0000 | 0.2803 ± 0.3592 | +2.00 | 0.19956 |
| `S3` | 19 | 0.5480 | 0.5130 ± 0.0698 | +0.50 | 0.30774 |
| `S4` | 13 | 0.1265 | 0.2233 ± 0.0907 | -1.07 | 0.88802 |
| `S5` | 9 | 0.5040 | 0.4594 ± 0.0956 | +0.47 | 0.52669 |
| `S6` | 9 | 0.5503 | 0.3437 ± 0.0983 | +2.10 | 0.10018 |
| `S7` | 12 | 0.7995 | 0.6621 ± 0.0498 | +2.76 | 0.01520 |

- **Key East Crete (Palaikastro) vs. Central/West Crete Dialect Isoglosses (Exact Fisher `2×2`):**
  - `S5_Palaikastro_IPINAMINA_vs_IPINAMA`: `2×2 = [[2, 0], [0, 6]]`, Fisher `p = 0.035710`, `OR = 999.0`
  - `S4_Palaikastro_UNARUKA_vs_UNAKANASI`: `2×2 = [[2, 3], [1, 7]]`, Fisher `p = 0.510490`, `OR = 4.67`
  - `S2_Palaikastro_DIKITETE_vs_Iouktas_DIKITU`: `2×2 = [[4, 0], [0, 1]]`, Fisher `p = 0.200000`, `OR = 999.0`
  - `Pooled_EastCrete_Palaikastro_S2_S4_S5`: `2×2 = [[8, 3], [1, 14]]`, Fisher `p = 0.000810`, `OR = 37.33`

### 2. The `A- ~ JA-` Sandhi/Hiatus vs. Morphological-Prefix Test
- **Votive Formula Witnesses (`S1/S2/S3`):** `n = 37` (`A-`: `21`, `JA-`: `16`).
- **`H_hiatus` (Inscription-Initial vs. Non-Initial — ALL witnesses):** `A-` is `15` initial vs. `6` non-initial; `JA-` is `3` initial vs. `13` non-initial → Fisher exact **`p = 0.002550`**, `OR = 10.833`.
- **`H_hiatus` (Strictly Left-Intact, excluding `4` left-broken docs `['IOZa8', 'IOZb10', 'PKZa15', 'SYZa1']`):** `A-` is `12` initial vs. `6` non-initial; `JA-` is `2` initial vs. `13` non-initial → Fisher exact **`p = 0.003989`**, `OR = 13.0`.
- **`H_hiatus` (Preceding Vowel Stratification among Non-Initial Tokens):** `JA-` follows `{'a': 2, 'u': 1, 'i': 4, 'e': 3}`; `A-` follows `{'e': 3, 'a': 2, 'i': 1}`. Front-vowel (`-i/-e`) vs. non-front (`-a/-u/-o`) Fisher `p = 1.00000`; preceding `-i` specifically Fisher `p = 0.58791`.
- **`H_harmony` (Within-Inscription Prefix Concord on Multi-Slot Vessels):** `3/5` concordant vessels (`binomial p = 1.00000`); `5/7` concordant adjacent pairs (`binomial p = 0.45312`).
  - `IOZa2` (Iouktas): `S1:A -> S2:JA -> S3:JA` (ALTERNATING)
  - `PKZa11` (Palaikastro): `S1:A -> S2:A -> S3:A` (concordant)
  - `PKZa12` (Palaikastro): `S1:A -> S2:A` (concordant)
  - `PKZa8` (Palaikastro): `S2:JA -> S3:JA` (concordant)
  - `TLZa1` (Troullos): `S1:A -> S3:JA` (ALTERNATING)
- **Sanctuary Conditioning of `A-` vs. `JA-`:** `NMI(site; prefix) = 0.1812` (`p = 0.16677`). Counts: `{'Apodoulou': {'A': 0, 'JA': 1}, 'Iouktas': {'A': 5, 'JA': 6}, 'Knossos': {'A': 0, 'JA': 1}, 'Kophinas': {'A': 1, 'JA': 0}, 'Palaikastro': {'A': 6, 'JA': 5}, 'Platanos': {'A': 0, 'JA': 1}, 'Poros Herakleiou': {'A': 1, 'JA': 0}, 'Prassa': {'A': 1, 'JA': 0}, 'Psykhro': {'A': 0, 'JA': 1}, 'Syme': {'A': 5, 'JA': 0}, 'Troullos': {'A': 1, 'JA': 1}, 'Zakros': {'A': 1, 'JA': 0}}`.
- **Chronological Conditioning:** `{'Undated': {'A': 8, 'JA': 7}, 'LM I / LM IA': {'A': 7, 'JA': 5}, 'MM III–LM I': {'A': 3, 'JA': 4}, 'LM IB': {'A': 2, 'JA': 0}, 'LM IIIA': {'A': 1, 'JA': 0}}`.
- **Per-Slot Confound Audit (`S1` vs. `S3`):** `S1` is `14` `A-` vs. `1` `JA-`; `S3` is `5` `A-` vs. `12` `JA-` (slot Fisher `p = 0.000297`, `OR = 33.6`). Within `S3` alone, `A-` is `2/5` initial vs. `JA-` `1/12` initial (`OR = 7.333`, `p = 0.19118`).
- **Corpus-Wide Control (`kaphtor_sigla_db.json`, edge-intact `flag == [0, 0]`):**
  - `all`: `A-` (35 init / 48 non-init) vs. `JA-` (6 init / 13 non-init), position Fisher `p = 0.44736` (`OR = 1.58`); post-`-i/-e` vs. `-a/-o/-u` Fisher `p = 0.72093` (`OR = 1.533`; `JA-` prev={'u': 2, 'i': 5, 'a': 3}, `A-` prev={'a': 16, 'u': 5, 'o': 2, 'e': 9, 'i': 6}).
  - `admin`: `A-` (26 init / 46 non-init) vs. `JA-` (5 init / 9 non-init), position Fisher `p = 1.00000` (`OR = 1.017`); post-`-i/-e` vs. `-a/-o/-u` Fisher `p = 1.00000` (`OR = 1.327`; `JA-` prev={'u': 2, 'i': 3, 'a': 2}, `A-` prev={'a': 16, 'u': 5, 'o': 2, 'e': 8, 'i': 5}).
  - `votive`: `A-` (4 init / 0 non-init) vs. `JA-` (0 init / 3 non-init), position Fisher `p = 0.02857` (`OR = 999.0`); post-`-i/-e` vs. `-a/-o/-u` Fisher `p = 1.00000` (`OR = 0.0`; `JA-` prev={'i': 2, 'a': 1}, `A-` prev={}).

## Back-Applicable Takeaways for Branches 4B, 8, 10, and 11

- **Branch 4B (Votive Slot Grammar):** The `45`-document Core Libation Formula is statistically unique across the entire `202`-document Z-series; the remaining `157` Z-series objects contain no comparable multi-slot ritual grammar (only `3` recurring multi-sign words, `0` word bigrams). Within the Core Libation Formula, sanctuary dialect geography is statistically significant (`NMI = 0.4726`, `p = 0.0208`; pooled East Crete Palaikastro isogloss across `S2+S4+S5` `p = 0.00081`, `OR = 37.33`).
- **Branch 8 & Branch 11 (CH ↔ LA Cross-Script Alignment & FMV-2021):** After strict deduplication of `ARCHANES_FORMULA`, the `16` unique `CHIC_*` witnesses show extreme internal collocation (`019-095-052` `PMI = +13.511 bits`, `p = 0.00010`; cross-face `042-019` × `019-095-052` Fisher `p = 8.690e-12`), invariant under FMV-2021 (`175 -> 042`). Post-CHIC Neopalatial seal `KN_S_4_4_001` (`042-019-019-095-052` on one face) directly bridges the Protopalatial 2-segment seal formula (`a-sa | sa-ra-ne`) to the Neopalatial fused stone-vessel formula (`A/JA-SA-SA-RA-ME/-MA-NA/-MI`), independently corroborating Branch 8/11's LOOCV retrieval of `042=a`, `095=ra`, `052=ne`, and `019=sa`.
- **Branch 10 (S2-Calibrated Morphology & `A- ~ JA-`):** No non-core Z-series subcorpus (`All_Zb_79`, `NonCore_Zb_77`, `NonCore_Z_157`) beats the S2 bigram-Markov null on 2-part MDL or Kober 2×2 squares; Linear A's S2-surviving morphological signal is 100% localized inside `Core_Libation_45` (`MDL Z2 = +3.67, p = 0.0050`; `Kober Z2 = +4.89, p = 0.0448`). Furthermore, the sole S2-surviving prefix alternation (`A- ~ JA-`) is **not** a corpus-wide phonological glide-insertion rule (Admin control `p = 1.00000`, `OR = 1.017`; preceding-vowel stratification `p = 1.00000`), but a **votive-formula-specific positional/morphological alternation** (`A-` initial vs. `JA-` non-initial `p = 0.002550`, `OR = 10.833`; `S1` vs. `S3` `p = 0.000297`; zero `JA- -> A-` reversals on multi-slot vessels).
