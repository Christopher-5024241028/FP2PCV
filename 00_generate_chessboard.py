"""
OPSIONAL (LANGKAH 0) — Buat gambar chessboard siap cetak A4
-----------------------------------------------------------
  python 00_generate_chessboard.py

Menghasilkan results/chessboard_9x6_25mm_A4.png (300 DPI).
Saat mencetak: pilih "Actual Size / 100% / Jangan Fit to Page",
tempel di papan/kardus yang rata, lalu UKUR ulang sisi 1 kotak dengan
penggaris dan masukkan angka sebenarnya ke SQUARE_SIZE_MM di config.py.
"""
import os

import cv2
import numpy as np

import config as C
from stereo_utils import ensure_dirs


def main():
    ensure_dirs()
    dpi = 300
    px_per_mm = dpi / 25.4
    # A4 landscape: 297 x 210 mm
    page_w = int(round(297 * px_per_mm))
    page_h = int(round(210 * px_per_mm))

    cols = C.CHESSBOARD_SIZE[0] + 1  # jumlah kotak (inner corner + 1)
    rows = C.CHESSBOARD_SIZE[1] + 1
    sq_px = int(round(C.SQUARE_SIZE_MM * px_per_mm))

    board_w, board_h = cols * sq_px, rows * sq_px
    if board_w > page_w - 100 or board_h > page_h - 100:
        raise SystemExit(
            f"Ukuran chessboard ({cols}x{rows} kotak x {C.SQUARE_SIZE_MM} mm) "
            f"terlalu besar untuk A4 (297x210 mm). Perkecil SQUARE_SIZE_MM di config.py."
        )

    page = np.full((page_h, page_w), 255, dtype=np.uint8)
    ox = (page_w - board_w) // 2
    oy = (page_h - board_h) // 2

    for r in range(rows):
        for c in range(cols):
            if (r + c) % 2 == 0:
                x0, y0 = ox + c * sq_px, oy + r * sq_px
                page[y0:y0 + sq_px, x0:x0 + sq_px] = 0

    label = (f"Chessboard {C.CHESSBOARD_SIZE[0]}x{C.CHESSBOARD_SIZE[1]} inner corners "
             f"({cols}x{rows} kotak) | Target sisi kotak = {C.SQUARE_SIZE_MM:.1f} mm | "
             f"Cetak 100% (Actual Size), lalu ukur ulang pakai penggaris!")
    cv2.putText(page, label, (ox, page_h - 60), cv2.FONT_HERSHEY_SIMPLEX, 1.3, 0, 3, cv2.LINE_AA)

    out = os.path.join(
        C.RESULTS_DIR,
        f"chessboard_{C.CHESSBOARD_SIZE[0]}x{C.CHESSBOARD_SIZE[1]}_{int(C.SQUARE_SIZE_MM)}mm_A4.png",
    )
    cv2.imwrite(out, page)
    print(f"Tersimpan: {out}")
    print("Cetak 100% (Actual Size) di kertas A4 landscape, tempel di papan/kardus rata.")


if __name__ == "__main__":
    main()
