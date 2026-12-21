#!/usr/bin/env python3
"""
DT015 | Chụp ảnh PNG thực tế ở 1920x1080 từ giao diện cục bộ đang chạy
và xuất screenshots/manifest.json kèm SHA-256, bộ lọc, nguồn và thời gian chụp.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request

VIEWER_DIR = Path(__file__).resolve().parent
EVIDENCE_DIR = VIEWER_DIR.parent / "DT015_Minh_chung" / "evidence"
SHOT_DIR = VIEWER_DIR / "screenshots"
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def wait_server(url: str, timeout: float = 10.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                if resp.status == 200:
                    return
        except Exception:
            time.sleep(0.2)
    raise RuntimeError(f"Server không phản hồi tại {url}")


def capture_url(url: str, out_path: Path) -> None:
    if out_path.exists():
        out_path.unlink()
    cmd = [
        str(CHROME),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        "--window-size=1920,1080",
        "--force-device-scale-factor=1",
        "--virtual-time-budget=6000",
        f"--screenshot={out_path}",
        url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
    if res.returncode != 0 or not out_path.exists():
        raise RuntimeError(f"Lỗi chụp {out_path.name}: rc={res.returncode} stderr={res.stderr.strip()}")


def main() -> int:
    if not CHROME.exists():
        print(f"Không tìm thấy Chrome tại {CHROME}", file=sys.stderr)
        return 1
    SHOT_DIR.mkdir(parents=True, exist_ok=True)

    manifest_items = []

    # Real evidence server on port 8715
    srv = subprocess.Popen(
        [sys.executable, str(VIEWER_DIR / "server.py"), "--evidence", str(EVIDENCE_DIR), "--port", "8715"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        wait_server("http://127.0.0.1:8715/api/integrity")
        shots = [
            {
                "file": "01_tong_quan_sha256.png",
                "url": "http://127.0.0.1:8715/?view=tongquan",
                "screen": "Tổng quan & Xác minh SHA-256",
                "filters": {},
                "sources": ["SHA256SUMS", "README.txt"],
                "evidence_type": "Tổng hợp & toàn vẹn",
            },
            {
                "file": "02_quyen_cases.png",
                "url": "http://127.0.0.1:8715/?view=quyen&os=ALL&task=ALL&case=08",
                "screen": "Quyền (M0 / M1)",
                "filters": {"os": "ALL", "task": "ALL", "selected_case": "08"},
                "sources": ["cases.csv", "case_results.csv"],
                "evidence_type": "Ca tự thiết kế",
            },
            {
                "file": "03_linux_log.png",
                "url": "http://127.0.0.1:8715/?view=linux",
                "screen": "Linux & ACL (linux.log nguyên văn)",
                "filters": {},
                "sources": ["linux.log", "linux_check.py"],
                "evidence_type": "Phép đo lại",
            },
            {
                "file": "04_bphac.png",
                "url": "http://127.0.0.1:8715/?view=bphac&budget=0.2",
                "screen": "BPHAC (Mô phỏng, ngân sách khóa 20%)",
                "filters": {"budget": 0.2},
                "sources": ["freeze.json", "val.csv", "test.csv", "scores.csv", "runs.csv", "events.csv", "validation.log"],
                "evidence_type": "Dữ liệu mô phỏng",
            },
            {
                "file": "05_amazon.png",
                "url": "http://127.0.0.1:8715/?view=amazon&abudget=0.2",
                "screen": "Amazon (Riêng, điểm lưu 20%)",
                "filters": {"budget": 0.2},
                "sources": ["amazon_scores.csv"],
                "evidence_type": "Điểm lưu",
            },
        ]
        for s in shots:
            out_path = SHOT_DIR / s["file"]
            capture_url(s["url"], out_path)
            manifest_items.append({
                "file": s["file"],
                "sha256": sha256_file(out_path),
                "size_bytes": out_path.stat().st_size,
                "resolution": "1920x1080",
                "screen": s["screen"],
                "filters": s["filters"],
                "sources": s["sources"],
                "evidence_type": s["evidence_type"],
                "captured_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                "status": "OK",
                "note": "Thời điểm chụp ảnh không phải thời điểm chạy thực nghiệm.",
            })
            print(f"[OK] {s['file']} ({out_path.stat().st_size} bytes)")
    finally:
        srv.terminate()
        srv.wait(timeout=5)

    # Missing-file test screenshot on temporary copy (port 8716)
    with tempfile.TemporaryDirectory(prefix="dt015_shot_missing_") as td:
        copy_dir = Path(td) / "evidence"
        shutil.copytree(EVIDENCE_DIR, copy_dir)
        (copy_dir / "amazon_scores.csv").unlink()
        srv2 = subprocess.Popen(
            [sys.executable, str(VIEWER_DIR / "server.py"), "--evidence", str(copy_dir), "--port", "8716"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        try:
            wait_server("http://127.0.0.1:8716/api/integrity")
            out_path = SHOT_DIR / "06_loi_thieu_tep.png"
            capture_url("http://127.0.0.1:8716/?view=amazon", out_path)
            manifest_items.append({
                "file": "06_loi_thieu_tep.png",
                "sha256": sha256_file(out_path),
                "size_bytes": out_path.stat().st_size,
                "resolution": "1920x1080",
                "screen": "Kiểm thử khóa màn hình khi thiếu tệp (bản sao tạm)",
                "filters": {"simulated_error": "Xóa amazon_scores.csv trên bản sao tạm"},
                "sources": ["SHA256SUMS (bản sao kiểm thử)"],
                "evidence_type": "Kiểm thử lỗi",
                "captured_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                "status": "OK",
                "note": "Chụp trên bản sao tạm đã xóa amazon_scores.csv; thư mục gốc không bị sửa.",
            })
            print(f"[OK] 06_loi_thieu_tep.png ({out_path.stat().st_size} bytes)")
        finally:
            srv2.terminate()
            srv2.wait(timeout=5)

    manifest = {
        "project": "DT015 | Giao diện xem bằng chứng ngoại tuyến",
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "viewport": "1920x1080 (16:9)",
        "capture_tool": "Google Chrome headless (không chỉnh sửa ảnh bằng AI)",
        "caveat": "Thời điểm chụp ảnh không phải thời điểm chạy thực nghiệm.",
        "screenshots": manifest_items,
    }
    (SHOT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[DONE] Đã ghi manifest.json ({len(manifest_items)} ảnh)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
