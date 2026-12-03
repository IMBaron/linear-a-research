# Branch 3 Audit Report: Kaphtor v1.3.2 Tests D, J & K

**Audit Script:** [audit_tests_djk.py](file:///C:/Users/durin/.gemini/antigravity/scratch/linear-a-research/branch3_kaphtor_audit/audit_tests_djk.py)  
**Machine-Readable Results:** [branch3_audit_djk.json](file:///C:/Users/durin/.gemini/antigravity/scratch/linear-a-research/reports/branch3_audit_djk.json)  
**Vendored Target (Unmodified):** `branch3_kaphtor_audit/vendor_kaphtor/models/language-id-kernel/` (`anchors_d.py`, `auto_anchors_j.py`, `fractions_k.py`)

---

## Executive Summary

All five controlled experiments enforce the **Fairness Gold Standard**: every methodological fix is evaluated side-by-side on **Mycenaean Linear B (real Greek positive control)** and **Linear A**.

1. **Fairness Gold Standard Passed Everywhere:** Across every single cleaned configuration (`R1_strict`, `R2_accounting_fair`, `cap=0`, `equalized_min_cap_top`, `equalized_min_cap_rand20`, and `D1_fix_kilu_to_kalu`), **Mycenaean Linear B is decisively identified as Greek**—and in Tests J and K, the cleaned accounting regex `R2_accounting_fair` actually **strengthens** Linear B Greek (`LB_ACCOUNTING_PAIR`: $\Delta\text{LL}$ rises from `+0.280` to `+1.583`; `LB_ANCHORS`: `+3.876` to `+5.179`; `LB_ANCHORS_EXT9`: `+6.177` to `+7.448`; 20/20 random equalized draws won by Greek).
2. **Exp 1 (`DEFICIT` Regex Audit):** Kaphtor's `R0_kaphtor` regex includes `finished|complete|end`, injecting 7 non-deficit words into the 12-word Semitic `DEFICIT` synset (including `TOTAL` words `gamru` 'complete; total' and `gamāru` 'complete'), while Sumerian gets only 1 word (`imba`). Under `R2_accounting_fair`, **Test K collapses on Linear A**: `LA_ACCOUNTING_PAIR` drops from $\Delta\text{LL} = +1.190$ to `+0.316` (Semitic `p_perm=0.0148` vs Sumerian `0.0134`), and `LA_ACCOUNTING_TRIAD` collapses to a virtual 3-way tie ($\Delta\text{LL} = +0.027$, where both Greek `p_perm=0.0084` and Sumerian `p_perm=0.0134` beat Semitic `0.0164`).
3. **Exp 2 (Synset-Size Equalization & Cap Audit):** Equalizing synset sizes to $M_c = \min(|C_{\text{sem}}|, |C_{\text{grk}}|, |C_{\text{sum}}|)$ preserves Linear B Greek (20/20 random draws under `R2`, `LB_ANCHORS_EXT9` `p_concept=0.015` under top-$M_c$), and Semitic still leads by LL on `LA_DEDUP_7/9/12` (due to the 3 trade loans), **but Semitic semantic specificity (`p_concept`) loses significance at $\alpha = 0.05$ across all three tiers** (`R2` top-$M_c$: `0.1571 / 0.1341 / 0.0570`; `R2` rand20 mean: `0.1442 / 0.1194 / 0.1111`).
4. **Exp 3 (Anchor Hygiene & Wanderwort Stratification — Decisive Result):** Stripping non-standalone/header anchors (`A-KA-NU`, `KA-PA`, `PO-TO-KU-RO`) and the 3 East Mediterranean trade loans (`KU-NI-SU`, `SU-PU`, `KA-DI`) **completely eliminates the Semitic advantage in Test J**. Under `R2_accounting_fair` + `equalized_min_cap_top`, **both `NON_WANDERWORT_4` ($\Delta\text{LL} = +0.663$, Sem `p_concept=0.5833`) and `NON_WANDERWORT_7_PA3` ($\Delta\text{LL} = +0.394$, Sem `p_concept=0.1286`) flip to Greek**, while Linear B Greek still wins at $\Delta\text{LL} = +5.323$ and $+7.397$.
5. **Exp 4 (Trade-Loan Contamination Falsification on Real Greek):** Substituting just **3 trade loans** (`KA-DI`, `KU-NI-SU`, `SU-PU`) into real Mycenaean Linear B Greek (`n=6`) causes Test J to **misclassify real Greek**: under `R0_kaphtor`, Sumerian wins (`dLL=+0.562`, `p_perm=0.0052`) and Semitic beats Greek with a falsely significant `p_perm=0.0018`; under `R2_accounting_fair`, **Semitic wins outright on real Greek** (`dLL=+0.078`, `Z=+2.99`, `p_perm=0.0012`).
6. **Exp 5 (Test D Hand-Curated Synsets Audit):** `anchors_d.py` encodes unattested `"kilu"` `("k","i","l","u")` (`dist=0.175` to `KI-RO`) instead of attested Akkadian `kalû` `("k","a","l","u")` (`dist=0.350`, `-0.646` LL). Combining `kilu -> kalu` with non-wanderwort stratification (`D4_clean_combined_3`: `KU-RO, KI-RO, PA-TA-QE`) drops Linear A Semitic from $\Delta\text{LL}=+13.585, \Delta Z=+4.46, p=0.0002$ down to $\Delta\text{LL}=+2.317, \Delta Z=+1.44, p=0.0018$—failing Kaphtor's own Test D calibration gates ($\Delta\text{LL} \ge 5.0$, $\Delta Z \ge 2.0$, $p \le 0.001$).

---

## Experiment 1: `DEFICIT` Regex Audit (Tests J & K, `n_perm=5000`, `cap=40`)

### 1.1 Regex Definitions & Matched `DEFICIT` Headwords

- **`R0_kaphtor`:** `\b(deficit|owe|debt|missing|shortfall|lack|lacking|finished|complete|end|schuld|mangel|fehlbetrag)\b`
- **`R1_strict`:** `\b(deficit|owe|debt|missing|shortfall|lack|lacking|schuld|mangel|fehlbetrag)\b`
- **`R2_accounting_fair`:** `\b(deficit|owe|owed|debt|missing|shortfall|shortage|lack|lacking|remainder|balance|due|withhold|arrears|schuld|mangel|fehlbetrag)\b`

| Regex | Semitic Raw (Capped) | Greek Raw (Capped) | Sumerian Raw (Capped) | Notable Artifacts |
|---|---:|---:|---:|---|
| `R0_kaphtor` | 12 (12) | 366 (40) | 1 (1) | 7 of 12 Semitic hits are non-deficit (`qītu` 'end', `šuklulu` 'complete', `gamru`/`gamāru` 'complete; total', `qatû` 'ended', `šalmu` 'intact', `taqtītu` 'termination'). Greek `opero` (`dist=0.0`) ranked **#99** (excluded by `cap=40`). |
| `R1_strict` | 5 (5) | 127 (40) | 1 (1) | Clean deficit glosses for Semitic (`ḫubullu`, `ḫiṭītu`, `ḫalqu`, `ḫaliqtu`, `maṭû`). Greek `opero` still ranked **#52** (excluded by `cap=40`). Sumerian still only `imba`. |
| `R2_accounting_fair` | 10 (10) | 229 (40) | 8 (8) | Adds genuine accounting terms: Semitic `šittu`, `rēḫtu`, `nappaltu`, `šitqulu`, `warkītu`; Sumerian `niŋkud` 'due', `imba` 'deficit', `laʾu` 'arrears', `situm` 'balance', `nuŋal` 'shortage', `ibtag`/`kalaʾa`/`niŋegir` 'remainder'. Greek `opero` ranked **#73** (still excluded by `cap=40`). |

**Exact Semitic & Sumerian `DEFICIT` Headwords:**
- **`R0_kaphtor` Semitic (12):** `#1 qītu (Ki-Tu, d_kiro=0.500)`, `#2 šuklulu (Su-Ku-Ru-Ru, 0.550)`, `#3 ḫubullu (Ku-Pu-Ru, 0.483)`, `#4 gamru (Ka-Mu-Ru, 0.483)`, `#5 ḫiṭītu (Ki-Ti-Tu, 0.583)`, `#6 gamāru (Ka-Ma-Ru, 0.483)`, `#7 qatû (Ka-Tu, 0.675)`, `#8 šalmu (Sa-Ru-Mu, 0.700)`, `#9 taqtītu (Ta-Ki-Ti-Tu, 0.625)`, `#10 ḫalqu (Ka-Ku, 0.675)`, `#11 ḫaliqtu (Ka-Ri-Ku-Tu, 0.550)`, `#12 maṭû (Ma-Tu, 1.000)`.
- **`R1_strict` Semitic (5):** `#1 ḫubullu (Ku-Pu-Ru, 0.483)`, `#2 ḫiṭītu (Ki-Ti-Tu, 0.583)`, `#3 ḫalqu (Ka-Ku, 0.675)`, `#4 ḫaliqtu (Ka-Ri-Ku-Tu, 0.550)`, `#5 maṭû (Ma-Tu, 1.000)`.
- **`R2_accounting_fair` Semitic (10):** `#1 šittu (Si-Tu, 0.925)`, `#2 nappaltu (Na-Pa-Tu, 0.917)`, `#3 ḫubullu (Ku-Pu-Ru, 0.483)`, `#4 rēḫtu (Re-Ku-Tu, 0.700)`, `#5 ḫiṭītu (Ki-Ti-Tu, 0.583)`, `#6 šitqulu (Si-Tu-Ku-Ru, 0.550)`, `#7 ḫalqu (Ka-Ku, 0.675)`, `#8 ḫaliqtu (Ka-Ri-Ku-Tu, 0.550)`, `#9 warkītu (Wa-Ki-Tu, 0.583)`, `#10 maṭû (Ma-Tu, 1.000)`.
- **`R0` & `R1` Sumerian (1):** `#1 imba (i-Pa, d_kiro=0.925, d_opero=0.483)`.
- **`R2_accounting_fair` Sumerian (8):** `#1 niŋkud (Ni-Ku-Ku, 0.700)`, `#2 imba (i-Pa, 0.925)`, `#3 laʾu (Ra-u, 0.925)`, `#4 situm (Si-Tu, 0.925)`, `#5 nuŋal (Nu-Ka, 0.925)`, `#6 ibtag (i-Pa-Ta, 0.867)`, `#7 kalaʾa (Ka-Ra-a, 0.483)`, `#8 niŋegir (Ni-Ke-Ki, 0.700)`.

### 1.2 Test K Accounting-Register Results (`n_perm=5000`, `cap=40`, `seed=20261124`)

| Regex | Dataset | Winner | $\Delta\text{LL}$ | Semitic LL ($Z, p$) | Greek LL ($Z, p$) | Sumerian LL ($Z, p$) |
|---|---|---|---:|---:|---:|---:|
| `R0_kaphtor` | **LB_ACCOUNTING_PAIR** (Control) | **greek** | `+0.280` | `-10.233` (`+0.14`, `0.4013`) | **`-7.801`** (`+2.48`, `0.0144`) | `-8.081` (`+1.23`, `0.1078`) |
| `R0_kaphtor` | `LA_ACCOUNTING_PAIR` | semitic | `+1.190` | `-6.807` (`+3.15`, `0.0148`) | `-7.996` (`+1.75`, `0.0544`) | `-8.698` (`+2.29`, `0.0308`) |
| `R0_kaphtor` | `LA_ACCOUNTING_TRIAD` | semitic | `+0.551` | `-11.239` (`+2.86`, `0.0128`) | `-11.790` (`+2.80`, `0.0084`) | `-12.842` (`+2.75`, `0.0166`) |
| `R1_strict` | **LB_ACCOUNTING_PAIR** (Control) | **greek** | `+0.269` | `-9.991` (`+0.57`, `0.2641`) | **`-7.811`** (`+2.35`, `0.0220`) | `-8.081` (`+1.23`, `0.1078`) |
| `R1_strict` | `LA_ACCOUNTING_PAIR` | semitic | `+1.046` | `-6.953` (`+3.12`, `0.0072`) | `-8.000` (`+1.62`, `0.0544`) | `-8.698` (`+2.29`, `0.0308`) |
| `R1_strict` | `LA_ACCOUNTING_TRIAD` | semitic | `+0.407` | `-11.386` (`+2.81`, `0.0104`) | `-11.793` (`+2.68`, `0.0098`) | `-12.842` (`+2.75`, `0.0166`) |
| `R2_accounting_fair` | **LB_ACCOUNTING_PAIR** (Control) | **greek** | **`+1.583`** | `-10.233` (`+0.16`, `0.4047`) | **`-7.873`** (`+2.43`, `0.0178`) | `-9.456` (`+0.55`, `0.2656`) |
| `R2_accounting_fair` | `LA_ACCOUNTING_PAIR` | semitic | **`+0.316`** | `-7.155` (`+2.86`, `0.0148`) | `-7.929` (`+1.79`, `0.0480`) | `-7.471` (`+2.76`, `0.0134`) |
| `R2_accounting_fair` | `LA_ACCOUNTING_TRIAD` | semitic | **`+0.027`** | `-11.588` (`+2.64`, `0.0164`) | `-11.722` (`+2.82`, `0.0084`) | `-11.615` (`+2.92`, `0.0134`) |

### 1.3 Test J Results Under `R0`, `R1`, `R2` (`n_perm=5000`, `cap=40`, `seed=20261123`)

| Regex | Dataset | Winner | $\Delta\text{LL}$ | Winner `p_perm` | Winner `p_concept` | Semitic LL | Greek LL | Sumerian LL |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `R0_kaphtor` | **LB_ANCHORS** | **greek** | `+3.876` | `0.0002` | `0.0139` | `-28.260` | `-21.988` | `-25.864` |
| `R0_kaphtor` | **LB_ANCHORS_EXT9** | **greek** | `+6.177` | `0.0002` | `0.0001` | `-41.703` | `-34.182` | `-40.359` |
| `R0_kaphtor` | `LA_ANCHORS` (8) | semitic | `+4.054` | `0.0002` | `0.0252` | `-29.187` | `-33.287` | `-33.241` |
| `R0_kaphtor` | `LA_DEDUP_7` | semitic | `+4.342` | `0.0002` | `0.0111` | `-24.754` | `-29.493` | `-29.096` |
| `R0_kaphtor` | `LA_DEDUP_9` | semitic | `+3.863` | `0.0002` | `0.0032` | `-33.883` | `-37.745` | `-38.722` |
| `R0_kaphtor` | `LA_DEDUP_12` | semitic | `+4.200` | `0.0002` | `0.0010` | `-46.105` | `-50.306` | `-52.543` |
| `R1_strict` | **LB_ANCHORS** | **greek** | `+3.865` | `0.0002` | `0.0111` | `-28.017` | `-21.999` | `-25.864` |
| `R1_strict` | **LB_ANCHORS_EXT9** | **greek** | `+6.166` | `0.0002` | `0.0001` | `-41.461` | `-34.193` | `-40.359` |
| `R1_strict` | `LA_ANCHORS` (8) | semitic | `+3.907` | `0.0002` | `0.0409` | `-29.333` | `-33.290` | `-33.241` |
| `R1_strict` | `LA_DEDUP_7` | semitic | `+4.196` | `0.0002` | `0.0206` | `-24.901` | `-29.497` | `-29.096` |
| `R1_strict` | `LA_DEDUP_9` | semitic | `+3.719` | `0.0002` | `0.0062` | `-34.029` | `-37.748` | `-38.722` |
| `R1_strict` | `LA_DEDUP_12` | semitic | `+4.057` | `0.0002` | `0.0031` | `-46.252` | `-50.309` | `-52.543` |
| `R2_accounting_fair` | **LB_ANCHORS** | **greek** | **`+5.179`** | `0.0002` | `0.0139` | `-28.259` | `-22.060` | `-27.239` |
| `R2_accounting_fair` | **LB_ANCHORS_EXT9** | **greek** | **`+7.448`** | `0.0002` | `0.0001` | `-41.702` | `-34.254` | `-41.734` |
| `R2_accounting_fair` | `LA_ANCHORS` (8) | semitic | `+2.478` | `0.0002` | `0.0492` | `-29.535` | `-33.219` | `-32.014` |
| `R2_accounting_fair` | `LA_DEDUP_7` | semitic | `+2.767` | `0.0002` | `0.0175` | `-25.103` | `-29.426` | `-27.869` |
| `R2_accounting_fair` | `LA_DEDUP_9` | semitic | `+3.264` | `0.0002` | `0.0064` | `-34.231` | `-37.678` | `-37.495` |
| `R2_accounting_fair` | `LA_DEDUP_12` | semitic | `+3.784` | `0.0002` | `0.0027` | `-46.454` | `-50.238` | `-51.316` |

---

## Experiment 2: Synset-Size Equalization & Cap Audit (Test J)

Equalized cap sizes $M_c = \min(|C_{\text{sem}}|, |C_{\text{grk}}|, |C_{\text{sum}}|)$:
- `R0_kaphtor`: `TOTAL=9, DEFICIT=1, BOWL=12, JAR=25, WHEAT=13, TRIPOD=1, SWORD=4, WOOL=40, OIL=9, WINE=2`
- `R2_accounting_fair`: `TOTAL=9, DEFICIT=8, BOWL=12, JAR=25, WHEAT=13, TRIPOD=1, SWORD=4, WOOL=40, OIL=9, WINE=2`

### 2.1 `R0_kaphtor` Across Cap Modes

| Cap Mode | Dataset | Winner (or Wins/20) | $\Delta\text{LL}$ | Sem LL (`p_perm`, `p_concept`) | Grk LL (`p_perm`, `p_concept`) | Sum LL (`p_perm`, `p_concept`) |
|---|---|---|---:|---:|---:|---:|
| `cap=40` | **LB_ANCHORS** | **greek** | `+3.876` | `-28.260` (`0.1608`, `0.7750`) | **`-21.988`** (`0.0002`, `0.0139`) | `-25.864` (`0.0560`, `0.0139`) |
| `cap=0` | **LB_ANCHORS** | **greek** | `+3.925` | `-28.260` (`0.1608`, `0.7750`) | **`-21.939`** (`0.0002`, `0.0014`) | `-25.864` (`0.0560`, `0.0139`) |
| `eq_top` | **LB_ANCHORS** | **greek** | `+4.680` | `-29.531` (`0.5177`, `0.9542`) | **`-21.048`** (`0.0002`, `0.0236`) | `-25.727` (`0.0556`, `0.0069`) |
| `eq_rand20` | **LB_ANCHORS** | **greek (17/20)** | `+2.594±1.917` | `-28.581` (`0.2556`, `0.6842`) | **`-23.678`** (`0.0291`, `0.2392`) | `-25.863` (`0.0599`, `0.0120`) |
| `cap=40` | **LB_ANCHORS_EXT9** | **greek** | `+6.177` | `-41.703` (`0.1070`, `0.2880`) | **`-34.182`** (`0.0002`, `0.0001`) | `-40.359` (`0.1380`, `0.1097`) |
| `cap=0` | **LB_ANCHORS_EXT9** | **greek** | `+5.884` | `-41.703` (`0.1070`, `0.2880`) | **`-34.475`** (`0.0002`, `0.0001`) | `-40.359` (`0.1380`, `0.1097`) |
| `eq_top` | **LB_ANCHORS_EXT9** | **greek** | `+6.753` | `-42.372` (`0.2775`, `0.3813`) | **`-33.469`** (`0.0002`, `0.0071`) | `-40.222` (`0.1346`, `0.0993`) |
| `eq_rand20` | **LB_ANCHORS_EXT9** | **greek (19/20)** | `+4.051±2.672` | `-42.106` (`0.1850`, `0.3610`) | **`-36.362`** (`0.0278`, `0.1728`) | `-40.358` (`0.1469`, `0.1047`) |
| `cap=40` | `LA_DEDUP_7` | semitic | `+4.342` | `-24.754` (`0.0002`, `0.0111`) | `-29.493` (`0.0480`, `0.7310`) | `-29.096` (`0.0058`, `0.5778`) |
| `cap=0` | `LA_DEDUP_7` | semitic | `+4.315` | `-24.754` (`0.0002`, `0.0111`) | `-29.069` (`0.0062`, `0.6032`) | `-29.096` (`0.0058`, `0.5778`) |
| `eq_top` | `LA_DEDUP_7` | semitic | `+4.708` | `-25.069` (`0.0008`, **`0.0571`**) | `-29.777` (`0.0452`, `0.7278`) | `-29.871` (`0.0118`, `0.7659`) |
| `eq_rand20` | `LA_DEDUP_7` | semitic (20/20) | `+3.407±1.203` | `-25.623` (`0.0027`, **`0.1207`**) | `-29.550` (`0.0385`, `0.6484`) | `-29.206` (`0.0086`, `0.5875`) |
| `cap=40` | `LA_DEDUP_9` | semitic | `+3.863` | `-33.883` (`0.0002`, `0.0032`) | `-37.745` (`0.0102`, `0.6290`) | `-38.722` (`0.0090`, `0.6527`) |
| `cap=0` | `LA_DEDUP_9` | semitic | `+3.802` | `-33.883` (`0.0002`, `0.0032`) | `-37.685` (`0.0018`, `0.7157`) | `-38.722` (`0.0090`, `0.6527`) |
| `eq_top` | `LA_DEDUP_9` | semitic | `+3.603` | `-34.523` (`0.0008`, **`0.0559`**) | `-38.126` (`0.0086`, `0.7261`) | `-39.360` (`0.0142`, `0.7818`) |
| `eq_rand20` | `LA_DEDUP_9` | semitic (20/20) | `+3.390±1.234` | `-34.756` (`0.0024`, **`0.0974`**) | `-38.255` (`0.0159`, `0.6917`) | `-38.882` (`0.0140`, `0.6661`) |
| `cap=40` | `LA_DEDUP_12` | semitic | `+4.200` | `-46.105` (`0.0002`, `0.0010`) | `-50.306` (`0.0068`, `0.6354`) | `-52.543` (`0.0200`, `0.8502`) |
| `cap=0` | `LA_DEDUP_12` | semitic | `+4.101` | `-46.105` (`0.0002`, `0.0010`) | `-50.206` (`0.0022`, `0.6589`) | `-52.543` (`0.0200`, `0.8502`) |
| `eq_top` | `LA_DEDUP_12` | semitic | `+4.067` | `-46.769` (`0.0008`, `0.0171`) | `-50.836` (`0.0062`, `0.7892`) | `-53.051` (`0.0270`, `0.9194`) |
| `eq_rand20` | `LA_DEDUP_12` | semitic (20/20) | `+3.887±1.483` | `-46.928` (`0.0022`, **`0.0729`**) | `-50.815` (`0.0112`, `0.6647`) | `-52.744` (`0.0280`, `0.8575`) |

### 2.2 `R2_accounting_fair` Across Cap Modes

| Cap Mode | Dataset | Winner (or Wins/20) | $\Delta\text{LL}$ | Sem LL (`p_perm`, `p_concept`) | Grk LL (`p_perm`, `p_concept`) | Sum LL (`p_perm`, `p_concept`) |
|---|---|---|---:|---:|---:|---:|
| `cap=40` | **LB_ANCHORS** | **greek** | `+5.179` | `-28.259` (`0.1570`, `0.7889`) | **`-22.060`** (`0.0002`, `0.0139`) | `-27.239` (`0.0850`, `0.1750`) |
| `cap=0` | **LB_ANCHORS** | **greek** | `+5.454` | `-28.259` (`0.1570`, `0.7889`) | **`-21.785`** (`0.0002`, `0.0014`) | `-27.239` (`0.0850`, `0.1750`) |
| `eq_top` | **LB_ANCHORS** | **greek** | `+5.323` | `-28.774` (`0.2038`, `0.8653`) | **`-21.780`** (`0.0002`, `0.0653`) | `-27.103` (`0.0824`, `0.1611`) |
| `eq_rand20` | **LB_ANCHORS** | **greek (20/20)** | `+4.046±1.492` | `-28.290` (`0.1747`, `0.7186`) | **`-23.202`** (`0.0117`, `0.1338`) | `-27.248` (`0.0911`, `0.1715`) |
| `cap=40` | **LB_ANCHORS_EXT9** | **greek** | `+7.448` | `-41.702` (`0.1030`, `0.3535`) | **`-34.254`** (`0.0002`, `0.0001`) | `-41.734` (`0.2068`, `0.2475`) |
| `cap=0` | **LB_ANCHORS_EXT9** | **greek** | `+7.381` | `-41.702` (`0.1030`, `0.3535`) | **`-34.321`** (`0.0002`, `0.0001`) | `-41.734` (`0.2068`, `0.2475`) |
| `eq_top` | **LB_ANCHORS_EXT9** | **greek** | `+7.397` | `-41.616` (`0.1152`, `0.3006`) | **`-34.201`** (`0.0002`, `0.0150`) | `-41.598` (`0.2022`, `0.2292`) |
| `eq_rand20` | **LB_ANCHORS_EXT9** | **greek (20/20)** | `+5.646±1.416` | `-41.885` (`0.1373`, `0.3755`) | **`-35.913`** (`0.0075`, `0.0640`) | `-41.743` (`0.2215`, `0.2481`) |
| `cap=40` | `LA_DEDUP_7` | semitic | `+2.767` | `-25.103` (`0.0002`, `0.0175`) | `-29.426` (`0.0452`, `0.6524`) | `-27.869` (`0.0012`, `0.3564`) |
| `cap=0` | `LA_DEDUP_7` | semitic | `+2.767` | `-25.103` (`0.0002`, `0.0175`) | `-29.034` (`0.0058`, `0.5357`) | `-27.869` (`0.0012`, `0.3564`) |
| `eq_top` | `LA_DEDUP_7` | semitic | `+2.883` | `-25.761` (`0.0002`, **`0.1571`**) | `-29.975` (`0.0590`, `0.8460`) | `-28.644` (`0.0040`, `0.7159`) |
| `eq_rand20` | `LA_DEDUP_7` | semitic (20/20) | `+2.107±0.839` | `-25.779` (`0.0019`, **`0.1442`**) | `-29.385` (`0.0391`, `0.5379`) | `-27.885` (`0.0026`, `0.3804`) |
| `cap=40` | `LA_DEDUP_9` | semitic | `+3.264` | `-34.231` (`0.0002`, `0.0064`) | `-37.678` (`0.0094`, `0.5503`) | `-37.495` (`0.0032`, `0.3966`) |
| `cap=0` | `LA_DEDUP_9` | semitic | `+3.264` | `-34.231` (`0.0002`, `0.0064`) | `-37.650` (`0.0018`, `0.6725`) | `-37.495` (`0.0032`, `0.3966`) |
| `eq_top` | `LA_DEDUP_9` | semitic | `+2.918` | `-35.215` (`0.0002`, **`0.1341`**) | `-38.323` (`0.0126`, `0.8614`) | `-38.133` (`0.0066`, `0.6752`) |
| `eq_rand20` | `LA_DEDUP_9` | semitic (20/20) | `+2.394±0.784` | `-34.983` (`0.0019`, **`0.1194`**) | `-37.964` (`0.0130`, `0.5402`) | `-37.484` (`0.0049`, `0.4083`) |
| `cap=40` | `LA_DEDUP_12` | semitic | `+3.784` | `-46.454` (`0.0002`, `0.0027`) | `-50.238` (`0.0066`, `0.5539`) | `-51.316` (`0.0098`, `0.7417`) |
| `cap=0` | `LA_DEDUP_12` | semitic | `+3.718` | `-46.454` (`0.0002`, `0.0027`) | `-50.172` (`0.0022`, `0.6337`) | `-51.316` (`0.0098`, `0.7417`) |
| `eq_top` | `LA_DEDUP_12` | semitic | `+3.573` | `-47.461` (`0.0002`, **`0.0570`**) | `-51.033` (`0.0078`, `0.8673`) | `-51.824` (`0.0150`, `0.8786`) |
| `eq_rand20` | `LA_DEDUP_12` | semitic (20/20) | `+3.148±0.891` | `-47.273` (`0.0018`, **`0.1111`**) | `-50.546` (`0.0089`, `0.5107`) | `-51.289` (`0.0144`, `0.7266`) |

---

## Experiment 3: Strict Pre-Linguistic Anchor Hygiene & Wanderwort Stratification (Test J, `n_perm=5000`)

- **`CLEAN_STRICT_7`**: `KU-RO, KI-RO, SU-PU, PA-TA-QE, DA-RO-PA, KU-NI-SU, KA-DI` (drops non-standalone `A-KA-NU`, tablet-header `KA-PA`, duplicate `PO-TO-KU-RO`)
- **`CLEAN_STRICT_10_PA3`**: `CLEAN_STRICT_7` + `QA-PA₃, KA-RO-PA₃, SU-PA₃-RA`
- **`NON_WANDERWORT_4`**: `KU-RO, KI-RO, PA-TA-QE, DA-RO-PA` (drops East Mediterranean trade loans `KU-NI-SU`, `SU-PU`, `KA-DI`)
- **`NON_WANDERWORT_7_PA3`**: `NON_WANDERWORT_4` + `QA-PA₃, KA-RO-PA₃, SU-PA₃-RA`

| Regex | Mode | Tier | Winner | $\Delta\text{LL}$ | Sem LL (`p_perm`, `p_concept`) | Grk LL (`p_perm`, `p_concept`) | Sum LL (`p_perm`, `p_concept`) |
|---|---|---|---|---:|---:|---:|---:|
| `R0_kaphtor` | `cap=40` | **LB_ANCHORS** | **greek** | `+3.876` | `-28.260` (`0.1608`, `0.7750`) | **`-21.988`** (`0.0002`, `0.0139`) | `-25.864` (`0.0560`, `0.0139`) |
| `R0_kaphtor` | `cap=40` | `CLEAN_STRICT_7` | semitic | `+3.173` | `-26.620` (`0.0002`, `0.0036`) | `-29.793` (`0.0090`, `0.8583`) | `-30.701` (`0.0054`, `0.5155`) |
| `R0_kaphtor` | `cap=40` | `CLEAN_STRICT_10_PA3` | semitic | `+3.511` | `-38.843` (`0.0002`, `0.0007`) | `-42.354` (`0.0060`, `0.8085`) | `-44.522` (`0.0268`, `0.7920`) |
| `R0_kaphtor` | `cap=40` | `NON_WANDERWORT_4` | semitic | **`+0.313`** | `-15.935` (`0.0060`, **`0.0833`**) | `-16.248` (`0.0066`, `0.7500`) | `-18.323` (`0.0736`, `0.5833`) |
| `R0_kaphtor` | `cap=40` | `NON_WANDERWORT_7_PA3` | semitic | **`+0.651`** | `-28.158` (`0.0032`, `0.0119`) | `-28.809` (`0.0052`, `0.7214`) | `-32.145` (`0.1470`, `0.8500`) |
| `R0_kaphtor` | `eq_top` | **LB_ANCHORS** | **greek** | `+4.680` | `-29.531` (`0.5177`, `0.9542`) | **`-21.048`** (`0.0002`, `0.0236`) | `-25.727` (`0.0556`, `0.0069`) |
| `R0_kaphtor` | `eq_top` | `CLEAN_STRICT_7` | semitic | `+3.156` | `-26.524` (`0.0004`, `0.0202`) | `-29.680` (`0.0056`, `0.7869`) | `-31.339` (`0.0140`, `0.6679`) |
| `R0_kaphtor` | `eq_top` | `CLEAN_STRICT_10_PA3` | semitic | `+3.621` | `-38.770` (`0.0002`, `0.0035`) | `-42.390` (`0.0038`, `0.8324`) | `-45.030` (`0.0402`, `0.8703`) |
| `R0_kaphtor` | `eq_top` | `NON_WANDERWORT_4` | **greek** | **`+0.364`** | `-16.464` (`0.0236`, **`0.2083`**) | **`-16.100`** (`0.0018`, `0.6667`) | `-18.187` (`0.0630`, `0.5833`) |
| `R0_kaphtor` | `eq_top` | `NON_WANDERWORT_7_PA3` | semitic | **`+0.101`** | `-28.710` (`0.0104`, **`0.0571`**) | `-28.810` (`0.0018`, `0.8095`) | `-31.878` (`0.1156`, `0.8357`) |
| `R1_strict` | `cap=40` | `CLEAN_STRICT_7` | semitic | `+3.030` | `-26.767` (`0.0002`, `0.0048`) | `-29.797` (`0.0092`, `0.8417`) | `-30.701` (`0.0054`, `0.5155`) |
| `R1_strict` | `cap=40` | `CLEAN_STRICT_10_PA3` | semitic | `+3.368` | `-38.990` (`0.0002`, `0.0018`) | `-42.357` (`0.0060`, `0.7560`) | `-44.522` (`0.0268`, `0.7920`) |
| `R1_strict` | `cap=40` | `NON_WANDERWORT_4` | semitic | **`+0.170`** | `-16.082` (`0.0050`, **`0.0833`**) | `-16.252` (`0.0060`, `0.7083`) | `-18.323` (`0.0736`, `0.5833`) |
| `R1_strict` | `cap=40` | `NON_WANDERWORT_7_PA3` | semitic | **`+0.507`** | `-28.305` (`0.0030`, `0.0119`) | `-28.812` (`0.0060`, `0.6476`) | `-32.145` (`0.1470`, `0.8500`) |
| `R1_strict` | `eq_top` | `CLEAN_STRICT_7` | semitic | `+3.256` | `-26.424` (`0.0002`, `0.0452`) | `-29.680` (`0.0056`, `0.7869`) | `-31.339` (`0.0140`, `0.6679`) |
| `R1_strict` | `eq_top` | `CLEAN_STRICT_10_PA3` | semitic | `+3.721` | `-38.669` (`0.0002`, `0.0140`) | `-42.390` (`0.0038`, `0.8324`) | `-45.030` (`0.0402`, `0.8703`) |
| `R1_strict` | `eq_top` | `NON_WANDERWORT_4` | **greek** | **`+0.264`** | `-16.364` (`0.0096`, **`0.4583`**) | **`-16.100`** (`0.0018`, `0.6667`) | `-18.187` (`0.0630`, `0.5833`) |
| `R1_strict` | `eq_top` | `NON_WANDERWORT_7_PA3` | semitic | **`+0.201`** | `-28.610` (`0.0046`, **`0.1357`**) | `-28.810` (`0.0018`, `0.8095`) | `-31.878` (`0.1156`, `0.8357`) |
| `R2_accounting_fair` | `cap=40` | **LB_ANCHORS** | **greek** | **`+5.179`** | `-28.259` (`0.1570`, `0.7889`) | **`-22.060`** (`0.0002`, `0.0139`) | `-27.239` (`0.0850`, `0.1750`) |
| `R2_accounting_fair` | `cap=40` | `CLEAN_STRICT_7` | semitic | `+2.505` | `-26.969` (`0.0002`, `0.0060`) | `-29.726` (`0.0082`, `0.8262`) | `-29.474` (`0.0006`, `0.3000`) |
| `R2_accounting_fair` | `cap=40` | `CLEAN_STRICT_10_PA3` | semitic | `+3.095` | `-39.192` (`0.0002`, `0.0011`) | `-42.286` (`0.0056`, `0.7451`) | `-43.295` (`0.0120`, `0.6713`) |
| `R2_accounting_fair` | `cap=40` | `NON_WANDERWORT_4` | **greek** | **`+0.103`** | `-16.284` (`0.0084`, **`0.1250`**) | **`-16.181`** (`0.0054`, `0.7083`) | `-17.096` (`0.0186`, `0.6250`) |
| `R2_accounting_fair` | `cap=40` | `NON_WANDERWORT_7_PA3` | semitic | **`+0.234`** | `-28.507` (`0.0034`, `0.0191`) | `-28.741` (`0.0050`, `0.6500`) | `-30.918` (`0.0724`, `0.8595`) |
| `R2_accounting_fair` | `eq_top` | **LB_ANCHORS** | **greek** | **`+5.323`** | `-28.774` (`0.2038`, `0.8653`) | **`-21.780`** (`0.0002`, `0.0653`) | `-27.103` (`0.0824`, `0.1611`) |
| `R2_accounting_fair` | `eq_top` | **LB_ANCHORS_EXT9** | **greek** | **`+7.397`** | `-41.616` (`0.1152`, `0.3006`) | **`-34.201`** (`0.0002`, `0.0150`) | `-41.598` (`0.2022`, `0.2292`) |
| `R2_accounting_fair` | `eq_top` | `CLEAN_STRICT_7` | semitic | `+2.662` | `-27.216` (`0.0002`, **`0.0655`**) | `-29.877` (`0.0074`, `0.8893`) | `-30.112` (`0.0048`, `0.5441`) |
| `R2_accounting_fair` | `eq_top` | `CLEAN_STRICT_10_PA3` | semitic | `+3.126` | `-39.462` (`0.0002`, `0.0119`) | `-42.588` (`0.0056`, `0.8876`) | `-43.803` (`0.0186`, `0.8197`) |
| `R2_accounting_fair` | `eq_top` | `NON_WANDERWORT_4` | **greek** | **`+0.663`** | `-17.156` (`0.0232`, **`0.5833`**) | **`-16.297`** (`0.0032`, `0.7917`) | `-16.960` (`0.0160`, `0.6250`) |
| `R2_accounting_fair` | `eq_top` | `NON_WANDERWORT_7_PA3` | **greek** | **`+0.394`** | `-29.402` (`0.0102`, **`0.1286`**) | **`-29.008`** (`0.0030`, `0.8476`) | `-30.651` (`0.0492`, `0.8286`) |

---

## Experiment 4: Trade-Loan Contamination Negative Control on Real Linear B Greek (`cap=40`, `n_perm=5000`)

Starting from real Mycenaean Linear B Greek (`TO-SO, O-PE-RO, TI-RI-PO, A-PI-PO-RE-WE, PA-KA-NA, SI-TO`):
- **`LB_PLUS_2_LOANS`**: replaces `A-PI-PO-RE-WE -> (KA-DI, JAR)` and `SI-TO -> (KU-NI-SU, WHEAT)`.
- **`LB_PLUS_3_LOANS_JAR`** / **`LB_PLUS_3_LOANS_BOWL`**: also replaces `TI-RI-PO -> (SU-PU, JAR)` or `(SU-PU, BOWL)`.

| Regex | Dataset | Winner | $\Delta\text{LL}$ | Semitic LL ($Z, p_{\text{perm}}, p_{\text{concept}}$) | Greek LL ($Z, p_{\text{perm}}, p_{\text{concept}}$) | Sumerian LL ($Z, p_{\text{perm}}, p_{\text{concept}}$) |
|---|---|---|---:|---:|---:|---:|
| `R0_kaphtor` | `LB_ANCHORS_CLEAN` | **greek** | `+3.876` | `-28.260` (`+0.98`, `0.1608`, `0.7750`) | **`-21.988`** (`+5.07`, `0.0002`, `0.0139`) | `-25.864` (`+1.76`, `0.0560`, `0.0139`) |
| `R0_kaphtor` | `LB_PLUS_2_LOANS` | **greek** | `+2.679` | `-27.497` (`+1.44`, `0.0860`, `0.4569`) | **`-22.822`** (`+5.07`, `0.0002`, `0.0125`) | `-25.502` (`+2.14`, `0.0256`, `0.0681`) |
| `R0_kaphtor` | `LB_PLUS_3_LOANS_JAR` | **sumerian** (FALSE!) | `+0.562` | `-24.934` (`+2.97`, **`0.0018`**, `0.1083`) | `-24.939` (`+2.66`, `0.0026`, `0.1722`) | **`-24.372`** (`+2.91`, `0.0052`, `0.0639`) |
| `R0_kaphtor` | `LB_PLUS_3_LOANS_BOWL` | **sumerian** (FALSE!) | `+0.262` | `-25.298` (`+2.73`, **`0.0046`**, `0.1917`) | `-24.880` (`+2.80`, `0.0020`, `0.1319`) | **`-24.618`** (`+2.63`, `0.0062`, `0.0708`) |
| `R2_accounting_fair` | `LB_ANCHORS_CLEAN` | **greek** | `+5.179` | `-28.259` (`+0.99`, `0.1570`, `0.7889`) | **`-22.060`** (`+5.05`, `0.0002`, `0.0139`) | `-27.239` (`+1.46`, `0.0850`, `0.1750`) |
| `R2_accounting_fair` | `LB_PLUS_2_LOANS` | **greek** | `+3.983` | `-27.496` (`+1.44`, `0.0860`, `0.3972`) | **`-22.894`** (`+5.06`, `0.0002`, `0.0111`) | `-26.877` (`+1.87`, `0.0416`, `0.1333`) |
| `R2_accounting_fair` | `LB_PLUS_3_LOANS_JAR` | **semitic** (FALSE!) | `+0.078` | **`-24.933`** (`+2.99`, **`0.0012`**, `0.0861`) | `-25.011` (`+2.66`, `0.0028`, `0.1694`) | `-25.747` (`+2.64`, `0.0062`, `0.1667`) |
| `R2_accounting_fair` | `LB_PLUS_3_LOANS_BOWL` | greek | `+0.345` | `-25.298` (`+2.73`, **`0.0046`**, `0.1569`) | `-24.952` (`+2.80`, `0.0018`, `0.1250`) | `-25.994` (`+2.31`, `0.0120`, `0.1708`) |

**Falsification Takeaway:** Embedding 3 East Mediterranean trade loans (`KA-DI`, `KU-NI-SU`, `SU-PU`) into real Indo-European Linear B Greek is sufficient to **flip the winner away from Greek** (to Sumerian under `R0`, to **Semitic** under `R2`) and generate a **falsely significant Semitic permutation p-value (`p_perm = 0.0012–0.0046`)**. Test J cannot separate genetic Semitic affiliation from Bronze Age lexical borrowing.

---

## Experiment 5: Test D Hand-Curated Synsets Audit (`anchors_d.py`, `n_perm=5000`, `seed=20261122`)

### 5.1 Audit of `SYNSETS["DEFICIT"]["semitic"][0]`
- **Kaphtor verbatim:** `("kilu", ("k","i","l","u"), "Aram. klʾ 'withhold', Akk. kalû 'withhold deliveries'")` → forward-renders to `Ki-Ru`, yielding **`cv_distance(KI-RO, Ki-Ru) = 0.175`**.
- **Attested Akkadian fix (`D1`):** `("kalu", ("k","a","l","u"), "Akk. kalû 'withhold'")` → forward-renders to `Ka-Ru`, doubling the distance to **`cv_distance(KI-RO, Ka-Ru) = 0.350`** (`-0.646` LL).

### 5.2 Ablation Matrix (Linear B Control vs Linear A Target)

| Ablation | Target | $n$ | Winner (LL / Z) | $\Delta\text{LL}$ | $\Delta Z$ | Semitic LL ($Z, p$) | Greek LL ($Z, p$) | Anatolian LL ($Z, p$) | Hurrian LL ($Z, p$) |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `D0` / `D1` | **Linear B (Control)** | 6 | **greek / greek** | **`+13.155`** | **`+4.70`** | `-28.60` (`+1.28`, `0.1108`) | **`-11.32`** (`+7.96`, `0.0002`) | `-24.48` (`+3.27`, `0.0016`) | `-28.09` (`+1.42`, `0.0956`) |
| `D0_verbatim` | Linear A (strict 8) | 8 | semitic / semitic | `+13.585` | `+4.46` | `-19.07` (`+7.50`, `0.0002`) | `-34.29` (`+1.33`, `0.1018`) | `-35.23` (`+1.11`, `0.1284`) | `-32.66` (`+3.04`, `0.0022`) |
| `D1_fix_kilu_to_kalu` | Linear A (strict 8) | 8 | semitic / semitic | `+12.939` | `+4.43` | `-19.72` (`+7.47`, `0.0002`) | `-34.29` (`+1.33`, `0.1018`) | `-35.23` (`+1.11`, `0.1284`) | `-32.66` (`+3.04`, `0.0022`) |
| `D2_drop_akanu_para` | Linear A (clean 6) | 6 | semitic / semitic | `+9.360` | `+4.17` | `-14.80` (`+7.17`, `0.0002`) | `-26.19` (`+0.92`, `0.1768`) | `-26.30` (`+1.67`, `0.0544`) | `-24.16` (`+3.00`, `0.0032`) |
| `D3_non_wanderwort` | Linear A (non-loan 3) | 3 | semitic / semitic | **`+2.962`** | **`+1.72`** | `-9.05` (`+4.24`, `0.0018`) | `-12.97` (`+0.56`, `0.2763`) | `-12.99` (`+1.71`, `0.0500`) | `-12.01` (`+2.52`, `0.0110`) |
| `D4_clean_combined_6` | Linear A (D1+D2, 6) | 6 | semitic / semitic | `+8.714` | `+4.12` | `-15.45` (`+7.12`, `0.0002`) | `-26.19` (`+0.92`, `0.1768`) | `-26.30` (`+1.67`, `0.0544`) | `-24.16` (`+3.00`, `0.0032`) |
| `D4_clean_combined_3` | Linear A (D1+D3, 3) | 3 | semitic / semitic | **`+2.317`** | **`+1.44`** | `-9.70` (`+3.96`, `0.0018`) | `-12.97` (`+0.56`, `0.2763`) | `-12.99` (`+1.71`, `0.0500`) | `-12.01` (`+2.52`, `0.0110`) |

**Test D Takeaway:** While `D1_fix_kilu_to_kalu` alone only removes `-0.646` LL (leaving `+12.939` when all 8 hand-curated anchors including trade loans are kept), **75% of Test D's margin (`+13.585 -> +2.962`) comes from non-standalone/header anchors (`A-KA-NU`, `PA-RA`) and the 3 East Mediterranean trade loans (`SU-PU`, `KA-DI`, `KU-NI-SU`)**. On the clean non-wanderwort core (`D4_clean_combined_3`), Test D drops to $\Delta\text{LL}=+2.317, \Delta Z=+1.44, p_{\text{perm}}=0.0018$—**failing Kaphtor's own Test D calibration gate ($\Delta\text{LL} \ge 5.0, \Delta Z \ge 2.0, p \le 0.001$)**.
