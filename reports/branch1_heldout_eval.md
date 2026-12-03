# Branch 1B — Pre-Registered Held-Out Evaluation Report

## Cryptographic Seals & Split Integrity
- **Evaluated (UTC):** `2026-12-03T08:16:08Z`
- **Freeze Git Commit SHA:** `2a5d03aca455f3d491b863c2dff3b25986b50124`
- **`FROZEN_HYPOTHESES.json` SHA-256:** `4ada8e72ef5d71da9f69d85374d112beaa24e9c7b75640ca047095916aa742be` (VERIFIED)
- **`branch1_splits.json` SHA-256:** `73a84675ec069c06a3f303d8110a571897b687f8a5e3dd57432a6bbdf34597e5` (VERIFIED)
- **Held-out split (`stratified_70_30`):** `500` physical objects / `560` faces / `138` SigLA word-bearing faces / `70` `lineara` word-bearing faces (**0** overlap with discovery).
- **Token counts:** Def A (Strict Edge-Intact SigLA) = `216` tokens (`183` types, `70` objects); Def B (Standard Navarre SigLA) = `248` tokens (`209` types, `75` objects); `lineara` cross-layer = `80` tokens.
- **Parameters:** `k = 5`, `n_perm = 100,000`, `seed = 20261203`. Full Win: `p_bonf < 0.001` (`raw < 0.0002`); Partial Win `p1`: `p_bonf < 0.01` (`raw < 0.002`).

## Definition A — Strict Edge-Intact SigLA (Primary)

| ID | Hypothesis | Hits/Rule (Rate vs Base) | Fisher 1-s (Bonf) | Fisher 2-s (Bonf) | Tok-Perm (Bonf) | Obj-Perm (Bonf) | Type-Fisher (Bonf) | Min Floor | Drop-Top (`word`, Fisher / Obj-Perm / Type Bonf) |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| `H1` | `final:-SE -> site_ZA` | 1/7 (0.14 vs 0.06) | `0.35652` (`1.00000`) | `0.35652` (`1.00000`) | `0.35277` (`1.00000`) | `0.35135` (`1.00000`) | `0.36143` (`1.00000`) | `4.35e-10` | `A-SE` (2): `1.00000` / `1.00000` / `1.00000` |
| `H2` | `final:-KA -> supp_roundel` | 1/5 (0.20 vs 0.03) | `0.15320` (`0.76601`) | `0.15320` (`0.76601`) | `0.14975` (`0.74874`) | `0.30360` (`1.00000`) | `0.14558` (`0.72789`) | `5.62e-09` | `A-SI-JA-KA` (2): `0.47694` / `1.00000` / `0.55798` |
| `H3` | `init:DA- -> site_HT` | 6/7 (0.86 vs 0.79) | `0.55231` (`1.00000`) | `1.00000` (`1.00000`) | `0.55309` (`1.00000`) | `0.27853` (`1.00000`) | `0.46592` (`1.00000`) | `0.18986` | `DA-MI-NU` (1): `1.00000` / `1.00000` / `1.00000` |
| `H4` | `final:-SI -> site_KH` | 0/2 (0.00 vs 0.04) | `1.00000` (`1.00000`) | `1.00000` (`1.00000`) | `1.00000` (`1.00000`) | `1.00000` (`1.00000`) | `1.00000` (`1.00000`) | `0.00155` | `U-MI-NA-SI` (2): `1.00000` / `1.00000` / `1.00000` |
| `H5` | `init:I- -> site_ZA` | 0/13 (0.00 vs 0.06) | `1.00000` (`1.00000`) | `1.00000` (`1.00000`) | `1.00000` (`1.00000`) | `1.00000` (`1.00000`) | `1.00000` (`1.00000`) | `4.04e-21` | `I-RA2` (3): `1.00000` / `1.00000` / `1.00000` |

## Definition B — Standard Navarre-AI SigLA (Baseline)

| ID | Hypothesis | Hits/Rule (Rate vs Base) | Fisher 1-s (Bonf) | Fisher 2-s (Bonf) | Tok-Perm (Bonf) | Obj-Perm (Bonf) | Type-Fisher (Bonf) | Min Floor | Drop-Top (`word`, Fisher / Obj-Perm / Type Bonf) |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| `H1` | `final:-SE -> site_ZA` | 1/7 (0.14 vs 0.06) | `0.33762` (`1.00000`) | `0.33762` (`1.00000`) | `0.33299` (`1.00000`) | `0.33257` (`1.00000`) | `0.34378` (`1.00000`) | `3.27e-10` | `A-SE` (2): `1.00000` / `1.00000` / `1.00000` |
| `H2` | `final:-KA -> supp_roundel` | 1/5 (0.20 vs 0.03) | `0.13441` (`0.67205`) | `0.13441` (`0.67205`) | `0.13112` (`0.65559`) | `0.28479` (`1.00000`) | `0.12827` (`0.64134`) | `2.80e-09` | `A-SI-JA-KA` (2): `0.41645` / `1.00000` / `0.49029` |
| `H3` | `init:DA- -> site_HT` | 8/9 (0.89 vs 0.81) | `0.45244` (`1.00000`) | `1.00000` (`1.00000`) | `0.45347` (`1.00000`) | `0.25642` (`1.00000`) | `0.50726` (`1.00000`) | `0.13921` | `DA-RE` (2): `1.00000` / `1.00000` / `1.00000` |
| `H4` | `final:-SI -> site_KH` | 0/3 (0.00 vs 0.04) | `1.00000` (`1.00000`) | `1.00000` (`1.00000`) | `1.00000` (`1.00000`) | `1.00000` (`1.00000`) | `1.00000` (`1.00000`) | `4.78e-05` | `U-MI-NA-SI` (2): `1.00000` / `1.00000` / `1.00000` |
| `H5` | `init:I- -> site_ZA` | 0/14 (0.00 vs 0.06) | `1.00000` (`1.00000`) | `1.00000` (`1.00000`) | `1.00000` (`1.00000`) | `1.00000` (`1.00000`) | `1.00000` (`1.00000`) | `3.81e-23` | `I-RA2` (3): `1.00000` / `1.00000` / `1.00000` |

## Cross-Layer Reference — `lineara` Held-Out Faces (`70` word-bearing faces)

| ID | Hypothesis | Hits/Rule (Rate vs Base) | Fisher 1-s | Fisher 2-s |
|---|---|---|---:|---:|
| `H1` | `final:-SE -> site_ZA` | 2/3 (0.67 vs 0.07) | `0.01375` | `0.01375` |
| `H2` | `final:-KA -> supp_roundel` | 0/2 (0.00 vs 0.17) | `1.00000` | `1.00000` |
| `H3` | `init:DA- -> site_HT` | 1/1 (1.00 vs 0.29) | `0.28750` | `0.28750` |
| `H4` | `final:-SI -> site_KH` | 0/1 (0.00 vs 0.16) | `1.00000` | `1.00000` |
| `H5` | `init:I- -> site_ZA` | 0/3 (0.00 vs 0.07) | `1.00000` | `1.00000` |

## Physical Edge & Witness Audit (All Hypotheses with Raw `p < 0.01`)

_No hypothesis achieved raw `p < 0.01` under either Definition A or Definition B._
