"""
LANGKAH 9 — Evaluasi: bandingkan hasil program dengan ukuran asli
-----------------------------------------------------------------
  python 09_evaluate.py

Membaca results/summary_<label>.json (hasil 08_measure.py) dan GROUND_TRUTH +
EVALUASI di config.py. Output: tabel di terminal + results/evaluation.md
(tinggal di-copy ke README).
"""
import json
import os

import config as C


def main():
    summaries = {}
    for name in os.listdir(C.RESULTS_DIR):
        if name.startswith("summary_") and name.endswith(".json"):
            with open(os.path.join(C.RESULTS_DIR, name)) as f:
                s = json.load(f)
            summaries[s["label"]] = s
    if not summaries:
        raise SystemExit("Belum ada results/summary_*.json. Jalankan 08_measure.py dulu.")

    header = "| Besaran | Video | Ukuran asli (cm) | Hasil program (cm) | Std (cm) | Error (cm) | Error (%) |"
    sep = "|---|---|---|---|---|---|---|"
    lines = [header, sep]
    errs = []
    for nama, label, key, gt_key in C.EVALUASI:
        gt = C.GROUND_TRUTH.get(gt_key)
        s = summaries.get(label)
        val = s.get(key) if s else None
        std = s.get(key.replace("_cm", "_std_cm")) if s else None
        if gt is None or val is None:
            lines.append(f"| {nama} | {label} | {gt if gt is not None else '-'} | - | - | - | - |")
            continue
        err = val - gt
        pct = abs(err) / gt * 100
        errs.append(pct)
        std_s = f"{std:.2f}" if std is not None else "-"
        lines.append(f"| {nama} | {label} | {gt:.1f} | {val:.1f} | {std_s} | {err:+.1f} | {pct:.1f}% |")
    if errs:
        lines.append("")
        lines.append(f"**Rata-rata error absolut: {sum(errs) / len(errs):.2f}%** (dari {len(errs)} besaran)")

    table = "\n".join(lines)
    print(table)
    out = os.path.join(C.RESULTS_DIR, "evaluation.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("## Evaluasi\n\n" + table + "\n")
    print(f"\nTersimpan: {out}")


if __name__ == "__main__":
    main()
