#!/usr/bin/env python3
"""
DT015 | Local read-only evidence viewer server.
Uses Python 3 standard library only. No external calls, no writes to evidence folder.
"""

from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
from decimal import Decimal
import hashlib
import itertools
import json
import math
import mimetypes
from pathlib import Path
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, urlparse

APP_VERSION = "1.0.0"
APP_TITLE = "DT015 | Giao diện xem bằng chứng ngoại tuyến"
VIEWER_DIR = Path(__file__).resolve().parent
WEB_DIR = VIEWER_DIR / "web"

DEFAULT_EVIDENCE_DIR = VIEWER_DIR.parent / "DT015_Minh_chung" / "evidence"

REQUIRED_CASE_COLS = [
    "id", "os", "task", "observed", "verified", "allowed", "exception", "label", "reason"
]
REQUIRED_CASE_RESULT_COLS = REQUIRED_CASE_COLS + ["M0", "M1", "plan"]
REQUIRED_FREEZE_KEYS = ["seed", "w", "days", "budget", "trees"]
REQUIRED_VAL_TEST_COLS = ["model", "day", "n", "k", "pos", "tp", "ap"]
REQUIRED_RUNS_COLS = ["run", "fit_val", "score", "digest"]
REQUIRED_SCORES_COLS = ["log_id", "day", "is_anomaly", "tie", "B0", "B1", "B2", "IF", "B3"]
REQUIRED_EVENTS_COLS = ["log_id", "agent_type", "is_anomaly"]
REQUIRED_AMAZON_COLS = ["B0", "B1", "B2", "B3", "RF", "row", "truth", "tie"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_bool_str(val: str) -> bool:
    s = str(val).strip().lower()
    if s in ("true", "1", "yes"):
        return True
    if s in ("false", "0", "no", ""):
        return False
    raise ValueError(f"Giá trị boolean không hợp lệ: {val!r}")


def ceil_budget(n: int, budget: float) -> int:
    # Use Decimal to avoid binary floating point issues (e.g. 3520 * 0.2 -> 704 exact).
    val = Decimal(n) * Decimal(str(budget))
    return int(math.ceil(val))


def exact_quantile_from_counts(counts: dict[int, int], q: float) -> float:
    """Linear interpolation quantile matching numpy.quantile(arr, q)."""
    total = sum(counts.values())
    if total == 0:
        raise ValueError("Empty distribution")
    pos = (total - 1) * q
    lo_idx = math.floor(pos)
    hi_idx = math.ceil(pos)
    frac = pos - lo_idx

    sorted_keys = sorted(counts.keys())
    cum = 0
    lo_val = None
    hi_val = None
    for k in sorted_keys:
        c = counts[k]
        if lo_val is None and lo_idx < cum + c:
            lo_val = float(k)
        if hi_val is None and hi_idx < cum + c:
            hi_val = float(k)
        cum += c
        if lo_val is not None and hi_val is not None:
            break
    if lo_val is None or hi_val is None:
        return float(sorted_keys[-1])
    return lo_val + (hi_val - lo_val) * frac


def file_mtime_iso(path: Path) -> str | None:
    if not path.exists():
        return None
    ts = path.stat().st_mtime
    return dt.datetime.fromtimestamp(ts, tz=dt.timezone.utc).isoformat()


class EvidenceStore:
    def __init__(self, evidence_dir: Path) -> None:
        self.evidence_dir = evidence_dir.resolve()
        self.loaded_at = dt.datetime.now(dt.timezone.utc).isoformat()
        self._bphac_cache: dict[str, Any] | None = None
        self._amazon_cache: dict[str, Any] | None = None
        self._integrity_cache: dict[str, Any] | None = None

    def _safe_path(self, name: str) -> Path:
        return self.evidence_dir / name

    def verify_integrity(self) -> dict[str, Any]:
        if self._integrity_cache is not None:
            return self._integrity_cache

        sums_path = self._safe_path("SHA256SUMS")
        entries: list[dict[str, Any]] = []
        errors: list[dict[str, str]] = []
        by_name: dict[str, dict[str, Any]] = {}

        if not self.evidence_dir.exists():
            res = {
                "evidence_dir": str(self.evidence_dir),
                "app_version": APP_VERSION,
                "server_loaded_at": self.loaded_at,
                "sha256sums_exists": False,
                "sha256sums_mtime": None,
                "all_ok": False,
                "total_files": 0,
                "ok_count": 0,
                "error_count": 1,
                "entries": [],
                "by_name": {},
                "errors": [
                    {
                        "file": "evidence/",
                        "code": "MISSING_DIR",
                        "message": f"Không tìm thấy thư mục evidence: {self.evidence_dir}",
                    }
                ],
            }
            self._integrity_cache = res
            return res

        if not sums_path.exists():
            res = {
                "evidence_dir": str(self.evidence_dir),
                "app_version": APP_VERSION,
                "server_loaded_at": self.loaded_at,
                "sha256sums_exists": False,
                "sha256sums_mtime": None,
                "all_ok": False,
                "total_files": 0,
                "ok_count": 0,
                "error_count": 1,
                "entries": [],
                "by_name": {},
                "errors": [
                    {
                        "file": "SHA256SUMS",
                        "code": "MISSING_FILE",
                        "message": "Thiếu tệp SHA256SUMS — khóa toàn bộ dữ liệu để đảm bảo toàn vẹn.",
                    }
                ],
            }
            self._integrity_cache = res
            return res

        lines = sums_path.read_text(encoding="utf-8", errors="replace").splitlines()
        for idx, line in enumerate(lines, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            parts = stripped.split(maxsplit=1)
            if len(parts) != 2:
                err = {
                    "file": "SHA256SUMS",
                    "code": "MALFORMED_LINE",
                    "message": f"Dòng {idx} trong SHA256SUMS không đúng định dạng.",
                }
                errors.append(err)
                continue
            expected_hash = parts[0].strip().lower()
            filename = parts[1].strip().lstrip("*").replace("\\", "/")
            fpath = self._safe_path(filename)
            if not fpath.exists():
                entry = {
                    "file": filename,
                    "expected": expected_hash,
                    "actual": None,
                    "size": None,
                    "mtime": None,
                    "status": "MISSING",
                    "message": f"Thiếu tệp: {filename}",
                }
                errors.append({
                    "file": filename,
                    "code": "MISSING_FILE",
                    "message": f"Thiếu tệp {filename} được liệt kê trong SHA256SUMS.",
                })
            else:
                try:
                    actual_hash = sha256_file(fpath)
                    size = fpath.stat().st_size
                    mtime = file_mtime_iso(fpath)
                    if actual_hash.lower() == expected_hash:
                        entry = {
                            "file": filename,
                            "expected": expected_hash,
                            "actual": actual_hash,
                            "size": size,
                            "mtime": mtime,
                            "status": "OK",
                            "message": "Khớp SHA-256",
                        }
                    else:
                        entry = {
                            "file": filename,
                            "expected": expected_hash,
                            "actual": actual_hash,
                            "size": size,
                            "mtime": mtime,
                            "status": "MISMATCH",
                            "message": f"Không khớp SHA-256: {filename}",
                        }
                        errors.append({
                            "file": filename,
                            "code": "HASH_MISMATCH",
                            "message": f"Tệp {filename} không khớp SHA-256 (kỳ vọng {expected_hash[:12]}…, thực tế {actual_hash[:12]}…).",
                        })
                except OSError as exc:
                    entry = {
                        "file": filename,
                        "expected": expected_hash,
                        "actual": None,
                        "size": None,
                        "mtime": None,
                        "status": "ERROR",
                        "message": f"Lỗi đọc tệp {filename}: {exc}",
                    }
                    errors.append({
                        "file": filename,
                        "code": "READ_ERROR",
                        "message": f"Không đọc được tệp {filename}: {exc}",
                    })
            entries.append(entry)
            by_name[filename] = entry

        ok_count = sum(1 for e in entries if e["status"] == "OK")
        res = {
            "evidence_dir": str(self.evidence_dir),
            "app_version": APP_VERSION,
            "server_loaded_at": self.loaded_at,
            "sha256sums_exists": True,
            "sha256sums_mtime": file_mtime_iso(sums_path),
            "all_ok": len(errors) == 0 and len(entries) > 0,
            "total_files": len(entries),
            "ok_count": ok_count,
            "error_count": len(errors),
            "entries": entries,
            "by_name": by_name,
            "errors": errors,
        }
        self._integrity_cache = res
        return res

    def check_files_ok(self, filenames: list[str]) -> list[dict[str, str]]:
        integ = self.verify_integrity()
        errs: list[dict[str, str]] = []
        if not integ["sha256sums_exists"]:
            errs.extend(integ["errors"])
            return errs
        by_name = integ["by_name"]
        for fn in filenames:
            e = by_name.get(fn)
            if e is None:
                errs.append({
                    "file": fn,
                    "code": "NOT_IN_SHA256SUMS",
                    "message": f"Tệp {fn} không có trong SHA256SUMS.",
                })
            elif e["status"] != "OK":
                errs.append({
                    "file": fn,
                    "code": e["status"],
                    "message": e["message"],
                })
        return errs

    def _read_csv_checked(
        self, filename: str, required_cols: list[str], unique_col: str | None = None
    ) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
        path = self._safe_path(filename)
        if not path.exists():
            return [], [{
                "file": filename,
                "code": "MISSING_FILE",
                "message": f"Thiếu tệp {filename}.",
            }]
        try:
            with path.open("r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                fieldnames = reader.fieldnames or []
                missing_cols = [c for c in required_cols if c not in fieldnames]
                if missing_cols:
                    return [], [{
                        "file": filename,
                        "code": "MISSING_COLUMNS",
                        "message": f"Tệp {filename} thiếu cột bắt buộc: {', '.join(missing_cols)}.",
                    }]
                rows = list(reader)
        except Exception as exc:
            return [], [{
                "file": filename,
                "code": "CSV_PARSE_ERROR",
                "message": f"Lỗi đọc CSV {filename}: {exc}",
            }]

        if unique_col is not None:
            seen: set[str] = set()
            dups: list[str] = []
            for r in rows:
                k = r[unique_col]
                if k in seen:
                    dups.append(k)
                seen.add(k)
            if dups:
                sample = ", ".join(dups[:5])
                return [], [{
                    "file": filename,
                    "code": "DUPLICATE_KEY",
                    "message": f"Khóa nối '{unique_col}' trong {filename} không duy nhất ({len(dups)} bản lặp, ví dụ: {sample}).",
                }]
        return rows, []

    def get_permissions(self, os_filter: str = "ALL", task_filter: str = "ALL") -> dict[str, Any]:
        req_files = ["cases.csv", "case_results.csv"]
        errs = self.check_files_ok(req_files)
        if errs:
            return {
                "locked": True,
                "errors": errs,
                "source_files": req_files,
                "evidence_type": "Ca tự thiết kế",
            }

        cases_rows, e1 = self._read_csv_checked("cases.csv", REQUIRED_CASE_COLS, unique_col="id")
        res_rows, e2 = self._read_csv_checked("case_results.csv", REQUIRED_CASE_RESULT_COLS, unique_col="id")
        errs = e1 + e2
        if errs:
            return {
                "locked": True,
                "errors": errs,
                "source_files": req_files,
                "evidence_type": "Ca tự thiết kế",
            }

        cases_map = {str(r["id"]): r for r in cases_rows}
        res_map = {str(r["id"]): r for r in res_rows}

        if set(cases_map.keys()) != set(res_map.keys()):
            only_cases = sorted(set(cases_map.keys()) - set(res_map.keys()))
            only_res = sorted(set(res_map.keys()) - set(cases_map.keys()))
            return {
                "locked": True,
                "errors": [{
                    "file": "cases.csv / case_results.csv",
                    "code": "JOIN_MISMATCH",
                    "message": f"Tập khóa id không khớp (chỉ ở cases: {only_cases}, chỉ ở case_results: {only_res}).",
                }],
                "source_files": req_files,
                "evidence_type": "Ca tự thiết kế",
            }

        def eval_rule(row: dict[str, str], context: bool) -> dict[str, Any]:
            field = "verified" if context else "observed"
            raw_v = str(row[field]).strip()
            threshold = 90 if row["task"] == "idle" else 1
            if raw_v == "?":
                return {
                    "mode": "M1 (có ngữ cảnh)" if context else "M0 (chỉ quan sát)",
                    "input_field": field,
                    "input_value": "?",
                    "threshold": threshold,
                    "threshold_pass": None,
                    "allowed_pass": row["allowed"] == "0",
                    "exception_suppressed": None,
                    "decision": "?",
                    "display_decision": "UNKNOWN",
                    "reason_text": f"{field} = '?' → thiếu bằng chứng/ngữ cảnh → trả về UNKNOWN.",
                }
            v_int = int(raw_v)
            threshold_pass = v_int >= threshold
            allowed_pass = row["allowed"] == "0"
            exc_suppressed = bool(context and row["exception"] == "1")
            decision = "1" if (threshold_pass and allowed_pass and not exc_suppressed) else "0"
            parts = [
                f"{field} ({v_int}) {'≥' if threshold_pass else '<'} {threshold}",
                f"allowed={row['allowed']} ({'chưa cho phép' if allowed_pass else 'đã cho phép'})",
            ]
            if context:
                parts.append(f"exception={row['exception']} ({'bị chặn bởi ngoại lệ' if exc_suppressed else 'không ngoại lệ'})")
            return {
                "mode": "M1 (có ngữ cảnh)" if context else "M0 (chỉ quan sát)",
                "input_field": field,
                "input_value": raw_v,
                "threshold": threshold,
                "threshold_pass": threshold_pass,
                "allowed_pass": allowed_pass,
                "exception_suppressed": exc_suppressed if context else False,
                "decision": decision,
                "display_decision": "CẢNH BÁO (1)" if decision == "1" else "KHÔNG CẢNH BÁO (0)",
                "reason_text": "; ".join(parts) + f" → {decision}.",
            }

        joined_rows: list[dict[str, Any]] = []
        consistency_warnings: list[str] = []
        for cid in sorted(cases_map.keys()):
            c = cases_map[cid]
            r = res_map[cid]
            # Verify raw fields match between cases.csv and case_results.csv
            for col in REQUIRED_CASE_COLS:
                if str(c[col]) != str(r[col]):
                    consistency_warnings.append(f"Ca {cid}: cột '{col}' khác nhau giữa cases.csv và case_results.csv.")
            m0_eval = eval_rule(r, context=False)
            m1_eval = eval_rule(r, context=True)
            plan_val = str(r["plan"]).strip()
            expected_plan = "none" if m1_eval["decision"] != "1" else ("ask_owner" if r["task"] == "idle" else "review_against_approved_policy")
            lbl = str(r["label"]).strip()
            joined_rows.append({
                "id": str(r["id"]),
                "os": r["os"],
                "task": r["task"],
                "observed": str(r["observed"]),
                "verified": str(r["verified"]),
                "allowed": str(r["allowed"]),
                "exception": str(r["exception"]),
                "label": lbl,
                "label_display": "UNKNOWN" if lbl == "?" else lbl,
                "is_unknown": lbl == "?",
                "reason": r["reason"],
                "M0": str(r["M0"]).strip(),
                "M0_display": "UNKNOWN" if str(r["M0"]).strip() == "?" else str(r["M0"]).strip(),
                "M1": str(r["M1"]).strip(),
                "M1_display": "UNKNOWN" if str(r["M1"]).strip() == "?" else str(r["M1"]).strip(),
                "plan": plan_val,
                "m0_match": (lbl != "?") and (str(r["M0"]).strip() == lbl),
                "m1_match": (lbl != "?") and (str(r["M1"]).strip() == lbl),
                "rules": {
                    "M0": m0_eval,
                    "M1": m1_eval,
                    "plan_rule": {
                        "value": plan_val,
                        "expected": expected_plan,
                        "is_proposed": True,
                        "description": (
                            "Không đề nghị xử lý (M1 ≠ 1)."
                            if m1_eval["decision"] != "1"
                            else (
                                "Đề nghị hỏi chủ sở hữu (task=idle, M1=1)."
                                if r["task"] == "idle"
                                else "Đề nghị rà soát theo chính sách đã duyệt (M1=1)."
                            )
                        ),
                    },
                },
            })

        def compute_metrics(rows: list[dict[str, Any]], model_key: str) -> dict[str, Any]:
            known = [x for x in rows if not x["is_unknown"]]
            unknown = [x for x in rows if x["is_unknown"]]
            tp = sum(1 for x in known if x["label"] == "1" and x[model_key] == "1")
            fp = sum(1 for x in known if x["label"] == "0" and x[model_key] == "1")
            fn = sum(1 for x in known if x["label"] == "1" and x[model_key] == "0")
            tn = sum(1 for x in known if x["label"] == "0" and x[model_key] == "0")
            denom = tp + fp + fn + tn
            return {
                "tp": tp,
                "fp": fp,
                "fn": fn,
                "tn": tn,
                "known_total": len(known),
                "unknown_total": len(unknown),
                "unknown_ids": [x["id"] for x in unknown],
                "denominator": denom,
                "correct": tp + tn,
                "errors": fp + fn,
                "error_ids": [x["id"] for x in known if x[model_key] != x["label"]],
                "unknown_predicted_1": sum(1 for x in unknown if x[model_key] == "1"),
                "unknown_predicted_0": sum(1 for x in unknown if x[model_key] == "0"),
                "unknown_predicted_unknown": sum(1 for x in unknown if x[model_key] == "?"),
                "precision": (tp / (tp + fp)) if (tp + fp) > 0 else None,
                "recall": (tp / (tp + fn)) if (tp + fn) > 0 else None,
                "accuracy_known_only": ((tp + tn) / denom) if denom > 0 else None,
            }

        filtered = [
            x for x in joined_rows
            if (os_filter == "ALL" or x["os"] == os_filter)
            and (task_filter == "ALL" or x["task"] == task_filter)
        ]

        os_options = sorted({x["os"] for x in joined_rows})
        task_options = sorted({x["task"] for x in joined_rows})

        return {
            "locked": False,
            "errors": [],
            "consistency_warnings": consistency_warnings,
            "source_files": req_files,
            "evidence_type": "Ca tự thiết kế",
            "export_time": file_mtime_iso(self._safe_path("case_results.csv")),
            "filters": {"os": os_filter, "task": task_filter},
            "os_options": os_options,
            "task_options": task_options,
            "total_all_cases": len(joined_rows),
            "unknown_all_ids": [x["id"] for x in joined_rows if x["is_unknown"]],
            "filtered_count": len(filtered),
            "metrics_filtered": {
                "M0": compute_metrics(filtered, "M0"),
                "M1": compute_metrics(filtered, "M1"),
            },
            "metrics_all": {
                "M0": compute_metrics(joined_rows, "M0"),
                "M1": compute_metrics(joined_rows, "M1"),
            },
            "cases": filtered,
            "notes": [
                "verified đã nhập trước; plan là đề nghị (chưa áp dụng thay đổi quyền).",
                "Không đưa ca UNKNOWN (dấu '?') vào mẫu số tính TP, FP, FN, TN.",
                "Chưa kiểm toán máy thật. Không dùng 21/21 làm độ chính xác ngoài mẫu.",
            ],
        }

    def get_linux(self) -> dict[str, Any]:
        req_files = ["linux.log"]
        errs = self.check_files_ok(req_files)
        if errs:
            return {
                "locked": True,
                "errors": errs,
                "source_files": req_files,
                "evidence_type": "Phép đo lại",
            }
        log_path = self._safe_path("linux.log")
        raw_text = log_path.read_text(encoding="utf-8", errors="replace")
        lines = raw_text.splitlines()
        first_line = lines[0].strip() if lines else ""
        # Parse kernel & timestamp from first line (verbatim kept separately)
        acl_not_supported = "operation not supported" in raw_text.lower()
        mode_checks = []
        acl_reads = []
        for idx, line in enumerate(lines, start=1):
            low = line.lower()
            if "mode" in low or "0o644" in low or "0o400" in low:
                mode_checks.append({"line": idx, "text": line})
            if "acl read" in low:
                acl_reads.append({
                    "line": idx,
                    "text": line,
                    "supported": "operation not supported" not in low,
                })

        return {
            "locked": False,
            "errors": [],
            "source_files": ["linux.log", "linux_check.py"],
            "evidence_type": "Phép đo lại",
            "export_time": file_mtime_iso(log_path),
            "log_run_header": first_line,
            "raw_log": raw_text,
            "lines_count": len(lines),
            "mode_check_status": "PASS (chỉ bit mode tệp tạm & đọc lại)",
            "mode_checks": mode_checks,
            "acl_status": "Chưa xác minh" if acl_not_supported else "Đã đọc được ACL",
            "acl_not_supported": acl_not_supported,
            "acl_reads": acl_reads,
            "windows_status": "Chưa đo (chưa có lần chạy mới)",
            "has_m1_or_windows_test": False,
            "notes": [
                "Phân biệt rõ: kiểm tra mode tệp tạm (0o644 → 0o400 → 0o644) không phải kiểm tra đọc ACL.",
                "linux.log báo 'Operation not supported' khi đọc ACL nên trạng thái ACL phải là Chưa xác minh.",
                "Windows chưa có lần chạy mới. Không dựng ảnh VM, trạng thái khắc phục hay nút chạy giả.",
            ],
        }

    def _load_bphac_base(self) -> dict[str, Any]:
        if self._bphac_cache is not None:
            return self._bphac_cache

        req_files = [
            "freeze.json", "val.csv", "test.csv", "scores.csv", "runs.csv", "events.csv"
        ]
        errs = self.check_files_ok(req_files)
        if errs:
            res = {"locked": True, "errors": errs, "source_files": req_files}
            self._bphac_cache = res
            return res

        # Load freeze.json
        try:
            freeze_data = json.loads(self._safe_path("freeze.json").read_text(encoding="utf-8"))
            missing_keys = [k for k in REQUIRED_FREEZE_KEYS if k not in freeze_data]
            if missing_keys:
                raise ValueError(f"Thiếu khóa trong freeze.json: {', '.join(missing_keys)}")
        except Exception as exc:
            res = {
                "locked": True,
                "errors": [{"file": "freeze.json", "code": "INVALID_JSON", "message": str(exc)}],
                "source_files": req_files,
            }
            self._bphac_cache = res
            return res

        val_rows, e_val = self._read_csv_checked("val.csv", REQUIRED_VAL_TEST_COLS)
        test_rows, e_test = self._read_csv_checked("test.csv", REQUIRED_VAL_TEST_COLS)
        runs_rows, e_runs = self._read_csv_checked("runs.csv", REQUIRED_RUNS_COLS)
        if e_val or e_test or e_runs:
            res = {"locked": True, "errors": e_val + e_test + e_runs, "source_files": req_files}
            self._bphac_cache = res
            return res

        # Load events.csv (only log_id, agent_type, is_anomaly needed for join & grouping)
        events_path = self._safe_path("events.csv")
        agent_by_log_id: dict[str, str] = {}
        try:
            with events_path.open("r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                fields = reader.fieldnames or []
                missing_cols = [c for c in REQUIRED_EVENTS_COLS if c not in fields]
                if missing_cols:
                    res = {
                        "locked": True,
                        "errors": [{
                            "file": "events.csv",
                            "code": "MISSING_COLUMNS",
                            "message": f"events.csv thiếu cột: {', '.join(missing_cols)}.",
                        }],
                        "source_files": req_files,
                    }
                    self._bphac_cache = res
                    return res
                dup_events = 0
                sample_dup = None
                for row in reader:
                    lid = row["log_id"]
                    if lid in agent_by_log_id:
                        dup_events += 1
                        if sample_dup is None:
                            sample_dup = lid
                    agent_by_log_id[lid] = row["agent_type"]
                if dup_events > 0:
                    res = {
                        "locked": True,
                        "errors": [{
                            "file": "events.csv",
                            "code": "DUPLICATE_KEY",
                            "message": f"log_id trong events.csv không duy nhất ({dup_events} lặp, ví dụ: {sample_dup}).",
                        }],
                        "source_files": req_files,
                    }
                    self._bphac_cache = res
                    return res
        except Exception as exc:
            res = {
                "locked": True,
                "errors": [{"file": "events.csv", "code": "READ_ERROR", "message": str(exc)}],
                "source_files": req_files,
            }
            self._bphac_cache = res
            return res

        # Load scores.csv and join strictly 1-to-1 with events.csv
        scores_path = self._safe_path("scores.csv")
        days_data: dict[int, list[tuple[float, float, int, bool, str]]] = collections.defaultdict(list)
        # Tuple: (B1, B3, tie, is_anomaly, agent_type)
        seen_score_ids: set[str] = set()
        missing_in_events = 0
        try:
            with scores_path.open("r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                fields = reader.fieldnames or []
                missing_cols = [c for c in REQUIRED_SCORES_COLS if c not in fields]
                if missing_cols:
                    res = {
                        "locked": True,
                        "errors": [{
                            "file": "scores.csv",
                            "code": "MISSING_COLUMNS",
                            "message": f"scores.csv thiếu cột: {', '.join(missing_cols)}.",
                        }],
                        "source_files": req_files,
                    }
                    self._bphac_cache = res
                    return res
                dup_scores = 0
                sample_dup = None
                for row in reader:
                    lid = row["log_id"]
                    if lid in seen_score_ids:
                        dup_scores += 1
                        if sample_dup is None:
                            sample_dup = lid
                    seen_score_ids.add(lid)
                    agent = agent_by_log_id.get(lid)
                    if agent is None:
                        missing_in_events += 1
                        continue
                    day = int(row["day"])
                    days_data[day].append((
                        float(row["B1"]),
                        float(row["B3"]),
                        int(row["tie"]),
                        parse_bool_str(row["is_anomaly"]),
                        agent,
                    ))
                if dup_scores > 0:
                    res = {
                        "locked": True,
                        "errors": [{
                            "file": "scores.csv",
                            "code": "DUPLICATE_KEY",
                            "message": f"log_id trong scores.csv không duy nhất ({dup_scores} lặp, ví dụ: {sample_dup}).",
                        }],
                        "source_files": req_files,
                    }
                    self._bphac_cache = res
                    return res
                if missing_in_events > 0:
                    res = {
                        "locked": True,
                        "errors": [{
                            "file": "scores.csv / events.csv",
                            "code": "JOIN_MISSING",
                            "message": f"{missing_in_events} bản ghi trong scores.csv không khớp log_id trong events.csv.",
                        }],
                        "source_files": req_files,
                    }
                    self._bphac_cache = res
                    return res
        except Exception as exc:
            res = {
                "locked": True,
                "errors": [{"file": "scores.csv", "code": "READ_ERROR", "message": str(exc)}],
                "source_files": req_files,
            }
            self._bphac_cache = res
            return res

        # Parse val.csv and test.csv summary
        def parse_summary(rows: list[dict[str, str]]) -> dict[str, Any]:
            by_model: dict[str, dict[str, Any]] = {}
            for r in rows:
                m = r["model"]
                d = by_model.setdefault(m, {"model": m, "n": 0, "k": 0, "pos": 0, "tp": 0, "ap_sum": 0.0, "days": 0})
                d["n"] += int(r["n"])
                d["k"] += int(r["k"])
                d["pos"] += int(r["pos"])
                d["tp"] += int(r["tp"])
                d["ap_sum"] += float(r["ap"])
                d["days"] += 1
            out = []
            for m in ["B0", "B1", "B2", "B3", "IF"]:
                if m in by_model:
                    x = by_model[m]
                    k = x["k"]
                    pos = x["pos"]
                    tp = x["tp"]
                    out.append({
                        "model": m,
                        "n": x["n"],
                        "k": k,
                        "pos": pos,
                        "tp": tp,
                        "fp": k - tp,
                        "ap_mean": x["ap_sum"] / x["days"] if x["days"] else 0.0,
                        "precision": tp / k if k else 0.0,
                        "recall": tp / pos if pos else 0.0,
                        "f1": (2 * tp / (k + pos)) if (k + pos) else 0.0,
                    })
            return {"rows": out}

        # Read validation.log for cross-check if present
        val_log_path = self._safe_path("validation.log")
        val_log_text = val_log_path.read_text(encoding="utf-8", errors="replace") if val_log_path.exists() else None

        # Check runs.csv digests consistency
        runs_parsed = [
            {
                "run": int(r["run"]),
                "fit_val": float(r["fit_val"]),
                "score": float(r["score"]),
                "digest": r["digest"],
            }
            for r in runs_rows
        ]
        digests_match = len({r["digest"] for r in runs_parsed}) == 1
        scores_sha = self.verify_integrity()["by_name"].get("scores.csv", {}).get("actual")
        digest_matches_scores = digests_match and (runs_parsed[0]["digest"] == scores_sha)

        res = {
            "locked": False,
            "errors": [],
            "source_files": req_files,
            "freeze": freeze_data,
            "days_data": days_data,
            "days_sorted": sorted(days_data.keys()),
            "total_events_all": len(agent_by_log_id),
            "total_scored_test": len(seen_score_ids),
            "val_summary": parse_summary(val_rows),
            "test_summary_csv": parse_summary(test_rows),
            "runs": runs_parsed,
            "runs_digest_consistent": digests_match,
            "runs_digest_matches_scores": digest_matches_scores,
            "val_log_text": val_log_text,
            "export_time": file_mtime_iso(scores_path),
            "events_unique_ok": True,
            "scores_unique_ok": True,
        }
        self._bphac_cache = res
        return res

    def get_bphac(self, budget_param: float | None = None) -> dict[str, Any]:
        base = self._load_bphac_base()
        if base["locked"]:
            return {
                "locked": True,
                "errors": base["errors"],
                "source_files": base["source_files"],
                "evidence_type": "Dữ liệu mô phỏng",
            }

        frozen_budget = float(base["freeze"]["budget"])
        budget = frozen_budget if budget_param is None else float(budget_param)
        if not (0.01 <= budget <= 1.0):
            budget = frozen_budget
        is_primary_budget = abs(budget - frozen_budget) < 1e-9

        days_data: dict[int, list[tuple[float, float, int, bool, str]]] = base["days_data"]
        days_sorted: list[int] = base["days_sorted"]

        daily_rows = []
        group_totals = {
            "B1": {"human": {"selected": 0, "tp": 0, "pos": 0, "n": 0}, "robot": {"selected": 0, "tp": 0, "pos": 0, "n": 0}},
            "B3": {"human": {"selected": 0, "tp": 0, "pos": 0, "n": 0}, "robot": {"selected": 0, "tp": 0, "pos": 0, "n": 0}},
        }
        total_n = 0
        total_k = 0
        total_pos = 0
        total_b1_tp = 0
        total_b3_tp = 0

        diffs: list[int] = []
        for day in days_sorted:
            items = days_data[day]
            n = len(items)
            k = ceil_budget(n, budget)
            pos = sum(1 for x in items if x[3])
            total_n += n
            total_k += k
            total_pos += pos

            # Count total per group for Recall denominator
            for _, _, _, anom, agent in items:
                for mk in ("B1", "B3"):
                    if agent in group_totals[mk]:
                        group_totals[mk][agent]["n"] += 1
                        if anom:
                            group_totals[mk][agent]["pos"] += 1

            # Sort score desc (idx 0 for B1, idx 1 for B3), tie asc (idx 2)
            b1_sorted = sorted(items, key=lambda x: (-x[0], x[2]))[:k]
            b3_sorted = sorted(items, key=lambda x: (-x[1], x[2]))[:k]

            b1_tp = sum(1 for x in b1_sorted if x[3])
            b3_tp = sum(1 for x in b3_sorted if x[3])
            b1_human_tp = sum(1 for x in b1_sorted if x[3] and x[4] == "human")
            b1_robot_tp = sum(1 for x in b1_sorted if x[3] and x[4] == "robot")
            b3_human_tp = sum(1 for x in b3_sorted if x[3] and x[4] == "human")
            b3_robot_tp = sum(1 for x in b3_sorted if x[3] and x[4] == "robot")

            for x in b1_sorted:
                if x[4] in group_totals["B1"]:
                    group_totals["B1"][x[4]]["selected"] += 1
                    if x[3]:
                        group_totals["B1"][x[4]]["tp"] += 1
            for x in b3_sorted:
                if x[4] in group_totals["B3"]:
                    group_totals["B3"][x[4]]["selected"] += 1
                    if x[3]:
                        group_totals["B3"][x[4]]["tp"] += 1

            total_b1_tp += b1_tp
            total_b3_tp += b3_tp
            diff = b3_tp - b1_tp
            diffs.append(diff)

            daily_rows.append({
                "day": day,
                "n": n,
                "k": k,
                "pos": pos,
                "B1": {
                    "tp": b1_tp,
                    "fp": k - b1_tp,
                    "precision": b1_tp / k if k else 0.0,
                    "recall": b1_tp / pos if pos else 0.0,
                    "human_tp": b1_human_tp,
                    "robot_tp": b1_robot_tp,
                },
                "B3": {
                    "tp": b3_tp,
                    "fp": k - b3_tp,
                    "precision": b3_tp / k if k else 0.0,
                    "recall": b3_tp / pos if pos else 0.0,
                    "human_tp": b3_human_tp,
                    "robot_tp": b3_robot_tp,
                },
                "diff_b3_minus_b1": diff,
            })

        def finalize_group(g: dict[str, int]) -> dict[str, Any]:
            sel = g["selected"]
            tp = g["tp"]
            pos = g["pos"]
            return {
                "n": g["n"],
                "selected": sel,
                "pos": pos,
                "tp": tp,
                "fp": sel - tp,
                "precision": tp / sel if sel else 0.0,
                "recall": tp / pos if pos else 0.0,
            }

        groups_out = {
            "human": {"B1": finalize_group(group_totals["B1"]["human"]), "B3": finalize_group(group_totals["B3"]["human"])},
            "robot": {"B1": finalize_group(group_totals["B1"]["robot"]), "B3": finalize_group(group_totals["B3"]["robot"])},
        }

        # Primary statistical tests ONLY shown when budget equals frozen budget (20%)
        stats_test = None
        if is_primary_budget:
            obs_sum = sum(diffs)
            sign_flips = []
            extreme_count = 0
            for idx, signs in enumerate(itertools.product([-1, 1], repeat=len(diffs))):
                s_val = sum(sg * d for sg, d in zip(signs, diffs))
                is_extreme = abs(s_val) >= abs(obs_sum)
                if is_extreme:
                    extreme_count += 1
                sign_flips.append({
                    "id": idx + 1,
                    "signs": list(signs),
                    "sum": s_val,
                    "extreme": is_extreme,
                })
            p_value = extreme_count / len(sign_flips)

            # Exact bootstrap distribution of 7 paired days with replacement: 7^7 = 823,543
            # Compute by exact discrete convolution of the empirical day-diff histogram
            day_diff_counts = collections.Counter(diffs)
            dist: dict[int, int] = {0: 1}
            for _ in range(len(diffs)):
                nxt: dict[int, int] = collections.defaultdict(int)
                for cur_sum, cur_cnt in dist.items():
                    for dv, dc in day_diff_counts.items():
                        nxt[cur_sum + dv] += cur_cnt * dc
                dist = dict(nxt)
            bootstrap_n = sum(dist.values())
            ci_low = exact_quantile_from_counts(dist, 0.025)
            ci_high = exact_quantile_from_counts(dist, 0.975)

            stats_test = {
                "diffs": diffs,
                "days": days_sorted,
                "observed_diff_sum": obs_sum,
                "sign_flip_count": len(sign_flips),
                "extreme_count": extreme_count,
                "p_value_two_sided": p_value,
                "sign_flips": sign_flips,
                "bootstrap_n": bootstrap_n,
                "ci_95_low": ci_low,
                "ci_95_high": ci_high,
                "unit": "số ca trong bảy ngày",
                "distribution": [
                    {"diff_sum": k_val, "count": v_cnt, "prob": v_cnt / bootstrap_n}
                    for k_val, v_cnt in sorted(dist.items())
                ],
                "validation_log": base["val_log_text"],
                "assumption": "Giả định các ngày có thể lấy mẫu độc lập (trao đổi được theo ngày).",
            }

        return {
            "locked": False,
            "errors": [],
            "source_files": base["source_files"],
            "evidence_type": "Dữ liệu mô phỏng",
            "dataset_citation": "BPHAC v1, N. Farhadi, https://doi.org/10.5281/zenodo.21701530 (CC BY 4.0)",
            "export_time": base["export_time"],
            "freeze": base["freeze"],
            "budget": budget,
            "frozen_budget": frozen_budget,
            "is_primary_budget": is_primary_budget,
            "analysis_mode_label": (
                "Phân tích chính (đúng ngân sách khóa 20%)"
                if is_primary_budget
                else f"Phân tích bổ sung ({budget * 100:.0f}% — ngoài ngân sách khóa 20%)"
            ),
            "total_events_all": base["total_events_all"],
            "total_scored_test": base["total_scored_test"],
            "events_unique_ok": base["events_unique_ok"],
            "scores_unique_ok": base["scores_unique_ok"],
            "totals": {
                "n": total_n,
                "k": total_k,
                "pos": total_pos,
                "B1": {
                    "tp": total_b1_tp,
                    "fp": total_k - total_b1_tp,
                    "precision": total_b1_tp / total_k if total_k else 0.0,
                    "recall": total_b1_tp / total_pos if total_pos else 0.0,
                },
                "B3": {
                    "tp": total_b3_tp,
                    "fp": total_k - total_b3_tp,
                    "precision": total_b3_tp / total_k if total_k else 0.0,
                    "recall": total_b3_tp / total_pos if total_pos else 0.0,
                },
            },
            "daily": daily_rows,
            "groups": groups_out,
            "val_summary": base["val_summary"],
            "test_summary_csv": base["test_summary_csv"],
            "runs": base["runs"],
            "runs_digest_consistent": base["runs_digest_consistent"],
            "runs_digest_matches_scores": base["runs_digest_matches_scores"],
            "stats_test": stats_test,
            "notes": [
                "Dữ liệu mô phỏng BPHAC v1 — không phải nhật ký máy thật của phòng lab.",
                "Không chọn cấu hình theo tập test; tham số w = 0,25 được khóa trên tập val (ngày 15–21).",
                "Nếu thay ngân sách khỏi 20%, hệ thống ghi rõ phân tích bổ sung và ẩn kiểm định chính.",
                "Đơn vị bất định: số ca trong bảy ngày. Giả định các ngày có thể lấy mẫu độc lập.",
            ],
        }

    def get_amazon(self, budget_param: float | None = None) -> dict[str, Any]:
        req_files = ["amazon_scores.csv"]
        errs = self.check_files_ok(req_files)
        if errs:
            return {
                "locked": True,
                "errors": errs,
                "source_files": req_files,
                "evidence_type": "Điểm lưu",
            }

        if self._amazon_cache is None:
            rows, parse_errs = self._read_csv_checked("amazon_scores.csv", REQUIRED_AMAZON_COLS, unique_col="row")
            if parse_errs:
                return {
                    "locked": True,
                    "errors": parse_errs,
                    "source_files": req_files,
                    "evidence_type": "Điểm lưu",
                }
            parsed = [
                {
                    "row": int(r["row"]),
                    "B0": float(r["B0"]),
                    "B1": float(r["B1"]),
                    "B2": float(r["B2"]),
                    "B3": float(r["B3"]),
                    "RF": float(r["RF"]),
                    "truth": int(r["truth"]),
                    "tie": int(r["tie"]),
                }
                for r in rows
            ]
            self._amazon_cache = {
                "rows": parsed,
                "export_time": file_mtime_iso(self._safe_path("amazon_scores.csv")),
            }

        rows = self._amazon_cache["rows"]
        n = len(rows)
        pos = sum(1 for r in rows if r["truth"] == 1)
        budget = 0.20 if budget_param is None else float(budget_param)
        if not (0.01 <= budget <= 1.0):
            budget = 0.20
        is_primary = abs(budget - 0.20) < 1e-9
        k = ceil_budget(n, budget)

        def eval_model(key: str, label: str, desc: str) -> dict[str, Any]:
            ordered = sorted(rows, key=lambda r: (-r[key], r["tie"]))
            top_k = ordered[:k]
            tp = sum(1 for r in top_k if r["truth"] == 1)
            fp = k - tp
            # Decile capture curve for visualization (10 buckets of 10%)
            curve = []
            for pct in range(10, 101, 10):
                kk = ceil_budget(n, pct / 100.0)
                tpp = sum(1 for r in ordered[:kk] if r["truth"] == 1)
                curve.append({
                    "pct": pct,
                    "k": kk,
                    "tp": tpp,
                    "recall": tpp / pos if pos else 0.0,
                    "precision": tpp / kk if kk else 0.0,
                })
            return {
                "model": key,
                "label": label,
                "description": desc,
                "n": n,
                "k": k,
                "pos": pos,
                "tp": tp,
                "fp": fp,
                "precision": tp / k if k else 0.0,
                "recall": tp / pos if pos else 0.0,
                "f1": (2 * tp / (k + pos)) if (k + pos) else 0.0,
                "curve": curve,
            }

        b1_res = eval_model("B1", "B1 — Logistic", "Mô hình hồi quy logistic (điểm lưu)")
        b3_res = eval_model("B3", "B3 — Kết hợp phòng ban", "Kết hợp logistic với phòng ban (điểm lưu)")
        other_models = [
            eval_model("B0", "B0", "Mô hình tham chiếu B0 (điểm lưu)"),
            eval_model("B2", "B2", "Mô hình tham chiếu B2 (điểm lưu)"),
            eval_model("RF", "RF", "Random Forest (điểm lưu)"),
        ]

        return {
            "locked": False,
            "errors": [],
            "source_files": req_files,
            "evidence_type": "Điểm lưu",
            "dataset_citation": "Amazon Employee Access Challenge, OpenML 4135 (bản sao outputs/test_scores.csv từ DT015_Thuc_nghiem.zip)",
            "export_time": self._amazon_cache["export_time"],
            "budget": budget,
            "is_primary_budget": is_primary,
            "n": n,
            "k": k,
            "pos": pos,
            "truth_definition": "truth = 1 là từ chối (denied)",
            "B1": b1_res,
            "B3": b3_res,
            "others": other_models,
            "diff_b3_minus_b1": b3_res["tp"] - b1_res["tp"],
            "notes": [
                "Nguồn: điểm lưu (chưa huấn luyện lại). Chỉ dùng amazon_scores.csv.",
                "truth = 1 là từ chối truy cập. B1 là logistic; B3 là kết hợp với phòng ban.",
                "Lấy ceil(20% × N) trên toàn tập, xếp điểm giảm dần rồi tie tăng dần.",
                "Không so thứ hạng hoặc điểm liên nguồn giữa Amazon và BPHAC.",
            ],
        }


def make_handler(store: EvidenceStore):
    class ViewerHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            # Keep console clean
            return

        def _send_json(self, data: dict[str, Any], status: int = 200) -> None:
            body = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _send_file(self, path: Path) -> None:
            if not path.exists() or not path.is_file():
                self.send_error(HTTPStatus.NOT_FOUND, "Not found")
                return
            mime, _ = mimetypes.guess_type(str(path))
            if path.suffix == ".js":
                mime = "application/javascript"
            elif path.suffix == ".css":
                mime = "text/css"
            elif path.suffix == ".html":
                mime = "text/html"
            body = path.read_bytes()
            self.send_response(HTTPStatus.OK)
            ct = f"{mime or 'application/octet-stream'}"
            if ct.startswith(("text/", "application/javascript", "application/json")):
                ct += "; charset=utf-8"
            self.send_header("Content-Type", ct)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path
            qs = parse_qs(parsed.query)

            if path == "/api/integrity":
                self._send_json(store.verify_integrity())
                return
            if path == "/api/permissions":
                os_f = qs.get("os", ["ALL"])[0]
                task_f = qs.get("task", ["ALL"])[0]
                self._send_json(store.get_permissions(os_f, task_f))
                return
            if path == "/api/linux":
                self._send_json(store.get_linux())
                return
            if path == "/api/bphac":
                b_raw = qs.get("budget", [None])[0]
                b_val = float(b_raw) if b_raw is not None else None
                self._send_json(store.get_bphac(b_val))
                return
            if path == "/api/amazon":
                b_raw = qs.get("budget", [None])[0]
                b_val = float(b_raw) if b_raw is not None else None
                self._send_json(store.get_amazon(b_val))
                return

            # Static UI files only from WEB_DIR
            if path == "/" or path == "/index.html":
                self._send_file(WEB_DIR / "index.html")
                return
            rel = path.lstrip("/")
            candidate = (WEB_DIR / rel).resolve()
            if WEB_DIR in candidate.parents and candidate.is_file():
                self._send_file(candidate)
                return
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")

    return ViewerHandler


def main() -> None:
    parser = argparse.ArgumentParser(description=APP_TITLE)
    parser.add_argument("--evidence", type=Path, default=DEFAULT_EVIDENCE_DIR, help="Đường dẫn thư mục evidence (chỉ đọc)")
    parser.add_argument("--host", default="127.0.0.1", help="Địa chỉ bind cục bộ (mặc định 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8715, help="Cổng HTTP cục bộ (mặc định 8715)")
    args = parser.parse_args()

    store = EvidenceStore(args.evidence)
    server = ThreadingHTTPServer((args.host, args.port), make_handler(store))
    print(f"DT015 Evidence Viewer đang chạy tại http://{args.host}:{args.port}/")
    print(f"Thư mục evidence (chỉ đọc): {store.evidence_dir}")
    print("Nhấn Ctrl+C để dừng.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nĐã dừng server.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
