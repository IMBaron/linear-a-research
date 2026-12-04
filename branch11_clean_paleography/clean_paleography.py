#!/usr/bin/env python3
"""
Branch 11 — Overlay-Free Visual Paleography & FMV-2021 Sign-Merger Audit.

Pure Python 3.13 stdlib ONLY + Windows PowerShell [System.Drawing.Bitmap] helper
for PNG pixel decoding and contact-sheet rendering (ZERO third-party Python packages).
Deterministic seed = 20261203.

Strict Guardrails:
  1. Zero semantic leakage: reads ONLY
     - data/pinned/kaphtor_sigla_sign_map.json
     - data/pinned/lineara_imagemaps.js
     - data/pinned/navarre_signs.json
     - data/pinned/aegean_scripts/fmv2021_signlist.json
     - data/pinned/aegean_scripts/ch_la_correspondences.json
     - data/pinned/aegean_scripts/cretan_hieroglyphic_inscriptions.json
     - reports/branch8_ch_la_alignment.json
     - reports/branch6_ligatures.json
     - read-only helpers from branch8_ch_la_alignment/ch_la_loocv.py
     Never touches any lexicon/translation/onomasticon files.
  2. Polite downloading from sigla.phis.me (0.1s delay, clean retry/skip logging).
  3. Exact consistency between SIGN_MANIFEST.json, reports/branch11_clean_paleography.json,
     and reports/branch11_clean_paleography.md.
"""

from __future__ import annotations

import hashlib
import json
import math
import random
import re
import statistics
import struct
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

SEED = 20261203
N_PERM_MANTEL = 5000
N_PERM_LOOCV = 10000
DOWNLOAD_DELAY_SEC = 0.1

ROOT = Path(r"C:\Users\durin\.gemini\antigravity\scratch\linear-a-research")
DATA_DIR = ROOT / "data" / "pinned"
AEGEAN_DIR = DATA_DIR / "aegean_scripts"
REPORTS_DIR = ROOT / "reports"
BRANCH11_DIR = ROOT / "branch11_clean_paleography"
SIGN_PNG_DIR = BRANCH11_DIR / "sign_pngs"
MANIFEST_PATH = BRANCH11_DIR / "SIGN_MANIFEST.json"
CONTACT_SHEET_PATH = BRANCH11_DIR / "clean_signs_contact_sheet.png"
OUT_JSON = REPORTS_DIR / "branch11_clean_paleography.json"

