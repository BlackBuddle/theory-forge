#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (c) 2026 BlackBuddle
"""Cross-language reference-to-target porting equivalence verifier for /theory-forge v2.0."""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Sequence


def _json_safe(obj: Any) -> Any:
    if isinstance(obj, float):
        if math.isnan(obj):
            return "NaN"
        if math.isinf(obj):
            return "Infinity" if obj > 0 else "-Infinity"
        return obj
    if isinstance(obj, dict):
        return {k: _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    return obj


def _normalize_output(val: Any) -> list[float]:
    if isinstance(val, bool):
        raise ValueError("output must be numeric float or list of floats, not bool")
    if isinstance(val, (int, float)):
        return [float(val)]
    if isinstance(val, (list, tuple)):
        out: list[float] = []
        for item in val:
            if isinstance(item, (list, tuple)):
                out.extend(_normalize_output(item))
            elif isinstance(item, bool):
                raise ValueError("output list elements must be numeric, not bool")
            else:
                out.append(float(item))
        return out
    raise ValueError(f"Unsupported output type: {type(val).__name__}")


def parse_jsonl_text(text: str, source_name: str = "<stream>") -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for line_no, raw_line in enumerate(text.splitlines(), start=1):
        stripped = raw_line.strip()
        if not stripped:
            continue
        try:
            rec = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{source_name}:{line_no}: invalid JSONL ({exc})") from exc
        if not isinstance(rec, dict):
            raise ValueError(f"{source_name}:{line_no}: expected JSON object")
        if "id" not in rec or rec["id"] is None:
            raise ValueError(f"{source_name}:{line_no}: missing required field 'id'")
        if "output" not in rec:
            raise ValueError(f"{source_name}:{line_no}: missing required field 'output'")
        records.append(rec)
    return records


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return parse_jsonl_text(path.read_text(encoding="utf-8"), source_name=str(path))


def _build_inputs_only_jsonl(golden_path: Path) -> str:
    """Strip expected outputs/latencies so --exec targets cannot cheat by echoing golden answers."""
    out_lines: list[str] = []
    for rec in load_jsonl(golden_path):
        stripped: dict[str, Any] = {"id": rec["id"]}
        if "input" in rec:
            stripped["input"] = rec["input"]
        out_lines.append(json.dumps(stripped, ensure_ascii=False))
    return "\n".join(out_lines) + "\n"


def run_target_command(cmd: str, golden_path: Path, timeout: float = 120.0) -> tuple[list[dict[str, Any]] | None, str | None]:
    """Execute target command with inputs-only JSONL (outputs stripped) on stdin or via {golden}."""
    inputs_text = _build_inputs_only_jsonl(golden_path)
    with tempfile.TemporaryDirectory() as tmpdir:
        inputs_file = Path(tmpdir) / "golden_inputs.jsonl"
        inputs_file.write_text(inputs_text, encoding="utf-8")
        inputs_str = str(inputs_file)

        if "{golden}" in cmd:
            if '"{golden}"' in cmd or "'{golden}'" in cmd:
                rendered = cmd.replace("{golden}", inputs_str)
            else:
                quoted = f'"{inputs_str}"' if any(ch.isspace() for ch in inputs_str) else inputs_str
                rendered = cmd.replace("{golden}", quoted)
            stdin_text = None
        else:
            rendered = cmd
            stdin_text = inputs_text

        try:
            proc = subprocess.run(
                rendered,
                shell=True,
                input=stdin_text,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            return (None, f"target command timed out after {timeout:.1f}s")
        except Exception as exc:
            return (None, f"failed to launch target command: {type(exc).__name__}: {exc}")

    if proc.returncode != 0:
        err_tail = (proc.stderr or proc.stdout or "").strip()[-300:]
        return (None, f"target command exited with code {proc.returncode}: {err_tail}")

    try:
        recs = parse_jsonl_text(proc.stdout, source_name="<exec stdout>")
    except ValueError as exc:
        return (None, str(exc))
    return (recs, None)


def compare_records(
    golden_records: Sequence[dict[str, Any]],
    target_records: Sequence[dict[str, Any]],
    *,
    abs_tol: float = 1e-5,
    rel_tol: float = 1e-4,
    q_frac_bits: int | None = None,
    max_lsb: float = 2.0,
    max_latency_ratio: float = 1.5,
) -> dict[str, Any]:
    failed_gates: list[str] = []

    if not golden_records:
        failed_gates.append("KS-EQ-MISSING: golden dataset is empty")

    golden_map: dict[str, dict[str, Any]] = {}
    dup_golden: list[str] = []
    for rec in golden_records:
        rid = str(rec["id"])
        if rid in golden_map:
            dup_golden.append(rid)
        golden_map[rid] = rec

    target_map: dict[str, dict[str, Any]] = {}
    dup_target: list[str] = []
    for rec in target_records:
        rid = str(rec["id"])
        if rid in target_map:
            dup_target.append(rid)
        target_map[rid] = rec

    missing_ids = [rid for rid in golden_map if rid not in target_map]
    extra_ids = [rid for rid in target_map if rid not in golden_map]
    shape_mismatches: list[str] = []

    if dup_golden:
        failed_gates.append(f"KS-EQ-MISSING: duplicate golden id(s): {dup_golden[:5]}")
    if dup_target:
        failed_gates.append(f"KS-EQ-MISSING: duplicate target id(s): {dup_target[:5]}")
    if missing_ids or extra_ids:
        failed_gates.append(
            f"KS-EQ-MISSING: count golden={len(golden_map)} vs target={len(target_map)} "
            f"(missing={missing_ids[:5]}, extra={extra_ids[:5]})"
        )

    matched_ids = [rid for rid in golden_map if rid in target_map]
    nonfinite_ids: list[str] = []
    sq_err_sum = 0.0
    n_elems = 0
    max_abs_err = 0.0
    max_rel_err = 0.0
    worst_id: str | None = None
    golden_lats: list[float] = []
    target_lats: list[float] = []
    missing_target_lats = 0
    tol_breaches = 0

    for rid in matched_ids:
        g_rec = golden_map[rid]
        t_rec = target_map[rid]
        try:
            g_vec = _normalize_output(g_rec["output"])
            t_vec = _normalize_output(t_rec["output"])
        except ValueError as exc:
            shape_mismatches.append(f"{rid} ({exc})")
            continue

        if len(g_vec) != len(t_vec) or not g_vec:
            shape_mismatches.append(f"{rid} (len {len(g_vec)} != {len(t_vec)})")
            continue

        if any(not math.isfinite(x) for x in g_vec) or any(not math.isfinite(x) for x in t_vec):
            nonfinite_ids.append(rid)
            continue

        for g_val, t_val in zip(g_vec, t_vec):
            ae = abs(t_val - g_val)
            denom = max(abs(g_val), abs_tol, 1e-12)
            re = ae / denom
            sq_err_sum += ae * ae
            n_elems += 1
            if ae > abs_tol + rel_tol * abs(g_val):
                tol_breaches += 1
            if ae > max_abs_err:
                max_abs_err = ae
                worst_id = rid
            if re > max_rel_err:
                max_rel_err = re

        g_lat = g_rec.get("latency_ms")
        t_lat = t_rec.get("latency_ms")
        if g_lat is not None:
            if t_lat is None:
                missing_target_lats += 1
            else:
                gf = float(g_lat)
                tf = float(t_lat)
                if not (math.isfinite(gf) and math.isfinite(tf)):
                    nonfinite_ids.append(f"{rid}:latency_ms")
                else:
                    golden_lats.append(gf)
                    target_lats.append(tf)

    if shape_mismatches:
        failed_gates.append(f"KS-EQ-MISSING: output shape mismatch on {len(shape_mismatches)} record(s): {shape_mismatches[:5]}")

    if nonfinite_ids:
        failed_gates.append(f"KS-EQ-NAN: NaN/Inf detected in {len(nonfinite_ids)} record(s): {nonfinite_ids[:5]}")

    rmse = math.sqrt(sq_err_sum / n_elems) if n_elems > 0 else math.nan

    if n_elems > 0 and tol_breaches > 0:
        if max_abs_err > abs_tol:
            failed_gates.append(
                f"KS-EQ-ABS: max_abs_err={max_abs_err:.6g} > abs_tol={abs_tol:.6g} (breaches={tol_breaches}, worst_id={worst_id})"
            )
        if max_rel_err > rel_tol:
            failed_gates.append(
                f"KS-EQ-REL: max_rel_err={max_rel_err:.6g} > rel_tol={rel_tol:.6g} (breaches={tol_breaches})"
            )

    max_lsb_err: float | None = None
    if q_frac_bits is not None and n_elems > 0:
        if q_frac_bits < 0:
            raise ValueError("q_frac_bits must be >= 0")
        max_lsb_err = max_abs_err * (2.0 ** q_frac_bits)
        if max_lsb_err > max_lsb:
            failed_gates.append(
                f"KS-EQ-LSB: max_lsb_err={max_lsb_err:.4f} LSB (Q?.{q_frac_bits}) > limit {max_lsb:.4f} LSB"
            )

    latency_ratio: float | None = None
    golden_mean_lat: float | None = None
    target_mean_lat: float | None = None
    if missing_target_lats > 0:
        failed_gates.append(
            f"KS-EQ-LATENCY: missing latency_ms on {missing_target_lats} target record(s) while golden specifies latency_ms"
        )
    elif golden_lats and target_lats:
        golden_mean_lat = sum(golden_lats) / len(golden_lats)
        target_mean_lat = sum(target_lats) / len(target_lats)
        if golden_mean_lat > 0.0:
            latency_ratio = target_mean_lat / golden_mean_lat
        else:
            latency_ratio = 1.0 if target_mean_lat == 0.0 else math.inf
        if latency_ratio > max_latency_ratio:
            failed_gates.append(
                f"KS-EQ-LATENCY: ratio={latency_ratio:.3f}x "
                f"({target_mean_lat:.3g}ms / {golden_mean_lat:.3g}ms) > limit {max_latency_ratio:.3f}x"
            )

    verdict = "PASS" if not failed_gates else "REJECT"
    result: dict[str, Any] = {
        "verdict": verdict,
        "failed_gates": failed_gates,
        "summary": {
            "n_golden": len(golden_map),
            "n_target": len(target_map),
            "n_matched": len(matched_ids),
            "n_elements": n_elems,
            "max_abs_err": max_abs_err,
            "max_rel_err": max_rel_err,
            "rmse": rmse,
            "worst_id": worst_id,
            "q_frac_bits": q_frac_bits,
            "max_lsb_err": max_lsb_err,
            "golden_mean_latency_ms": golden_mean_lat,
            "target_mean_latency_ms": target_mean_lat,
            "latency_ratio": latency_ratio,
        },
    }
    result["markdown"] = format_markdown(result)
    return result


def format_markdown(result: dict[str, Any]) -> str:
    s = result["summary"]
    lines = [
        f"### Theory Forge Equivalence Check: **{result['verdict']}**",
        f"- **Matched Records**: `{s['n_matched']}` / golden `{s['n_golden']}` / target `{s['n_target']}` (`{s['n_elements']}` scalar elements)",
        f"- **Error Metrics**: `max_abs_err={s['max_abs_err']:.6g}`, `max_rel_err={s['max_rel_err']:.6g}`, `rmse={s['rmse']:.6g}` (worst_id=`{s['worst_id']}`)",
    ]
    if s["max_lsb_err"] is not None:
        lines.append(f"- **Fixed-Point LSB Error (`Q?.{s['q_frac_bits']}`)**: `{s['max_lsb_err']:.4f} LSB`")
    if s["latency_ratio"] is not None:
        lines.append(
            f"- **Latency Ratio**: `{s['latency_ratio']:.3f}x` "
            f"(`{s['target_mean_latency_ms']:.3g}ms` / `{s['golden_mean_latency_ms']:.3g}ms`)"
        )
    if result["failed_gates"]:
        lines.append("- **Failed Equivalence Kill-Switches**:")
        for g in result["failed_gates"]:
            lines.append(f"  - `{g}`")
    return "\n".join(lines)


def run_self_test() -> int:
    golden = [
        {"id": 0, "input": [1.0, 2.0], "output": [1.0, -2.5], "latency_ms": 1.0},
        {"id": 1, "input": [0.5, 0.25], "output": [0.001, 0.0], "latency_ms": 1.0},
        {"id": "k2", "input": [3.0, -1.0], "output": 10.0, "latency_ms": 1.0},
    ]

    # 1. Clean PASS (scalar + vector + Q15 LSB + latency within limits)
    target_ok = [
        {"id": 0, "output": [1.0 + 1e-6, -2.5 - 1e-6], "latency_ms": 1.2},
        {"id": 1, "output": [0.001 + 5e-8, 1e-8], "latency_ms": 1.1},
        {"id": "k2", "output": 10.0 + 2e-6, "latency_ms": 1.2},
    ]
    r_ok = compare_records(golden, target_ok, abs_tol=1e-5, rel_tol=1e-4, q_frac_bits=15, max_lsb=2.0, max_latency_ratio=1.5)
    assert r_ok["verdict"] == "PASS", r_ok

    # 2. KS-EQ-MISSING
    r_miss = compare_records(golden, target_ok[:-1])
    assert r_miss["verdict"] == "REJECT" and any("KS-EQ-MISSING" in g for g in r_miss["failed_gates"]), r_miss

    # 3. KS-EQ-NAN
    target_nan = [
        {"id": 0, "output": [float("nan"), -2.5]},
        {"id": 1, "output": [0.001, 0.0]},
        {"id": "k2", "output": 10.0},
    ]
    r_nan = compare_records(golden, target_nan)
    assert r_nan["verdict"] == "REJECT" and any("KS-EQ-NAN" in g for g in r_nan["failed_gates"]), r_nan

    # 4. KS-EQ-ABS (breaches combined tol on near-zero value g=0.0: abs_err=5e-4 > abs_tol=1e-5)
    target_abs = [
        {"id": 0, "output": [1.0, -2.5], "latency_ms": 1.0},
        {"id": 1, "output": [0.001, 5e-4], "latency_ms": 1.0},
        {"id": "k2", "output": 10.0, "latency_ms": 1.0},
    ]
    r_abs = compare_records(golden, target_abs, abs_tol=1e-5, rel_tol=1e-4)
    assert r_abs["verdict"] == "REJECT" and any("KS-EQ-ABS" in g for g in r_abs["failed_gates"]), r_abs

    # 5. KS-EQ-REL (breaches combined tol on large value g=10.0: abs_err=0.01, rel_err=1e-3 > 1e-4)
    target_rel = [
        {"id": 0, "output": [1.0, -2.5], "latency_ms": 1.0},
        {"id": 1, "output": [0.001, 0.0], "latency_ms": 1.0},
        {"id": "k2", "output": 10.01, "latency_ms": 1.0},
    ]
    r_rel = compare_records(golden, target_rel, abs_tol=1e-5, rel_tol=1e-4)
    assert r_rel["verdict"] == "REJECT" and any("KS-EQ-REL" in g for g in r_rel["failed_gates"]), r_rel

    # 6. KS-EQ-LSB (abs_err = 1e-4 on Q16 -> 6.55 LSB > 2.0 LSB)
    target_lsb = [
        {"id": 0, "output": [1.0001, -2.5]},
        {"id": 1, "output": [0.001, 0.0]},
        {"id": "k2", "output": 10.0},
    ]
    r_lsb = compare_records(golden, target_lsb, abs_tol=1e-3, rel_tol=1e-3, q_frac_bits=16, max_lsb=2.0)
    assert r_lsb["verdict"] == "REJECT" and any("KS-EQ-LSB" in g for g in r_lsb["failed_gates"]), r_lsb

    # 7. KS-EQ-LATENCY
    target_slow = [
        {"id": 0, "output": [1.0, -2.5], "latency_ms": 2.5},
        {"id": 1, "output": [0.001, 0.0], "latency_ms": 2.5},
        {"id": "k2", "output": 10.0, "latency_ms": 2.5},
    ]
    r_lat = compare_records(golden, target_slow, max_latency_ratio=1.5)
    assert r_lat["verdict"] == "REJECT" and any("KS-EQ-LATENCY" in g for g in r_lat["failed_gates"]), r_lat

    # 8. Subprocess --exec tests (outputs stripped -> real compute passes, naive echo fails!)
    exec_golden = [
        {"id": 0, "input": [0.5, -1.25], "output": [1.0, -2.5], "latency_ms": 1.0},
        {"id": 1, "input": [0.0005, 0.0], "output": [0.001, 0.0], "latency_ms": 1.0},
        {"id": "k2", "input": 5.0, "output": 10.0, "latency_ms": 1.0},
    ]
    with tempfile.TemporaryDirectory() as tmp:
        g_path = Path(tmp) / "golden.jsonl"
        g_path.write_text("\n".join(json.dumps(r) for r in exec_golden) + "\n", encoding="utf-8")

        # Cheating echo target MUST fail because output was stripped (M1 regression)
        py_echo = f'"{sys.executable}" -c "import sys; sys.stdout.write(sys.stdin.read())"'
        recs_echo, err_echo = run_target_command(py_echo, g_path)
        assert recs_echo is None and err_echo is not None and "output" in err_echo, (recs_echo, err_echo)

        # Real computing target (stdin mode): computes output = 2 * input
        compute_code = (
            "import sys, json;"
            "[print(json.dumps({'id': r['id'], 'output': [2*v for v in r['input']] if isinstance(r['input'], list) else 2*r['input'], 'latency_ms': 1.0})) "
            "for line in sys.stdin if line.strip() for r in [json.loads(line)]]"
        )
        py_stdin = f'"{sys.executable}" -c "{compute_code}"'
        recs1, err1 = run_target_command(py_stdin, g_path)
        assert err1 is None and recs1 is not None, err1
        assert compare_records(exec_golden, recs1)["verdict"] == "PASS"

        # Real computing target ({golden} placeholder mode)
        compute_file_code = (
            "import sys, json, pathlib;"
            "[print(json.dumps({'id': r['id'], 'output': [2*v for v in r['input']] if isinstance(r['input'], list) else 2*r['input'], 'latency_ms': 1.0})) "
            "for line in pathlib.Path(sys.argv[1]).read_text(encoding='utf-8').splitlines() if line.strip() for r in [json.loads(line)]]"
        )
        py_arg = f'"{sys.executable}" -c "{compute_file_code}" {{golden}}'
        recs2, err2 = run_target_command(py_arg, g_path)
        assert err2 is None and recs2 is not None, err2
        assert compare_records(exec_golden, recs2)["verdict"] == "PASS"

    # 9. M4 near-zero combined tolerance regression + Nit9 missing target latency_ms reject
    r_near_zero = compare_records(
        [{"id": 0, "output": 1e-10}],
        [{"id": 0, "output": 1.1e-10}],
        abs_tol=1e-5,
        rel_tol=1e-4,
    )
    assert r_near_zero["verdict"] == "PASS", r_near_zero
    r_miss_lat = compare_records(
        [{"id": 0, "output": 1.0, "latency_ms": 1.0}],
        [{"id": 0, "output": 1.0}],
        max_latency_ratio=1.5,
    )
    assert r_miss_lat["verdict"] == "REJECT" and any("KS-EQ-LATENCY" in g for g in r_miss_lat["failed_gates"]), r_miss_lat

    print("CHECK_EQUIVALENCE_SELF_TEST_PASS=9/9 (6/6 kill-switches + stripped --exec + audit regressions)")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="/theory-forge v2.0 cross-language equivalence verifier")
    parser.add_argument("--golden", help="Path to golden reference JSONL file")
    target_group = parser.add_mutually_exclusive_group()
    target_group.add_argument("--target", help="Path to target implementation JSONL file")
    target_group.add_argument(
        "--exec",
        dest="exec_cmd",
        help="Command to execute; receives golden JSONL on stdin unless {golden} placeholder is present",
    )
    parser.add_argument("--abs-tol", type=float, default=1e-5, help="Max absolute error tolerance (default: 1e-5)")
    parser.add_argument("--rel-tol", type=float, default=1e-4, help="Max relative error tolerance (default: 1e-4)")
    parser.add_argument("--q-frac-bits", type=int, default=None, help="Fixed-point fractional bits for LSB error check")
    parser.add_argument("--max-lsb", type=float, default=2.0, help="Max allowed LSB error when --q-frac-bits is set")
    parser.add_argument("--max-latency-ratio", type=float, default=1.5, help="Max target/golden mean latency ratio")
    parser.add_argument("--timeout", type=float, default=120.0, help="Subprocess timeout in seconds for --exec")
    parser.add_argument("--json", action="store_true", help="Print structured JSON output instead of Markdown")
    parser.add_argument("--self-test", action="store_true", help="Run built-in unit & subprocess self-tests")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    if not args.golden or (not args.target and not args.exec_cmd):
        parser.error("Provide --golden together with either --target or --exec (or use --self-test)")

    golden_path = Path(args.golden)
    golden_records = load_jsonl(golden_path)

    if args.target:
        target_records = load_jsonl(Path(args.target))
    else:
        target_records, err = run_target_command(args.exec_cmd, golden_path, timeout=args.timeout)
        if err is not None or target_records is None:
            res = {
                "verdict": "REJECT",
                "failed_gates": [f"KS-EQ-MISSING: --exec failed ({err})"],
                "summary": {
                    "n_golden": len(golden_records),
                    "n_target": 0,
                    "n_matched": 0,
                    "n_elements": 0,
                    "max_abs_err": math.nan,
                    "max_rel_err": math.nan,
                    "rmse": math.nan,
                    "worst_id": None,
                    "q_frac_bits": args.q_frac_bits,
                    "max_lsb_err": None,
                    "golden_mean_latency_ms": None,
                    "target_mean_latency_ms": None,
                    "latency_ratio": None,
                },
            }
            res["markdown"] = format_markdown(res)
            if args.json:
                print(json.dumps(_json_safe({k: v for k, v in res.items() if k != "markdown"}), ensure_ascii=False, indent=2))
            else:
                print(res["markdown"])
            return 1

    res = compare_records(
        golden_records,
        target_records,
        abs_tol=args.abs_tol,
        rel_tol=args.rel_tol,
        q_frac_bits=args.q_frac_bits,
        max_lsb=args.max_lsb,
        max_latency_ratio=args.max_latency_ratio,
    )
    if args.json:
        payload = _json_safe({k: v for k, v in res.items() if k != "markdown"})
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(res["markdown"])
    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
