#!/usr/bin/env python3
"""
DT015 | Kiểm thử đối chiếu thực tế trên dữ liệu chỉ đọc và bản sao lỗi.
Các mốc kiểm tra chỉ dùng để assert, tuyệt đối không làm dữ liệu dự phòng.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
import shutil
import sys
import tempfile

VIEWER_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(VIEWER_DIR))

import server  # noqa: E402

EVIDENCE_DIR = VIEWER_DIR.parent / "DT015_Minh_chung" / "evidence"
OUT_JSON = Path(__file__).resolve().parent / "test_results.json"
OUT_MD = Path(__file__).resolve().parent / "KET_QUA_KIEM_THU.md"


def run_check(results: list[dict], name: str, fn) -> None:
    try:
        detail = fn()
        results.append({"name": name, "passed": True, "detail": detail})
        print(f"[PASS] {name} — {detail}")
    except Exception as exc:
        results.append({"name": name, "passed": False, "detail": str(exc)})
        print(f"[FAIL] {name} — {exc}")


def main() -> int:
    results: list[dict] = []
    store = server.EvidenceStore(EVIDENCE_DIR)

    # 1. SHA-256 verification on real evidence
    def test_sha256():
        integ = store.verify_integrity()
        assert integ["sha256sums_exists"] is True, "Thiếu SHA256SUMS"
        assert integ["all_ok"] is True, f"Lỗi băm: {integ['errors']}"
        assert integ["ok_count"] == integ["total_files"] > 0
        return f"{integ['ok_count']}/{integ['total_files']} tệp khớp SHA-256"

    # 2. Permissions M0 / M1 & UNKNOWN exclusion
    def test_permissions():
        p = store.get_permissions("ALL", "ALL")
        assert p["locked"] is False
        assert p["total_all_cases"] == 24
        unk = p["unknown_all_ids"]
        assert unk == ["08", "16", "19"], f"UNKNOWN khác kỳ vọng: {unk}"
        m0 = p["metrics_all"]["M0"]
        m1 = p["metrics_all"]["M1"]
        assert m0["denominator"] == 21 and m1["denominator"] == 21
        assert m0["unknown_total"] == 3 and m1["unknown_total"] == 3
        assert m0["error_ids"] == ["02", "04", "06", "07", "10", "12", "15", "18", "23"]
        assert m1["correct"] == 21 and m1["errors"] == 0
        return f"24 ca, UNKNOWN={unk}, mẫu số đã rõ=21, M0 sai {m0['errors']} ca, M1 đúng 21/21 (trong tập tự thiết kế)"

    # 3. Linux log & ACL status
    def test_linux():
        lx = store.get_linux()
        assert lx["locked"] is False
        assert "Operation not supported" in lx["raw_log"]
        assert lx["acl_status"] == "Chưa xác minh"
        assert lx["has_m1_or_windows_test"] is False
        return f"linux.log nguyên văn ({lx['lines_count']} dòng), ACL='{lx['acl_status']}', Windows='Chưa đo'"

    # 4. BPHAC primary (20%) & statistical tests
    def test_bphac_primary():
        b = store.get_bphac(0.2)
        assert b["locked"] is False
        assert b["is_primary_budget"] is True
        assert b["events_unique_ok"] is True and b["scores_unique_ok"] is True
        assert b["runs_digest_matches_scores"] is True
        tot = b["totals"]
        assert tot["k"] == 4604, f"K={tot['k']} != 4604"
        assert tot["B1"]["tp"] == 173, f"B1 TP={tot['B1']['tp']}"
        assert tot["B3"]["tp"] == 172, f"B3 TP={tot['B3']['tp']}"
        g = b["groups"]
        assert g["human"]["B1"]["tp"] == 59 and g["robot"]["B1"]["tp"] == 114
        assert g["human"]["B3"]["tp"] == 55 and g["robot"]["B3"]["tp"] == 117
        st = b["stats_test"]
        assert st is not None
        assert st["diffs"] == [0, 2, 0, -3, 0, 0, 0]
        assert st["sign_flip_count"] == 128
        assert st["bootstrap_n"] == 823543
        assert st["ci_95_low"] == -9.0 and st["ci_95_high"] == 6.0
        assert abs(st["p_value_two_sided"] - 1.0) < 1e-12
        return (
            f"K={tot['k']}, B1={tot['B1']['tp']} (h=59,r=114), B3={tot['B3']['tp']} (h=55,r=117), "
            f"128 đổi dấu p={st['p_value_two_sided']:.1f}, bootstrap N={st['bootstrap_n']} CI=[{st['ci_95_low']}, {st['ci_95_high']}] ca/7 ngày"
        )

    # 5. BPHAC supplementary budget hides primary test
    def test_bphac_supplementary():
        b = store.get_bphac(0.15)
        assert b["locked"] is False
        assert b["is_primary_budget"] is False
        assert b["stats_test"] is None, "Kiểm định chính phải bị ẩn khi đổi ngân sách"
        assert "bổ sung" in b["analysis_mode_label"].lower()
        return f"Ngân sách 15% ghi rõ '{b['analysis_mode_label']}', đã ẩn kiểm định chính"

    # 6. Amazon saved scores (20%)
    def test_amazon():
        a = store.get_amazon(0.2)
        assert a["locked"] is False
        assert a["k"] == 1311
        assert a["B1"]["tp"] == 170
        assert a["B3"]["tp"] == 177
        return f"N={a['n']}, K={a['k']}, B1 (logistic)={a['B1']['tp']}, B3 (kết hợp phòng ban)={a['B3']['tp']}"

    # 7. Missing file on temporary copy locks Amazon and reports filename
    def test_missing_file_copy():
        with tempfile.TemporaryDirectory(prefix="dt015_missing_") as td:
            copy_dir = Path(td) / "evidence"
            shutil.copytree(EVIDENCE_DIR, copy_dir)
            (copy_dir / "amazon_scores.csv").unlink()
            s2 = server.EvidenceStore(copy_dir)
            integ = s2.verify_integrity()
            assert integ["all_ok"] is False
            assert any(e["file"] == "amazon_scores.csv" and e["code"] == "MISSING_FILE" for e in integ["errors"])
            amz = s2.get_amazon()
            assert amz["locked"] is True
            assert any(e["file"] == "amazon_scores.csv" for e in amz["errors"])
            # Unrelated healthy screen should stay usable
            assert s2.get_permissions()["locked"] is False
            return "Bản sao thiếu amazon_scores.csv → SHA256 báo MISSING_FILE, màn hình Amazon bị khóa, màn hình Quyền vẫn mở"

    # 8. Tampered hash on temporary copy locks Linux
    def test_tampered_hash_copy():
        with tempfile.TemporaryDirectory(prefix="dt015_tamper_") as td:
            copy_dir = Path(td) / "evidence"
            shutil.copytree(EVIDENCE_DIR, copy_dir)
            lp = copy_dir / "linux.log"
            lp.write_text(lp.read_text(encoding="utf-8") + "\n# tampered", encoding="utf-8")
            s2 = server.EvidenceStore(copy_dir)
            lx = s2.get_linux()
            assert lx["locked"] is True
            assert any(e["file"] == "linux.log" and e["code"] == "MISMATCH" for e in lx["errors"])
            return "Bản sao sửa 1 dòng linux.log → màn hình Linux bị khóa và báo MISMATCH"

    # 9. Missing SHA256SUMS locks all data views
    def test_missing_sha256sums():
        with tempfile.TemporaryDirectory(prefix="dt015_nosums_") as td:
            copy_dir = Path(td) / "evidence"
            shutil.copytree(EVIDENCE_DIR, copy_dir)
            (copy_dir / "SHA256SUMS").unlink()
            s2 = server.EvidenceStore(copy_dir)
            assert s2.verify_integrity()["all_ok"] is False
            assert s2.get_permissions()["locked"] is True
            assert s2.get_linux()["locked"] is True
            assert s2.get_bphac()["locked"] is True
            assert s2.get_amazon()["locked"] is True
            return "Bản sao thiếu SHA256SUMS → khóa toàn bộ 4 màn hình dữ liệu"

    run_check(results, "SHA-256 toàn bộ thư mục evidence", test_sha256)
    run_check(results, "Quyền (M0/M1) & loại trừ UNKNOWN", test_permissions)
    run_check(results, "Linux log nguyên văn & ACL chưa xác minh", test_linux)
    run_check(results, "BPHAC chính (20%), 128 đổi dấu & bootstrap 7 ngày", test_bphac_primary)
    run_check(results, "BPHAC phân tích bổ sung (15%) ẩn kiểm định chính", test_bphac_supplementary)
    run_check(results, "Amazon điểm lưu (20%)", test_amazon)
    run_check(results, "Bản sao thiếu tệp amazon_scores.csv", test_missing_file_copy)
    run_check(results, "Bản sao sửa băm linux.log", test_tampered_hash_copy)
    run_check(results, "Bản sao thiếu SHA256SUMS", test_missing_sha256sums)

    passed = sum(1 for r in results if r["passed"])
    total = len(results)
    payload = {
        "ran_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "evidence_dir": str(EVIDENCE_DIR),
        "passed": passed,
        "total": total,
        "all_passed": passed == total,
        "results": results,
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# Kết quả kiểm thử đối chiếu DT015",
        "",
        f"- Thời điểm chạy kiểm thử (UTC): `{payload['ran_at_utc']}`",
        f"- Thư mục kiểm tra (chỉ đọc): `{EVIDENCE_DIR}`",
        f"- Kết quả: **{passed}/{total} PASS**",
        "",
        "| STT | Hạng mục kiểm thử | Trạng thái | Chi tiết thực tế |",
        "| --- | --- | --- | --- |",
    ]
    for i, r in enumerate(results, start=1):
        st = "PASS" if r["passed"] else "FAIL"
        lines.append(f"| {i} | {r['name']} | **{st}** | {r['detail']} |")
    lines.append("")
    lines.append("> Ghi chú: Mọi con số được tính trực tiếp từ tệp nguồn trong `evidence`; các mốc đối chiếu chỉ dùng cho kiểm thử, không làm dữ liệu dự phòng.")
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
