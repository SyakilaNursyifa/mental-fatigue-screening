"""Rekam satu sesi dari perangkat (ESP32) ke data/raw/ dan catat di data/metadata.csv.

Data mentah disimpan apa adanya (.log) dan TIDAK boleh diubah setelah direkam.

Contoh:
    python src/serial_logger.py --port COM5 --subject S01 --phase baseline --vas 20
    python src/serial_logger.py --port /dev/ttyUSB0 --subject S01 --phase post --vas 55 --task nback
Butuh: pip install pyserial
"""

from __future__ import annotations

import argparse
import csv
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mfscreen.paths import resolve  # noqa: E402

META_COLS = ["subject", "phase", "file", "date", "time_of_day", "task", "vas", "notes"]


def time_of_day(hour: int) -> str:
    return "pagi" if hour < 11 else "siang" if hour < 15 else "sore" if hour < 18 else "malam"


def append_metadata(row: dict, meta_path: Path) -> None:
    new = not meta_path.exists()
    meta_path.parent.mkdir(parents=True, exist_ok=True)
    with open(meta_path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=META_COLS)
        if new:
            w.writeheader()
        w.writerow({k: row.get(k, "") for k in META_COLS})


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", required=True, help="mis. COM5 (Windows) atau /dev/ttyUSB0 (Linux/Mac)")
    ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--subject", required=True, help="ID anonim, mis. S01 (JANGAN nama asli)")
    ap.add_argument("--phase", required=True, choices=["baseline", "post", "lain"])
    ap.add_argument("--vas", type=float, default=None, help="skor VAS kelelahan (0–100 mm) saat fase ini")
    ap.add_argument("--task", default="", help="tugas kognitif yang dijalankan (untuk fase post)")
    ap.add_argument("--notes", default="")
    ap.add_argument("--timeout", type=int, default=400, help="batas waktu (detik)")
    args = ap.parse_args()

    try:
        import serial
    except ImportError:
        sys.exit("[GALAT] Modul pyserial belum terpasang. Jalankan: pip install pyserial")

    now = datetime.now()
    rel = Path("raw") / args.subject / f"{args.subject}_{args.phase}_{now:%Y%m%d-%H%M%S}.log"
    out = resolve("data") / rel
    out.parent.mkdir(parents=True, exist_ok=True)

    with serial.Serial(args.port, args.baud, timeout=1) as ser, open(out, "w", encoding="utf-8") as f:
        time.sleep(2.0)                  # ESP32 reset saat port dibuka
        ser.reset_input_buffer()
        ser.write(b"i")
        ser.write(b"s")
        print(f"[REKAM] {out}  (Ctrl+C untuk berhenti)")
        t_start, last_print, n = time.time(), 0.0, 0
        try:
            while time.time() - t_start < args.timeout:
                line = ser.readline().decode("utf-8", errors="replace")
                if not line:
                    continue
                f.write(line)
                n += 1
                if line.startswith("#STATUS"):
                    print("   ", line.strip())
                if time.time() - last_print > 10:
                    last_print = time.time()
                    print(f"    {int(time.time() - t_start):4d} s  | {n} baris")
                if line.startswith("#END"):
                    print("   ", line.strip())
                    break
        except KeyboardInterrupt:
            ser.write(b"x")
            print("[BERHENTI] dihentikan pengguna")

    append_metadata({
        "subject": args.subject, "phase": args.phase, "file": rel.as_posix(),
        "date": now.strftime("%Y-%m-%d"), "time_of_day": time_of_day(now.hour),
        "task": args.task, "vas": "" if args.vas is None else args.vas, "notes": args.notes,
    }, resolve("data/metadata.csv"))
    print("[OK] tersimpan & dicatat di data/metadata.csv")


if __name__ == "__main__":
    main()