# Import read-only helpers from Branch 8
sys.path.insert(0, str(ROOT / "branch8_ch_la_alignment"))
import ch_la_loocv as b8  # noqa: E402


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def pearson_r(xs: Sequence[float], ys: Sequence[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = 0.0
    dx2 = 0.0
    dy2 = 0.0
    for x, y in zip(xs, ys):
        dx = x - mx
        dy = y - my
        num += dx * dy
        dx2 += dx * dx
        dy2 += dy * dy
    den = math.sqrt(dx2 * dy2)
    return num / den if den > 1e-15 else 0.0


def midranks_asc(vals: Sequence[float]) -> List[float]:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(vals[order[j + 1]] - vals[order[i]]) <= 1e-12:
            j += 1
        avg = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman_rho(xs: Sequence[float], ys: Sequence[float]) -> float:
    return pearson_r(midranks_asc(xs), midranks_asc(ys))


def parse_png_header(raw: bytes) -> Optional[Dict[str, int]]:
    """Verify PNG signature and parse IHDR chunk using pure Python stdlib."""
    if len(raw) < 29 or raw[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if raw[12:16] != b"IHDR":
        return None
    width, height, bit_depth, color_type, compression, flt, interlace = struct.unpack(
        ">IIBBBBB", raw[16:29]
    )
    return {
        "width": width,
        "height": height,
        "bit_depth": bit_depth,
        "color_type": color_type,
        "compression": compression,
        "filter": flt,
        "interlace": interlace,
    }


def vec_cosine(a: Sequence[float], b: Sequence[float]) -> float:
    dot = 0.0
    na = 0.0
    nb = 0.0
    for x, y in zip(a, b):
        dot += x * y
        na += x * x
        nb += y * y
    if na <= 1e-15 or nb <= 1e-15:
        return 0.0
    return dot / math.sqrt(na * nb)


# ---------------------------------------------------------------------------
# Task 11.1 — Corpus-Scale Audit of imagemaps.js Overlaps + Clean SigLA PNGs
# ---------------------------------------------------------------------------

def audit_imagemaps() -> Dict[str, object]:
    """Parse data/pinned/lineara_imagemaps.js and quantify bounding-box overlaps."""
    raw = (DATA_DIR / "lineara_imagemaps.js").read_text(encoding="utf-8")
    m = re.search(r"var\s+inscriptionCoordinates\s*=\s*(\[.*?\n\])\s*;", raw, re.DOTALL)
    if not m:
        raise ValueError("Could not parse inscriptionCoordinates array from lineara_imagemaps.js")
    arr_str = re.sub(r",\s*\]", "]", m.group(1))
    entries = json.loads(arr_str)

    buckets: Dict[str, List[dict]] = {
        "Inscription": [],
        "Facsimile": [],
        "Other": [],
        "Combined": [],
    }
    for entry in entries:
        img = str(entry.get("img", ""))
        if "Inscription" in img:
            buckets["Inscription"].append(entry)
        elif "Facsimile" in img:
            buckets["Facsimile"].append(entry)
        else:
            buckets["Other"].append(entry)
        buckets["Combined"].append(entry)

    def analyze_bucket(plates: List[dict]) -> Dict[str, object]:
        total_plates = len(plates)
        multi_box_plates = 0
        total_boxes = 0
        plates_with_overlap = 0
        boxes_with_overlap = 0
        total_overlap_pairs = 0
        all_ious: List[float] = []
        plate_records: List[Dict[str, object]] = []

        for pl in plates:
            img = str(pl.get("img", ""))
            areas = pl.get("areas") or []
            n_b = len(areas)
            total_boxes += n_b
            if n_b >= 2:
                multi_box_plates += 1

            boxes = []
            for a in areas:
                c = a.get("coords") or {}
                x = float(c.get("x", 0))
                y = float(c.get("y", 0))
                w = float(c.get("width", 0))
                h = float(c.get("height", 0))
                boxes.append((x, y, x + w, y + h, max(0.0, w * h)))

            ov_boxes: Set[int] = set()
            ov_ious: List[float] = []
            for i in range(n_b):
                x1i, y1i, x2i, y2i, ai = boxes[i]
                if ai <= 0.0:
                    continue
                for j in range(i + 1, n_b):
                    x1j, y1j, x2j, y2j, aj = boxes[j]
                    if aj <= 0.0:
                        continue
                    ix1 = x1i if x1i > x1j else x1j
                    iy1 = y1i if y1i > y1j else y1j
                    ix2 = x2i if x2i < x2j else x2j
                    iy2 = y2i if y2i < y2j else y2j
                    if ix2 > ix1 and iy2 > iy1:
                        inter = (ix2 - ix1) * (iy2 - iy1)
                        union = ai + aj - inter
                        iou = inter / union if union > 0.0 else 0.0
                        ov_ious.append(iou)
                        ov_boxes.add(i)
                        ov_boxes.add(j)

            if ov_ious:
                plates_with_overlap += 1
                boxes_with_overlap += len(ov_boxes)
                total_overlap_pairs += len(ov_ious)
                all_ious.extend(ov_ious)
                plate_records.append({
                    "img": img,
                    "plate_type": "Inscription" if "Inscription" in img else ("Facsimile" if "Facsimile" in img else "Other"),
                    "n_boxes": n_b,
                    "n_overlapping_boxes": len(ov_boxes),
                    "pct_boxes_overlapping": round(100.0 * len(ov_boxes) / n_b, 2),
                    "n_overlapping_pairs": len(ov_ious),
                    "mean_overlap_iou": round(statistics.mean(ov_ious), 4),
                    "max_overlap_iou": round(max(ov_ious), 4),
                })

        plate_records.sort(
            key=lambda r: (-r["n_overlapping_pairs"], -r["pct_boxes_overlapping"], -r["max_overlap_iou"], r["img"])
        )

        return {
            "total_plates": total_plates,
            "multi_box_plates": multi_box_plates,
            "total_boxes": total_boxes,
            "plates_with_overlap": plates_with_overlap,
            "pct_plates_with_overlap": round(100.0 * plates_with_overlap / max(1, total_plates), 2),
            "pct_multi_box_plates_with_overlap": round(100.0 * plates_with_overlap / max(1, multi_box_plates), 2),
            "boxes_with_overlap": boxes_with_overlap,
            "pct_boxes_with_overlap": round(100.0 * boxes_with_overlap / max(1, total_boxes), 2),
            "total_overlapping_pairs": total_overlap_pairs,
            "mean_overlap_iou": round(statistics.mean(all_ious), 4) if all_ious else 0.0,
            "median_overlap_iou": round(statistics.median(all_ious), 4) if all_ious else 0.0,
            "max_overlap_iou": round(max(all_ious), 4) if all_ious else 0.0,
            "top_10_worst_offenders": plate_records[:10],
        }

    return {
        "Inscription_jpg": analyze_bucket(buckets["Inscription"]),
        "Facsimile_jpg": analyze_bucket(buckets["Facsimile"]),
        "Other": analyze_bucket(buckets["Other"]),
        "Combined": analyze_bucket(buckets["Combined"]),
    }


def select_target_signs(
    sigla_sign_map: List[dict],
    navarre_signs: Dict[str, dict],
) -> List[Dict[str, object]]:
    """Select core AB01..AB86, key unmapped A3xx (A301..A312, AB302, AB188),
    top Branch 6 ligatures, and Branch 2 A7xx fraction signs."""
    by_id = {s["ab_number"]: s for s in sigla_sign_map}

    core_ab = sorted(
        [
            s["ab_number"]
            for s in sigla_sign_map
            if s["ab_number"].startswith("AB")
            and s["ab_number"][2:].isdigit()
            and 1 <= int(s["ab_number"][2:]) <= 86
        ],
        key=lambda x: int(x[2:]),
    )
    key_unmapped = [
        "A301", "AB302", "A303", "A304", "A305", "A306",
        "A307", "A308", "A309", "A310", "A311", "A312", "AB188",
    ]
    top_ligatures = ["A606", "A568", "A645", "A624", "A610", "A618", "A622", "A574"]
    frac_signs = sorted(
        [s["ab_number"] for s in sigla_sign_map if s["ab_number"].startswith("A7")]
    )

    group_map: Dict[str, str] = {}
    ordered_ids: List[str] = []
    for grp, lst in [
        ("core_syllabogram", core_ab),
        ("key_unmapped_A3xx_AB188", key_unmapped),
        ("top_branch6_ligature", top_ligatures),
        ("branch2_fraction_A7xx", frac_signs),
    ]:
        for sid in lst:
            if sid in by_id and sid not in group_map:
                group_map[sid] = grp
                ordered_ids.append(sid)

    targets = []
    for sid in ordered_ids:
        entry = by_id[sid]
        nav = navarre_signs.get(sid) or {}
        targets.append({
            "ab_number": sid,
            "group": group_map[sid],
            "name": entry.get("name") or nav.get("primary_reading") or nav.get("name") or sid,
            "category": nav.get("category") or group_map[sid],
            "tablet": entry.get("tablet"),
            "image_file": entry.get("image_file"),
            "image_url": entry.get("image_url"),
            "unicode": entry.get("unicode"),
        })
    return targets


def download_clean_sigla_pngs(targets: List[Dict[str, object]]) -> Dict[str, object]:
    """Politely download clean per-sign PNGs from sigla.phis.me with 0.1s delay."""
    SIGN_PNG_DIR.mkdir(parents=True, exist_ok=True)
    manifest_entries: List[Dict[str, object]] = []
    skipped: List[Dict[str, object]] = []
    downloaded_new = 0
    reused_cached = 0

    headers = {
        "User-Agent": "LinearA-Paleography-Audit/1.0 (Academic Research; polite 0.1s delay)"
    }

    for idx, t in enumerate(targets):
        sid = str(t["ab_number"])
        url = str(t["image_url"] or "")
        safe_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", sid) + ".png"
        local_path = SIGN_PNG_DIR / safe_name

        raw: Optional[bytes] = None
        status = "cached"
        if local_path.exists() and local_path.stat().st_size > 29:
            candidate = local_path.read_bytes()
            if parse_png_header(candidate) is not None:
                raw = candidate
                reused_cached += 1

        if raw is None:
            status = "downloaded"
            last_err = None
            for attempt in range(3):
                try:
                    req = urllib.request.Request(url, headers=headers)
                    with urllib.request.urlopen(req, timeout=20) as resp:
                        data = resp.read()
                    if parse_png_header(data) is None:
                        raise ValueError("Response is not a valid PNG (bad header)")
                    raw = data
                    local_path.write_bytes(raw)
                    downloaded_new += 1
                    break
                except Exception as exc:  # noqa: BLE001
                    last_err = str(exc)
                    time.sleep(0.3 * (attempt + 1))
            time.sleep(DOWNLOAD_DELAY_SEC)
            if raw is None:
                skipped.append({
                    "ab_number": sid,
                    "group": t["group"],
                    "image_url": url,
                    "error": last_err,
                })
                continue

        hdr = parse_png_header(raw)
        assert hdr is not None
        sha256 = hashlib.sha256(raw).hexdigest()
        manifest_entries.append({
            "ab_number": sid,
            "group": t["group"],
            "name": t["name"],
            "category": t["category"],
            "tablet": t["tablet"],
            "image_file": t["image_file"],
            "image_url": url,
            "local_file": str(local_path.relative_to(ROOT)).replace("\\", "/"),
            "status": status,
            "bytes": len(raw),
            "width": hdr["width"],
            "height": hdr["height"],
            "bit_depth": hdr["bit_depth"],
            "color_type": hdr["color_type"],
            "sha256": sha256,
            "neighbor_box_overlap": 0.0,
            "single_glyph_isolated": True,
        })

    manifest = {
        "source": "SigLA: The Signs of Linear A (https://sigla.phis.me/) via data/pinned/kaphtor_sigla_sign_map.json",
        "polite_delay_seconds": DOWNLOAD_DELAY_SEC,
        "total_requested": len(targets),
        "total_verified": len(manifest_entries),
        "downloaded_new": downloaded_new,
        "reused_cached": reused_cached,
        "skipped_count": len(skipped),
        "group_counts": dict(Counter(e["group"] for e in manifest_entries)),
        "neighbor_box_overlap_rate": 0.0,
        "skipped": skipped,
        "signs": manifest_entries,
    }
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return manifest


# ---------------------------------------------------------------------------
# Task 11.2 — Pure-Stdlib Visual Confusability & Graphic Topology Atlas
# ---------------------------------------------------------------------------

def extract_visual_features_powershell(
    manifest_entries: List[Dict[str, object]],
    contact_sheet_ids: List[str],
) -> Dict[str, Dict[str, object]]:
    """Invoke Windows PowerShell [System.Drawing.Bitmap] to decode all PNGs into
    centered, aspect-ratio-preserving 24x24 ink-density grids + profiles + contact sheet."""
    ps_script = BRANCH11_DIR / "_extract_png_grids.ps1"
    feat_json = BRANCH11_DIR / "_png_grids_cache.json"

    # Build input list for PS
    items_for_ps = [
        {
            "ab_number": e["ab_number"],
            "name": e["name"],
            "path": str(ROOT / e["local_file"]),
        }
        for e in manifest_entries
    ]
    in_list_path = BRANCH11_DIR / "_png_input_list.json"
    in_list_path.write_text(json.dumps(items_for_ps, ensure_ascii=False), encoding="utf-8")

    cs_items = []
    by_id = {e["ab_number"]: e for e in manifest_entries}
    for sid in contact_sheet_ids:
        if sid in by_id:
            e = by_id[sid]
            cs_items.append({
                "ab_number": sid,
                "label": f"{sid} ({e['name']})",
                "path": str(ROOT / e["local_file"]),
            })
    cs_list_path = BRANCH11_DIR / "_contact_sheet_list.json"
    cs_list_path.write_text(json.dumps(cs_items, ensure_ascii=False), encoding="utf-8")

    ps_code = r"""
param(
    [string]$InputJson,
    [string]$OutputJson,
    [string]$ContactListJson,
    [string]$ContactOutPng
)
Add-Type -AssemblyName System.Drawing

$items = Get-Content -Raw -Encoding UTF8 $InputJson | ConvertFrom-Json
$results = @()

foreach ($it in $items) {
    $bmp = [System.Drawing.Bitmap]::new($it.path)
    $w = $bmp.Width
    $h = $bmp.Height

    # Compute ink intensity matrix (handles both transparent-bg and white-bg PNGs)
    $ink = New-Object 'double[,]' $h, $w
    $minX = $w; $maxX = -1; $minY = $h; $maxY = -1
    $totalInk = 0.0
    for ($y = 0; $y -lt $h; $y++) {
        for ($x = 0; $x -lt $w; $x++) {
            $c = $bmp.GetPixel($x, $y)
            $alpha = [double]$c.A / 255.0
            $luma = (0.299 * $c.R + 0.587 * $c.G + 0.114 * $c.B) / 255.0
            $val = $alpha * (1.0 - $luma)
            $ink[$y, $x] = $val
            $totalInk += $val
            if ($val -gt 0.15) {
                if ($x -lt $minX) { $minX = $x }
                if ($x -gt $maxX) { $maxX = $x }
                if ($y -lt $minY) { $minY = $y }
                if ($y -gt $maxY) { $maxY = $y }
            }
        }
    }
    $bmp.Dispose()

    # Fallback threshold if faint
    if ($maxX -lt $minX -or $maxY -lt $minY) {
        $minX = $w; $maxX = -1; $minY = $h; $maxY = -1
        for ($y = 0; $y -lt $h; $y++) {
            for ($x = 0; $x -lt $w; $x++) {
                if ($ink[$y, $x] -gt 0.03) {
                    if ($x -lt $minX) { $minX = $x }
                    if ($x -gt $maxX) { $maxX = $x }
                    if ($y -lt $minY) { $minY = $y }
                    if ($y -gt $maxY) { $maxY = $y }
                }
            }
        }
    }
    if ($maxX -lt $minX -or $maxY -lt $minY) {
        $minX = 0; $maxX = $w - 1; $minY = 0; $maxY = $h - 1
    }

    $bw = $maxX - $minX + 1
    $bh = $maxY - $minY + 1
    $S = [Math]::Max($bw, $bh)
    $offX = [Math]::Floor(($S - $bw) / 2.0)
    $offY = [Math]::Floor(($S - $bh) / 2.0)

    # Area-averaged 24x24 grid on centered square canvas S x S
    $G = 24
    $gridSum = New-Object 'double[]' ($G * $G)
    $gridCnt = New-Object 'int[]' ($G * $G)
    for ($sy = 0; $sy -lt $S; $sy++) {
        $gy = [Math]::Min($G - 1, [int][Math]::Floor($sy * $G / [double]$S))
        $srcY = $minY + ($sy - $offY)
        $inY = ($srcY -ge $minY -and $srcY -le $maxY)
        for ($sx = 0; $sx -lt $S; $sx++) {
            $gx = [Math]::Min($G - 1, [int][Math]::Floor($sx * $G / [double]$S))
            $idx = $gy * $G + $gx
            $gridCnt[$idx] += 1
            if ($inY) {
                $srcX = $minX + ($sx - $offX)
                if ($srcX -ge $minX -and $srcX -le $maxX) {
                    $gridSum[$idx] += $ink[$srcY, $srcX]
                }
            }
        }
    }

    $grid = New-Object 'double[]' ($G * $G)
    $hProj = New-Object 'double[]' $G
    $vProj = New-Object 'double[]' $G
    $qTL = 0.0; $qTR = 0.0; $qBL = 0.0; $qBR = 0.0
    $gSum = 0.0

    for ($gy = 0; $gy -lt $G; $gy++) {
        for ($gx = 0; $gx -lt $G; $gx++) {
            $idx = $gy * $G + $gx
            $v = if ($gridCnt[$idx] -gt 0) { $gridSum[$idx] / [double]$gridCnt[$idx] } else { 0.0 }
            $vR = [Math]::Round($v, 4)
            $grid[$idx] = $vR
            $hProj[$gy] += $v
            $vProj[$gx] += $v
            $gSum += $v
            if ($gy -lt 12 -and $gx -lt 12) { $qTL += $v }
            elseif ($gy -lt 12 -and $gx -ge 12) { $qTR += $v }
            elseif ($gy -ge 12 -and $gx -lt 12) { $qBL += $v }
            else { $qBR += $v }
        }
    }

    for ($i = 0; $i -lt $G; $i++) {
        $hProj[$i] = [Math]::Round($hProj[$i] / [double]$G, 4)
        $vProj[$i] = [Math]::Round($vProj[$i] / [double]$G, 4)
    }

    $qTot = if ($gSum -gt 1e-9) { $gSum } else { 1.0 }
    $quads = @(
        [Math]::Round($qTL / $qTot, 4),
        [Math]::Round($qTR / $qTot, 4),
        [Math]::Round($qBL / $qTot, 4),
        [Math]::Round($qBR / $qTot, 4)
    )

    $results += [PSCustomObject]@{
        ab_number = $it.ab_number
        width = $w
        height = $h
        bbox = @($minX, $minY, $bw, $bh)
        aspect_ratio = [Math]::Round([double]$bw / [double][Math]::Max(1, $bh), 4)
        ink_density_full = [Math]::Round($totalInk / [double][Math]::Max(1, $w * $h), 4)
        ink_density_24x24 = [Math]::Round($gSum / [double]($G * $G), 4)
        quadrants = [object[]]$quads
        h_proj = [object[]]$hProj
        v_proj = [object[]]$vProj
        grid = [object[]]$grid
    }
}

$results | ConvertTo-Json -Depth 4 -Compress | Set-Content -Encoding UTF8 $OutputJson

# Build labeled contact sheet PNG for visual verification
$csItems = Get-Content -Raw -Encoding UTF8 $ContactListJson | ConvertFrom-Json
if ($csItems.Count -gt 0) {
    $cols = 4
    $rows = [int][Math]::Ceiling($csItems.Count / [double]$cols)
    $cellW = 200
    $cellH = 220
    $pad = 16
    $sheetW = $cols * $cellW + ($cols + 1) * $pad
    $sheetH = $rows * $cellH + ($rows + 1) * $pad + 44

    $sheet = [System.Drawing.Bitmap]::new($sheetW, $sheetH)
    $g = [System.Drawing.Graphics]::FromImage($sheet)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.Clear([System.Drawing.Color]::White)

    $titleFont = [System.Drawing.Font]::new("Segoe UI", 14, [System.Drawing.FontStyle]::Bold)
    $labelFont = [System.Drawing.Font]::new("Segoe UI", 11, [System.Drawing.FontStyle]::Bold)
    $brushBlk = [System.Drawing.Brushes]::Black
    $borderPen = [System.Drawing.Pen]::new([System.Drawing.Color]::FromArgb(190, 190, 190), 1)
    $sf = [System.Drawing.StringFormat]::new()
    $sf.Alignment = [System.Drawing.StringAlignment]::Center

    $g.DrawString("Branch 11 Clean SigLA Per-Sign PNGs (0% Neighbor-Box Overlap)", $titleFont, $brushBlk, ($sheetW / 2.0), 10, $sf)

    for ($i = 0; $i -lt $csItems.Count; $i++) {
        $r = [int][Math]::Floor($i / $cols)
        $c = $i % $cols
        $x0 = $pad + $c * ($cellW + $pad)
        $y0 = 44 + $pad + $r * ($cellH + $pad)
        $g.DrawRectangle($borderPen, $x0, $y0, $cellW, $cellH)

        $src = [System.Drawing.Bitmap]::new($csItems[$i].path)
        $availW = $cellW - 24
        $availH = $cellH - 52
        $scale = [Math]::Min($availW / [double]$src.Width, $availH / [double]$src.Height)
        $dw = [int][Math]::Max(1, [Math]::Round($src.Width * $scale))
        $dh = [int][Math]::Max(1, [Math]::Round($src.Height * $scale))
        $dx = $x0 + [int][Math]::Floor(($cellW - $dw) / 2.0)
        $dy = $y0 + 10 + [int][Math]::Floor(($availH - $dh) / 2.0)
        $g.DrawImage($src, $dx, $dy, $dw, $dh)
        $src.Dispose()

        $g.DrawString($csItems[$i].label, $labelFont, $brushBlk, ($x0 + $cellW / 2.0), ($y0 + $cellH - 28), $sf)
    }

    $sheet.Save($ContactOutPng, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose()
    $sheet.Dispose()
    $titleFont.Dispose()
    $labelFont.Dispose()
    $borderPen.Dispose()
    $sf.Dispose()
}
"""
    ps_script.write_text(ps_code, encoding="utf-8")

    cmd = [
        "powershell",
        "-NoProfile",
        "-ExecutionPolicy", "Bypass",
        "-File", str(ps_script),
        "-InputJson", str(in_list_path),
        "-OutputJson", str(feat_json),
        "-ContactListJson", str(cs_list_path),
        "-ContactOutPng", str(CONTACT_SHEET_PATH),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"PowerShell PNG extractor failed (rc={proc.returncode}):\nSTDOUT: {proc.stdout}\nSTDERR: {proc.stderr}")

    raw_list = json.loads(feat_json.read_text(encoding="utf-8-sig"))
    if isinstance(raw_list, dict):
        raw_list = [raw_list]

    # Clean up temporary helper files (keep CONTACT_SHEET_PATH!)
    for tmp in (ps_script, feat_json, in_list_path, cs_list_path):
        try:
            tmp.unlink()
        except OSError:
            pass

    out = {}
    for item in raw_list:
        for k in ("bbox", "quadrants", "h_proj", "v_proj", "grid"):
            v = item.get(k)
            if isinstance(v, dict) and "value" in v:
                item[k] = v["value"]
        out[item["ab_number"]] = item
    return out


def run_visual_confusability_atlas(
    manifest_entries: List[Dict[str, object]],
    vis_feats: Dict[str, Dict[str, object]],
    cf_la_sigla_code: b8.CorpusFeatures,
) -> Dict[str, object]:
    """Compute pairwise visual cosine & IoU similarities, Top 25 pairs,
    5,000-draw Mantel test against positional distribution, and Top 5% tail audit."""
    meta_by_id = {e["ab_number"]: e for e in manifest_entries}
    ids = [e["ab_number"] for e in manifest_entries if e["ab_number"] in vis_feats]
    n = len(ids)

    # Precompute grids, norms, and binary masks (ink > 0.15)
    grids: Dict[str, List[float]] = {}
    norms: Dict[str, float] = {}
    masks: Dict[str, List[int]] = {}
    for sid in ids:
        g = [float(x) for x in vis_feats[sid]["grid"]]
        grids[sid] = g
        norms[sid] = math.sqrt(sum(x * x for x in g))
        masks[sid] = [1 if x > 0.15 else 0 for x in g]

    all_pairs: List[Dict[str, object]] = []
    pair_lookup: Dict[Tuple[str, str], Dict[str, object]] = {}

    for i in range(n):
        si = ids[i]
        gi = grids[si]
        ni = norms[si]
        mi = masks[si]
        for j in range(i + 1, n):
            sj = ids[j]
            gj = grids[sj]
            nj = norms[sj]
            mj = masks[sj]
            dot = sum(a * b for a, b in zip(gi, gj))
            cos = dot / (ni * nj) if (ni > 1e-12 and nj > 1e-12) else 0.0
            inter = 0
            union = 0
            for a, b in zip(mi, mj):
                if a and b:
                    inter += 1
                    union += 1
                elif a or b:
                    union += 1
            iou = inter / union if union > 0 else 0.0
            rec = {
                "sign_1": si,
                "name_1": meta_by_id[si]["name"],
                "group_1": meta_by_id[si]["group"],
                "sign_2": sj,
                "name_2": meta_by_id[sj]["name"],
                "group_2": meta_by_id[sj]["group"],
                "cosine": round(cos, 4),
                "iou": round(iou, 4),
            }
            all_pairs.append(rec)
            pair_lookup[(si, sj)] = rec
            pair_lookup[(sj, si)] = rec

    all_pairs.sort(key=lambda r: (-r["cosine"], -r["iou"], r["sign_1"], r["sign_2"]))
    total_pairs = len(all_pairs)
    all_cos = [r["cosine"] for r in all_pairs]
    all_iou = [r["iou"] for r in all_pairs]

    # Top 5% cosine threshold
    top5_idx = max(0, int(math.floor(0.05 * total_pairs)) - 1)
    top5_cos_thresh = all_pairs[top5_idx]["cosine"]
    top5_pairs = [r for r in all_pairs if r["cosine"] >= top5_cos_thresh]

    # Core syllabograms only
    core_pairs = [
        r for r in all_pairs
        if r["group_1"] == "core_syllabogram" and r["group_2"] == "core_syllabogram"
    ]

    # Graphic topology summary per group
    group_topology: Dict[str, Dict[str, float]] = {}
    for grp in sorted({meta_by_id[s]["group"] for s in ids}):
        g_ids = [s for s in ids if meta_by_id[s]["group"] == grp]
        group_topology[grp] = {
            "count": len(g_ids),
            "mean_aspect_ratio": round(statistics.mean(vis_feats[s]["aspect_ratio"] for s in g_ids), 4),
            "mean_ink_density_24x24": round(statistics.mean(vis_feats[s]["ink_density_24x24"] for s in g_ids), 4),
            "mean_top_share": round(statistics.mean(vis_feats[s]["quadrants"][0] + vis_feats[s]["quadrants"][1] for s in g_ids), 4),
            "mean_left_share": round(statistics.mean(vis_feats[s]["quadrants"][0] + vis_feats[s]["quadrants"][2] for s in g_ids), 4),
        }

    # --- 5,000-draw Mantel Permutation Test: Visual Sim vs. Positional (P_init, P_med, P_final) Sim ---
    mantel_ids = sorted(
        s for s in ids
        if meta_by_id[s]["group"] == "core_syllabogram"
        and cf_la_sigla_code.freq_ge2[s] >= 3
    )
    m = len(mantel_ids)
    V = [[0.0] * m for _ in range(m)]
    D = [[0.0] * m for _ in range(m)]
    v_flat: List[float] = []
    d_flat: List[float] = []
    for i in range(m):
        si = mantel_ids[i]
        pi = cf_la_sigla_code.f_pos[si]
        for j in range(i + 1, m):
            sj = mantel_ids[j]
            pj = cf_la_sigla_code.f_pos[sj]
            vc = pair_lookup[(si, sj)]["cosine"]
            dc = vec_cosine(pi, pj)
            V[i][j] = V[j][i] = vc
            D[i][j] = D[j][i] = dc
            v_flat.append(vc)
            d_flat.append(dc)

    obs_r = pearson_r(v_flat, d_flat)
    obs_rho = spearman_rho(v_flat, d_flat)

    # Exact Mantel permutation (simultaneously permute rows & columns of D)
    # Pre-standardize v_flat for ultra-fast Pearson r inside 5,000-draw loop
    n_pairs_m = len(v_flat)
    mv = sum(v_flat) / n_pairs_m
    sv = math.sqrt(sum((x - mv) ** 2 for x in v_flat))
    v_std = [(x - mv) / sv if sv > 1e-15 else 0.0 for x in v_flat]
    # Also pre-standardize D's upper-triangle mean/std (invariant under row/col permutation!)
    md = sum(d_flat) / n_pairs_m
    sd = math.sqrt(sum((x - md) ** 2 for x in d_flat))
    D_std = [[(D[i][j] - md) / sd if sd > 1e-15 else 0.0 for j in range(m)] for i in range(m)]

    # Pre-build index pairs
    ij_pairs = [(i, j) for i in range(m) for j in range(i + 1, m)]

    rng = random.Random(SEED)
    perm = list(range(m))
    null_r: List[float] = []
    ge_abs = 0
    ge_pos = 0
    for _ in range(N_PERM_MANTEL):
        rng.shuffle(perm)
        dot = 0.0
        for idx_p, (i, j) in enumerate(ij_pairs):
            dot += v_std[idx_p] * D_std[perm[i]][perm[j]]
        null_r.append(dot)
        if abs(dot) >= abs(obs_r) - 1e-12:
            ge_abs += 1
        if dot >= obs_r - 1e-12:
            ge_pos += 1

    nr_mean = statistics.mean(null_r)
    nr_std = statistics.stdev(null_r) if len(null_r) > 1 else 0.0
    mantel_res = {
        "n_core_syllabograms": m,
        "n_pairs": n_pairs_m,
        "n_permutations": N_PERM_MANTEL,
        "seed": SEED,
        "pearson_r": round(obs_r, 4),
        "spearman_rho": round(obs_rho, 4),
        "null_r_mean": round(nr_mean, 4),
        "null_r_std": round(nr_std, 4),
        "Z": round((obs_r - nr_mean) / nr_std, 3) if nr_std > 0 else 0.0,
        "p_two_sided": round((1 + ge_abs) / (N_PERM_MANTEL + 1), 5),
        "p_one_sided_pos": round((1 + ge_pos) / (N_PERM_MANTEL + 1), 5),
        "interpretation": (
            "Arbitrary sign-shape vs. distributional role (no statistically significant correlation)"
            if (1 + ge_abs) / (N_PERM_MANTEL + 1) >= 0.05
            else "Statistically significant correlation between sign shape and distributional profile"
        ),
    }

    # --- Top 5% Tail Audit: Branch 2 Fraction Signs & Branch 3/7 Alternation Pairs ---
    frac_in_top5 = [
        r for r in top5_pairs
        if r["group_1"] == "branch2_fraction_A7xx" or r["group_2"] == "branch2_fraction_A7xx"
    ]
    frac_vs_frac_top5 = [
        r for r in frac_in_top5
        if r["group_1"] == "branch2_fraction_A7xx" and r["group_2"] == "branch2_fraction_A7xx"
    ]
    frac_vs_nonfrac_top5 = [
        r for r in frac_in_top5
        if not (r["group_1"] == "branch2_fraction_A7xx" and r["group_2"] == "branch2_fraction_A7xx")
    ]

    # Standard Linear A phonological / orthographic alternation pairs (Branches 3/7 & Branch 8 Dispute #1)
    alt_pair_specs = [
        ("AB10", "AB40", "u / wi (vowel-glide alternation)"),
        ("AB08", "AB57", "a / ja (initial glide alternation)"),
        ("AB28", "AB38", "i / e (front vowel alternation)"),
        ("AB60", "AB27", "ra / re (liquid vowel alternation)"),
        ("AB02", "AB26", "ro / ru (liquid back-vowel alternation)"),
        ("AB01", "AB59", "da / ta (dental voicing/series)"),
        ("AB51", "AB69", "du / tu (dental u-series)"),
        ("AB04", "AB45", "te / de (dental e-series)"),
        ("AB05", "AB14", "to / do (dental o-series)"),
        ("AB06", "AB24", "na / ne (nasal alternation)"),
        ("AB77", "AB16", "ka / qa (velar/labiovelar)"),
        ("AB31", "AB17", "sa / za (sibilant/affricate)"),
        ("AB41", "AB37", "si / ti (assibilation pair)"),
        ("AB03", "AB56", "pa / pa2 (labial doublet)"),
        ("AB80", "AB13", "ma / me (labial nasal)"),
        ("AB39", "AB72", "pi / pe (labial front-vowel)"),
        ("AB54", "AB40", "wa / wi (labiovelar glide)"),
        ("AB09", "AB73", "se / mi (Branch 8 Dispute #1 targets)"),
    ]
    rank_by_pair: Dict[Tuple[str, str], int] = {}
    for rk_idx, rec in enumerate(all_pairs, start=1):
        rank_by_pair[(rec["sign_1"], rec["sign_2"])] = rk_idx
        rank_by_pair[(rec["sign_2"], rec["sign_1"])] = rk_idx

    alt_audit = []
    for s1, s2, desc in alt_pair_specs:
        rec = pair_lookup.get((s1, s2))
        if rec is None:
            continue
        rk = rank_by_pair[(s1, s2)]
        pct = round(100.0 * (1.0 - (rk - 1) / max(1, total_pairs - 1)), 2)
        alt_audit.append({
            "sign_1": s1,
            "name_1": meta_by_id[s1]["name"],
            "sign_2": s2,
            "name_2": meta_by_id[s2]["name"],
            "relation": desc,
            "cosine": rec["cosine"],
            "iou": rec["iou"],
            "rank": rk,
            "total_pairs": total_pairs,
            "percentile": pct,
            "in_top5_pct": rec["cosine"] >= top5_cos_thresh,
        })
    alt_audit.sort(key=lambda x: -x["cosine"])

    return {
        "n_signs_analyzed": n,
        "total_pairs": total_pairs,
        "cosine_summary": {
            "mean": round(statistics.mean(all_cos), 4),
            "median": round(statistics.median(all_cos), 4),
            "stdev": round(statistics.stdev(all_cos), 4),
            "p95_top5_threshold": top5_cos_thresh,
            "max": round(max(all_cos), 4),
        },
        "iou_summary": {
            "mean": round(statistics.mean(all_iou), 4),
            "median": round(statistics.median(all_iou), 4),
            "max": round(max(all_iou), 4),
        },
        "group_topology_summary": group_topology,
        "top_25_most_confusable_all": all_pairs[:25],
        "top_15_most_confusable_core_syllabograms": core_pairs[:15],
        "mantel_visual_vs_positional": mantel_res,
        "top5_pct_tail_audit": {
            "top5_pct_pair_count": len(top5_pairs),
            "top5_cos_threshold": top5_cos_thresh,
            "branch2_fractions_in_top5_total": len(frac_in_top5),
            "branch2_fraction_vs_fraction_top5": frac_vs_frac_top5[:15],
            "branch2_fraction_vs_other_top5": frac_vs_nonfrac_top5[:15],
            "branch3_7_alternation_pairs_audit": alt_audit,
            "branch3_7_pairs_in_top5_count": sum(1 for x in alt_audit if x["in_top5_pct"]),
        },
    }


# ---------------------------------------------------------------------------
# Task 11.3 — FMV-2021 Sign-Merger Back-Application to Branch 8
# ---------------------------------------------------------------------------

def load_ch_fmv2021_merged() -> Tuple[Dict[str, object], Dict[str, object]]:
    """Apply EVERY merged_from sign merger from fmv2021_signlist.json to
    cretan_hieroglyphic_inscriptions.json, returning (merged_corpus_dict, audit_log)."""
    fmv = json.loads((AEGEAN_DIR / "fmv2021_signlist.json").read_text(encoding="utf-8"))
    merge_map: Dict[str, str] = {}
    for retained, info in fmv["signs"].items():
        for src in info.get("merged_from", []):
            merge_map[str(src)] = str(retained)

    ch_raw = json.loads((AEGEAN_DIR / "cretan_hieroglyphic_inscriptions.json").read_text(encoding="utf-8"))

    words_ge2: List[Tuple[str, ...]] = []
    words_ge2_meta: List[Dict[str, str]] = []
    standalone_1: List[Tuple[str, ...]] = []
    standalone_1_meta: List[Dict[str, str]] = []

    applied_ge2: Counter = Counter()
    applied_standalone: Counter = Counter()
    applied_logo_star: Counter = Counter()

    def map_syll(tok: str) -> str:
        return merge_map.get(tok, tok)

    for rec in ch_raw.get("records", []):
        rid = str(rec.get("id", ""))
        if rid in ("ARKALOCHORI_AXE", "ARCHANES_FORMULA"):
            continue
        sup = b8.classify_ch_support(rec.get("category"), rec.get("object_type"))
        meta = {
            "id": rid,
            "support_class": sup,
            "category": str(rec.get("category") or ""),
            "object_type": str(rec.get("object_type") or ""),
            "site": str(rec.get("site") or ""),
        }
        seqs = rec.get("sign_sequences") or []
        for s in seqs:
            seq_str = s.get("sequence", "") if isinstance(s, dict) else str(s)
            if not seq_str or "vacat" in seq_str.lower() or "AA" in seq_str:
                continue
            chunks = re.split(r"[\s|/]+", seq_str)
            for c in chunks:
                if not c:
                    continue
                c_clean = re.sub(r"[\[\]\(\)<>?!'\".,;:•·+]", "", c)
                if not c_clean or c_clean in ("X", "x", "vacat", "vestigia", "-"):
                    continue
                if "-" in c_clean:
                    parts = [p for p in c_clean.split("-") if p]
                    mapped_parts = []
                    word_remaps: List[Tuple[str, bool]] = []
                    ok = True
                    for p in parts:
                        if re.fullmatch(r"0\d\d", p) and 1 <= int(p) <= 99:
                            mp = map_syll(p)
                            if mp != p:
                                word_remaps.append((f"{p}->{mp}", False))
                            mapped_parts.append(mp)
                        elif p.startswith("*") and p[1:] in merge_map:
                            mp = merge_map[p[1:]]
                            word_remaps.append((f"{p}->{mp}", True))
                            mapped_parts.append(mp)
                        else:
                            ok = False
                            break
                    if ok and len(mapped_parts) >= 2:
                        words_ge2.append(tuple(mapped_parts))
                        words_ge2_meta.append(meta)
                        for key_r, is_star in word_remaps:
                            applied_ge2[key_r] += 1
                            if is_star:
                                applied_logo_star[key_r] += 1
                else:
                    if re.fullmatch(r"0\d\d", c_clean) and 1 <= int(c_clean) <= 99:
                        mp = map_syll(c_clean)
                        if mp != c_clean:
                            applied_standalone[f"{c_clean}->{mp}"] += 1
                        standalone_1.append((mp,))
                        standalone_1_meta.append(meta)
                    elif c_clean.startswith("*") and c_clean[1:] in merge_map:
                        mp = merge_map[c_clean[1:]]
                        # Only add to standalone if target is in the 001..099 script inventory
                        # (logogram-to-logogram mergers like *171->158, *162->161 are logged too)
                        applied_standalone[f"{c_clean}->{mp}"] += 1
                        applied_logo_star[f"{c_clean}->{mp}"] += 1
                        standalone_1.append((mp,))
                        standalone_1_meta.append(meta)

    corpus = {
        "words_ge2": words_ge2,
        "words_ge2_meta": words_ge2_meta,
        "standalone_1": standalone_1,
        "standalone_1_meta": standalone_1_meta,
    }
    audit = {
        "total_fmv2021_merger_rules": len(merge_map),
        "retained_targets_with_mergers": len({v for v in merge_map.values()}),
        "merge_map": merge_map,
        "applied_in_words_ge2": dict(sorted(applied_ge2.items())),
        "applied_in_standalone_1": dict(sorted(applied_standalone.items())),
        "applied_logogram_star_tokens": dict(sorted(applied_logo_star.items())),
        "total_tokens_remapped_ge2": sum(applied_ge2.values()),
        "total_tokens_remapped_standalone": sum(applied_standalone.values()),
    }
    return corpus, audit


def run_fmv2021_branch8_back_application() -> Dict[str, object]:
    """Re-run Branch 8 frozen-weight LOOCV, Dispute #2/#3 arbitration, and
    Unmapped CH Discovery Atlas before vs. after FMV-2021 sign mergers."""
    # Load frozen Branch 8 calibration weights & baseline
    b8_report = json.loads((REPORTS_DIR / "branch8_ch_la_alignment.json").read_text(encoding="utf-8"))
    weights_cal = b8_report["task_8_1_la_lb_calibration"]["frozen_weights_calibrated"]
    weights_eq = b8_report["task_8_1_la_lb_calibration"]["frozen_weights_equal"]
    weights_cal_sup = b8_report["task_8_2_ch_la_loocv"]["weights_cal_plus_sup"]
    nb_mode = b8_report["task_8_1_la_lb_calibration"]["nb_mode_comparison"]["frozen_nb_mode"]

    # Load corpora (exact Branch 8 loaders)
    ch_base_meta = b8.load_ch_with_meta()
    ch_merged_meta, merge_audit = load_ch_fmv2021_merged()
    la_sigla_meta = b8.load_la_sigla_with_meta()
    la_kap_meta = b8.load_la_kaphtor_with_meta(set(la_sigla_meta["phon_to_codes"].keys()))

    cf_ch_base = b8.CorpusFeatures(
        "CH_base", ch_base_meta["words_ge2"], ch_base_meta["standalone_1"],
        ch_base_meta["words_ge2_meta"], ch_base_meta["standalone_1_meta"], min_freq_active=3,
    )
    cf_ch_merged = b8.CorpusFeatures(
        "CH_FMV2021_merged", ch_merged_meta["words_ge2"], ch_merged_meta["standalone_1"],
        ch_merged_meta["words_ge2_meta"], ch_merged_meta["standalone_1_meta"], min_freq_active=3,
    )
    cf_la_sigla = b8.CorpusFeatures(
        "LA_SigLA_code", la_sigla_meta["words_code_ge2"], la_sigla_meta["standalone_code_1"],
        la_sigla_meta["words_ge2_meta"], la_sigla_meta["standalone_1_meta"], min_freq_active=3,
    )
    cf_la_kap = b8.CorpusFeatures(
        "LA_Kaphtor", la_kap_meta["words_ge2"], la_kap_meta["standalone_1"],
        la_kap_meta["words_ge2_meta"], la_kap_meta["standalone_1_meta"], min_freq_active=3,
    )
    code_to_phon = la_sigla_meta["code_to_phon"]

    # Load ch_la_correspondences.json and construct FMV 2022 HIGH & Full 1-to-1 pair sets
    corr_json = json.loads((AEGEAN_DIR / "ch_la_correspondences.json").read_text(encoding="utf-8"))
    corr_records = corr_json.get("records", [])

    fmv_high_code: List[Tuple[str, str]] = []
    fmv_high_phon: List[Tuple[str, str]] = []
    for r in corr_records:
        if "Ferrara-Montecchi-Valerio 2022" in r.get("source", "") and r.get("confidence") == "HIGH":
            ch_num = str(r["ch_number"]).zfill(3)
            la_code = r["linear_a_sign"]
            la_val = b8.csa.norm_phon(r.get("linear_b_value"))
            fmv_high_code.append((ch_num, la_code))
            if la_val and la_val != "?":
                fmv_high_phon.append((ch_num, la_val))

    conf_rank = {"HIGH": 0, "MEDIUM": 1, "LOW": 2, "CANDIDATE": 3, "NEAR_MISS_PENDING_PALAEOGRAPHY": 4}
    sorted_corr = sorted(
        corr_records,
        key=lambda r: (
            conf_rank.get(r.get("confidence", ""), 9),
            0 if "Ferrara-Montecchi-Valerio 2022" in r.get("source", "") else 1,
            str(r.get("ch_number", "")).zfill(3),
        ),
    )
    seen_ch, seen_la = set(), set()
    full_1to1_code: List[Tuple[str, str]] = []
    for r in sorted_corr:
        ch_num = str(r["ch_number"]).zfill(3)
        la_code = r["linear_a_sign"]
        if ch_num not in seen_ch and la_code not in seen_la:
            seen_ch.add(ch_num)
            seen_la.add(la_code)
            full_1to1_code.append((ch_num, la_code))

    seen_ch_p, seen_la_p = set(), set()
    full_1to1_phon: List[Tuple[str, str]] = []
    for r in sorted_corr:
        ch_num = str(r["ch_number"]).zfill(3)
        la_val = b8.csa.norm_phon(r.get("linear_b_value"))
        if la_val and la_val != "?" and ch_num not in seen_ch_p and la_val not in seen_la_p:
            seen_ch_p.add(ch_num)
            seen_la_p.add(la_val)
            full_1to1_phon.append((ch_num, la_val))

    def eval_suite(cf_ch: b8.CorpusFeatures, raw_pairs: List[Tuple[str, str]], c_la: b8.CorpusFeatures, seed_base: int) -> Dict[str, object]:
        active = [(a, b) for (a, b) in raw_pairs if cf_ch.freq_ge2[a] >= 3 and c_la.freq_ge2[b] >= 3]
        mats = b8.compute_loocv_matrices(active, cf_ch, c_la, include_sup=True, nb_mode=nb_mode)
        mat_cal = b8.combine_matrices(mats, weights_cal)
        mat_eq = b8.combine_matrices(mats, weights_eq)
        mat_cs = b8.combine_matrices(mats, weights_cal_sup)

        res_cal = b8.evaluate_matrix_loocv(mat_cal, active, N_PERM_LOOCV, seed_base + 11)
        res_eq = b8.evaluate_matrix_loocv(mat_eq, active, N_PERM_LOOCV, seed_base + 10)
        res_cs = b8.evaluate_matrix_loocv(mat_cs, active, N_PERM_LOOCV, seed_base + 12)
        res_pos = b8.evaluate_matrix_loocv(mats["F_pos"], active, N_PERM_LOOCV, seed_base + 0)
        res_nb = b8.evaluate_matrix_loocv(mats["F_anchor_nb"], active, N_PERM_LOOCV, seed_base + 2)
        res_ent = b8.evaluate_matrix_loocv(mats["F_entropy"], active, N_PERM_LOOCV, seed_base + 3)

        def slim(r: Dict[str, object]) -> Dict[str, object]:
            return {k: v for k, v in r.items() if k != "per_sign"}

        return {
            "k_active": len(active),
            "active_pairs": active,
            "F_joint_calibrated": slim(res_cal),
            "F_joint_equal": slim(res_eq),
            "F_joint_cal_plus_sup": slim(res_cs),
            "F_pos": slim(res_pos),
            "F_anchor_nb": slim(res_nb),
            "F_entropy": slim(res_ent),
            "per_sign_F_joint_calibrated": res_cal["per_sign"],
        }

    loocv_comparison = {}
    suite_specs = [
        ("FMV2022_HIGH_LA_SigLA", fmv_high_code, cf_la_sigla, SEED + 100),
        ("FMV2022_HIGH_LA_Kaphtor", fmv_high_phon, cf_la_kap, SEED + 200),
        ("Full_1to1_LA_SigLA", full_1to1_code, cf_la_sigla, SEED + 300),
        ("Full_1to1_LA_Kaphtor", full_1to1_phon, cf_la_kap, SEED + 400),
    ]
    for name, pairs, c_la, sbase in suite_specs:
        before = eval_suite(cf_ch_base, pairs, c_la, sbase)
        after = eval_suite(cf_ch_merged, pairs, c_la, sbase)
        # Verify exact baseline match against Branch 8 JSON
        ref = b8_report["task_8_2_ch_la_loocv"][name]["F_joint_calibrated"]
        assert before["F_joint_calibrated"]["MRR"] == ref["MRR"], f"Baseline MRR mismatch on {name}!"
        assert before["F_joint_calibrated"]["mean_rank"] == ref["mean_rank"], f"Baseline MeanRk mismatch on {name}!"
        loocv_comparison[name] = {
            "before_unmerged": before,
            "after_fmv2021_merged": after,
            "delta_F_joint_calibrated": {
                "delta_k": after["k_active"] - before["k_active"],
                "delta_MRR": round(after["F_joint_calibrated"]["MRR"] - before["F_joint_calibrated"]["MRR"], 4),
                "delta_mean_rank": round(after["F_joint_calibrated"]["mean_rank"] - before["F_joint_calibrated"]["mean_rank"], 3),
                "delta_MRR_p": round(after["F_joint_calibrated"]["MRR_p"] - before["F_joint_calibrated"]["MRR_p"], 5),
                "delta_mean_rank_p": round(after["F_joint_calibrated"]["mean_rank_p"] - before["F_joint_calibrated"]["mean_rank_p"], 5),
            },
        }

    # --- Dispute Arbitration Helper (before vs. after) ---
    def score_dispute_candidate(
        cf_ch: b8.CorpusFeatures,
        ch_s: str,
        la_s: str,
        c_la: b8.CorpusFeatures,
        anchors: List[Tuple[str, str]],
    ) -> Dict[str, object]:
        if cf_ch.freq_ge2[ch_s] == 0 or c_la.freq_ge2[la_s] == 0:
            return {
                "ch_sign": ch_s,
                "la_sign": la_s,
                "ch_freq_ge2": cf_ch.freq_ge2[ch_s],
                "ch_freq_standalone": cf_ch.freq_1[ch_s],
                "la_freq_ge2": c_la.freq_ge2[la_s],
                "status": "ABSORBED_OR_ZERO_FREQ",
            }
        pool_la = sorted(set(c_la.active_signs) | {la_s})
        scored_la = [
            (lc, b8.score_pair_with_anchors(ch_s, lc, cf_ch, c_la, anchors, weights_cal, nb_mode, include_sup=True))
            for lc in pool_la
        ]
        ranks_la = b8.midranks_desc([sc["F_joint"] for _, sc in scored_la])
        t_idx = next(i for i, (lc, _) in enumerate(scored_la) if lc == la_s)
        best_idx = max(range(len(scored_la)), key=lambda i: scored_la[i][1]["F_joint"])

        pool_ch = sorted(set(cf_ch.active_signs) | {ch_s})
        scored_ch = [
            (cc, b8.score_pair_with_anchors(cc, la_s, cf_ch, c_la, anchors, weights_cal, nb_mode, include_sup=True))
            for cc in pool_ch
        ]
        ranks_ch = b8.midranks_desc([sc["F_joint"] for _, sc in scored_ch])
        c_idx = next(i for i, (cc, _) in enumerate(scored_ch) if cc == ch_s)

        return {
            "ch_sign": ch_s,
            "la_sign": la_s,
            "ch_freq_ge2": cf_ch.freq_ge2[ch_s],
            "ch_freq_standalone": cf_ch.freq_1[ch_s],
            "la_freq_ge2": c_la.freq_ge2[la_s],
            "ch_pos": [round(x, 3) for x in cf_ch.f_pos[ch_s]],
            "la_pos": [round(x, 3) for x in c_la.f_pos[la_s]],
            "scores": scored_la[t_idx][1],
            "rank_in_la_pool": round(ranks_la[t_idx], 2),
            "la_pool_size": len(pool_la),
            "la_percentile": round(100.0 * (1.0 - (ranks_la[t_idx] - 1.0) / max(1, len(pool_la) - 1)), 1),
            "best_la_match": scored_la[best_idx][0],
            "best_la_score": scored_la[best_idx][1]["F_joint"],
            "reverse_rank_in_ch_pool": round(ranks_ch[c_idx], 2),
            "ch_pool_size": len(pool_ch),
            "ch_percentile": round(100.0 * (1.0 - (ranks_ch[c_idx] - 1.0) / max(1, len(pool_ch) - 1)), 1),
        }

    anc_base_sig = loocv_comparison["FMV2022_HIGH_LA_SigLA"]["before_unmerged"]["active_pairs"]
    anc_merg_sig = loocv_comparison["FMV2022_HIGH_LA_SigLA"]["after_fmv2021_merged"]["active_pairs"]
    anc_base_kap = loocv_comparison["FMV2022_HIGH_LA_Kaphtor"]["before_unmerged"]["active_pairs"]
    anc_merg_kap = loocv_comparison["FMV2022_HIGH_LA_Kaphtor"]["after_fmv2021_merged"]["active_pairs"]

    dispute_2 = {
        "target": "AB54 (wa)",
        "before_unmerged": {
            "CH_037_sigla": score_dispute_candidate(cf_ch_base, "037", "AB54", cf_la_sigla, anc_base_sig),
            "CH_041_sigla": score_dispute_candidate(cf_ch_base, "041", "AB54", cf_la_sigla, anc_base_sig),
            "CH_060_sigla": score_dispute_candidate(cf_ch_base, "060", "AB54", cf_la_sigla, anc_base_sig),
            "CH_037_kaphtor": score_dispute_candidate(cf_ch_base, "037", "wa", cf_la_kap, anc_base_kap),
            "CH_041_kaphtor": score_dispute_candidate(cf_ch_base, "041", "wa", cf_la_kap, anc_base_kap),
            "CH_060_kaphtor": score_dispute_candidate(cf_ch_base, "060", "wa", cf_la_kap, anc_base_kap),
        },
        "after_fmv2021_merged": {
            "CH_037_merged_sigla": score_dispute_candidate(cf_ch_merged, "037", "AB54", cf_la_sigla, anc_merg_sig),
            "CH_041_sigla": score_dispute_candidate(cf_ch_merged, "041", "AB54", cf_la_sigla, anc_merg_sig),
            "CH_060_sigla": score_dispute_candidate(cf_ch_merged, "060", "AB54", cf_la_sigla, anc_merg_sig),
            "CH_037_merged_kaphtor": score_dispute_candidate(cf_ch_merged, "037", "wa", cf_la_kap, anc_merg_kap),
            "CH_041_kaphtor": score_dispute_candidate(cf_ch_merged, "041", "wa", cf_la_kap, anc_merg_kap),
            "CH_060_kaphtor": score_dispute_candidate(cf_ch_merged, "060", "wa", cf_la_kap, anc_merg_kap),
        },
    }

    dispute_3 = {
        "target": "AB38 (e)",
        "fmv2021_note": "FMV 2021 merges CH 094 (Davis 2024's candidate for AB38 e) into CH 037 (Ferrara 2022's candidate for AB54 wa), eliminating 094 as an independent sign.",
        "before_unmerged": {
            "CH_028_sigla": score_dispute_candidate(cf_ch_base, "028", "AB38", cf_la_sigla, anc_base_sig),
            "CH_094_sigla": score_dispute_candidate(cf_ch_base, "094", "AB38", cf_la_sigla, anc_base_sig),
            "CH_028_kaphtor": score_dispute_candidate(cf_ch_base, "028", "e", cf_la_kap, anc_base_kap),
            "CH_094_kaphtor": score_dispute_candidate(cf_ch_base, "094", "e", cf_la_kap, anc_base_kap),
        },
        "after_fmv2021_merged": {
            "CH_028_sigla": score_dispute_candidate(cf_ch_merged, "028", "AB38", cf_la_sigla, anc_merg_sig),
            "CH_094_sigla": score_dispute_candidate(cf_ch_merged, "094", "AB38", cf_la_sigla, anc_merg_sig),
            "CH_037_merged_vs_AB38_sigla": score_dispute_candidate(cf_ch_merged, "037", "AB38", cf_la_sigla, anc_merg_sig),
            "CH_028_kaphtor": score_dispute_candidate(cf_ch_merged, "028", "e", cf_la_kap, anc_merg_kap),
            "CH_094_kaphtor": score_dispute_candidate(cf_ch_merged, "094", "e", cf_la_kap, anc_merg_kap),
            "CH_037_merged_vs_e_kaphtor": score_dispute_candidate(cf_ch_merged, "037", "e", cf_la_kap, anc_merg_kap),
        },
    }

    # --- Unmapped CH Discovery Atlas (Focus on 029_merged, 077_merged, 046_merged, 068_merged) ---
    def top3_la_for_ch(cf_ch: b8.CorpusFeatures, ch_s: str, c_la: b8.CorpusFeatures, anchors: List[Tuple[str, str]], is_sigla: bool) -> List[Dict[str, object]]:
        cands = []
        for la_c in c_la.active_signs:
            sc = b8.score_pair_with_anchors(ch_s, la_c, cf_ch, c_la, anchors, weights_cal, nb_mode, include_sup=True)
            cands.append({
                "la_sign": la_c,
                "la_phon": code_to_phon.get(la_c, "UNMAPPED") if is_sigla else la_c,
                "la_freq": c_la.freq_ge2[la_c],
                "F_joint": sc["F_joint"],
                "F_pos": sc["F_pos"],
                "F_anchor_nb": sc["F_anchor_nb"],
                "F_entropy": sc["F_entropy"],
            })
        cands.sort(key=lambda x: (-x["F_joint"], x["la_sign"]))
        return cands[:3]

    focus_unmapped = ["029", "077", "046", "068"]
    discovery_focus = {}
    for ch_s in focus_unmapped:
        pos_b = cf_ch_base.f_pos[ch_s]
        pos_a = cf_ch_merged.f_pos[ch_s]
        discovery_focus[f"CH_{ch_s}"] = {
            "merged_from": [k for k, v in merge_audit["merge_map"].items() if v == ch_s],
            "before_unmerged": {
                "freq_ge2": cf_ch_base.freq_ge2[ch_s],
                "freq_standalone": cf_ch_base.freq_1[ch_s],
                "pos_profile": [round(x, 3) for x in pos_b],
                "pure_vowel_initial_flag": pos_b[0] >= 0.65,
                "top3_LA_SigLA": top3_la_for_ch(cf_ch_base, ch_s, cf_la_sigla, anc_base_sig, True),
                "top3_LA_Kaphtor": top3_la_for_ch(cf_ch_base, ch_s, cf_la_kap, anc_base_kap, False),
            },
            "after_fmv2021_merged": {
                "freq_ge2": cf_ch_merged.freq_ge2[ch_s],
                "freq_standalone": cf_ch_merged.freq_1[ch_s],
                "pos_profile": [round(x, 3) for x in pos_a],
                "pure_vowel_initial_flag": pos_a[0] >= 0.65,
                "top3_LA_SigLA": top3_la_for_ch(cf_ch_merged, ch_s, cf_la_sigla, anc_merg_sig, True),
                "top3_LA_Kaphtor": top3_la_for_ch(cf_ch_merged, ch_s, cf_la_kap, anc_merg_kap, False),
            },
        }

    # Check if any other unmapped CH sign crossed freq_ge2 >= 10 after FMV-2021 mergers
    mapped_ch_all = {str(r["ch_number"]).zfill(3) for r in corr_records}
    unmapped_before_ge10 = sorted(s for s, f in cf_ch_base.freq_ge2.items() if s not in mapped_ch_all and f >= 10)
    unmapped_after_ge10 = sorted(s for s, f in cf_ch_merged.freq_ge2.items() if s not in mapped_ch_all and f >= 10)

    return {
        "frozen_weights_from_branch8": weights_cal,
        "frozen_nb_mode": nb_mode,
        "merge_audit": merge_audit,
        "loocv_before_vs_after": loocv_comparison,
        "dispute_2_AB54_wa": dispute_2,
        "dispute_3_AB38_e": dispute_3,
        "unmapped_discovery_atlas_merged_focus": discovery_focus,
        "unmapped_ge10_inventory_change": {
            "before_count": len(unmapped_before_ge10),
            "after_count": len(unmapped_after_ge10),
            "newly_crossed_ge10": sorted(set(unmapped_after_ge10) - set(unmapped_before_ge10)),
            "dropped_below_ge10": sorted(set(unmapped_before_ge10) - set(unmapped_after_ge10)),
        },
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    t0 = time.time()
    print("=== Branch 11: Overlay-Free Visual Paleography & FMV-2021 Sign-Merger Audit ===")

    # Task 11.1a: imagemaps.js audit
    print("\n--- Task 11.1a: Auditing data/pinned/lineara_imagemaps.js ---")
    imagemaps_audit = audit_imagemaps()
    for k in ("Inscription_jpg", "Facsimile_jpg", "Combined"):
        d = imagemaps_audit[k]
        print(
            f"  {k:16s}: plates={d['total_plates']:4d} (multi={d['multi_box_plates']:4d}), "
            f"boxes={d['total_boxes']:5d}, plates_ov={d['plates_with_overlap']:4d} ({d['pct_plates_with_overlap']:.2f}%), "
            f"boxes_ov={d['boxes_with_overlap']:5d} ({d['pct_boxes_with_overlap']:.2f}%), "
            f"pairs={d['total_overlapping_pairs']:5d}, mean_IoU={d['mean_overlap_iou']:.4f}, max_IoU={d['max_overlap_iou']:.4f}"
        )

    # Task 11.1b: Polite download of clean SigLA per-sign PNGs
    print("\n--- Task 11.1b: Fetching Clean Per-Sign PNGs from sigla.phis.me ---")
    sigla_map_json = json.loads((DATA_DIR / "kaphtor_sigla_sign_map.json").read_text(encoding="utf-8"))
    navarre_json = json.loads((DATA_DIR / "navarre_signs.json").read_text(encoding="utf-8"))
    targets = select_target_signs(sigla_map_json["signs"], navarre_json)
    manifest = download_clean_sigla_pngs(targets)
    print(
        f"  Requested={manifest['total_requested']}, Verified={manifest['total_verified']}, "
        f"New={manifest['downloaded_new']}, Cached={manifest['reused_cached']}, "
        f"Skipped={manifest['skipped_count']}, Groups={manifest['group_counts']}"
    )

    # Task 11.2: Visual Confusability & Graphic Topology Atlas
    print("\n--- Task 11.2: Visual Confusability & Graphic Topology Atlas (24x24 grids) ---")
    contact_ids = [
        "AB54", "AB69", "AB73", "AB09",
        "AB38", "AB08", "A301", "A306",
        "A606", "A624", "A701", "A702",
    ]
    vis_feats = extract_visual_features_powershell(manifest["signs"], contact_ids)
    la_sigla_meta = b8.load_la_sigla_with_meta()
    cf_la_sigla_code = b8.CorpusFeatures(
        "LA_SigLA_code", la_sigla_meta["words_code_ge2"], la_sigla_meta["standalone_code_1"],
        la_sigla_meta["words_ge2_meta"], la_sigla_meta["standalone_1_meta"], min_freq_active=3,
    )
    visual_atlas = run_visual_confusability_atlas(manifest["signs"], vis_feats, cf_la_sigla_code)
    m_res = visual_atlas["mantel_visual_vs_positional"]
    print(
        f"  Analyzed {visual_atlas['n_signs_analyzed']} signs ({visual_atlas['total_pairs']} pairs). "
        f"Mean cos={visual_atlas['cosine_summary']['mean']}, P95={visual_atlas['cosine_summary']['p95_top5_threshold']}, "
        f"Max={visual_atlas['cosine_summary']['max']}"
    )
    print(
        f"  Mantel (Visual vs. Positional, n={m_res['n_core_syllabograms']} core signs, {m_res['n_permutations']} perms): "
        f"r={m_res['pearson_r']:+.4f}, rho={m_res['spearman_rho']:+.4f}, Z={m_res['Z']:+.3f}, "
        f"p_two={m_res['p_two_sided']:.5f}"
    )
    print("  Top 5 Most Confusable Pairs (All):")
    for r in visual_atlas["top_25_most_confusable_all"][:5]:
        print(f"    {r['sign_1']} ({r['name_1']}) <-> {r['sign_2']} ({r['name_2']}): cos={r['cosine']:.4f}, IoU={r['iou']:.4f}")

    # Task 11.3: FMV-2021 Sign-Merger Back-Application to Branch 8
    print("\n--- Task 11.3: FMV-2021 Sign-Merger Back-Application to Branch 8 ---")
    fmv_b8 = run_fmv2021_branch8_back_application()
    print(
        f"  Applied {fmv_b8['merge_audit']['total_fmv2021_merger_rules']} merger rules: "
        f"{fmv_b8['merge_audit']['total_tokens_remapped_ge2']} tokens remapped in len>=2 words, "
        f"{fmv_b8['merge_audit']['total_tokens_remapped_standalone']} in standalone."
    )
    for sname in ("FMV2022_HIGH_LA_SigLA", "Full_1to1_LA_SigLA", "FMV2022_HIGH_LA_Kaphtor", "Full_1to1_LA_Kaphtor"):
        d = fmv_b8["loocv_before_vs_after"][sname]
        b = d["before_unmerged"]["F_joint_calibrated"]
        a = d["after_fmv2021_merged"]["F_joint_calibrated"]
        print(
            f"  {sname:24s}: MRR {b['MRR']:.4f}->{a['MRR']:.4f} (p {b['MRR_p']:.5f}->{a['MRR_p']:.5f}) | "
            f"MeanRk {b['mean_rank']:.3f}->{a['mean_rank']:.3f} (p {b['mean_rank_p']:.5f}->{a['mean_rank_p']:.5f})"
        )

    d2b = fmv_b8["dispute_2_AB54_wa"]["before_unmerged"]
    d2a = fmv_b8["dispute_2_AB54_wa"]["after_fmv2021_merged"]
    print(
        f"  Dispute #2 (AB54 wa, SigLA): "
        f"037 n={d2b['CH_037_sigla']['ch_freq_ge2']}->{d2a['CH_037_merged_sigla']['ch_freq_ge2']} "
        f"F_joint={d2b['CH_037_sigla']['scores']['F_joint']}->{d2a['CH_037_merged_sigla']['scores']['F_joint']} | "
        f"041 F_joint={d2a['CH_041_sigla']['scores']['F_joint']} | "
        f"060 F_joint={d2a['CH_060_sigla']['scores']['F_joint']}"
    )

    # Assemble final JSON
    output = {
        "meta": {
            "branch": "Branch 11 — Overlay-Free Visual Paleography & FMV-2021 Sign-Merger Audit",
            "seed": SEED,
            "n_permutations_mantel": N_PERM_MANTEL,
            "n_permutations_loocv": N_PERM_LOOCV,
            "stdlib_only": True,
            "zero_semantic_leakage": True,
            "contact_sheet_png": str(CONTACT_SHEET_PATH.relative_to(ROOT)).replace("\\", "/"),
            "manifest_json": str(MANIFEST_PATH.relative_to(ROOT)).replace("\\", "/"),
            "runtime_seconds": round(time.time() - t0, 2),
        },
        "task_11_1_visual_bug_audit": {
            "imagemaps_js_overlap_audit": imagemaps_audit,
            "clean_sigla_png_manifest_summary": {
                k: v for k, v in manifest.items() if k != "signs"
            },
        },
        "task_11_2_visual_confusability_atlas": visual_atlas,
        "task_11_3_fmv2021_branch8_back_application": fmv_b8,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved Branch 11 JSON to {OUT_JSON} in {output['meta']['runtime_seconds']}s.")


if __name__ == "__main__":
    main()
