#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (c) 2026 BlackBuddle
"""Quantitative statistics, resource, quantization, and perturbation gate for /theory-forge v2.0."""
from __future__ import annotations

import argparse
import gc
import json
import math
import random
import struct
import sys
import time
import tracemalloc
from pathlib import Path
from typing import Any, Callable, Sequence

# Two-sided 95% Student-t critical values (alpha = 0.05) for df = 1..29; df >= 30 uses 1.96.
T_CRIT_95 = {
    1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571,
    6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
    11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131,
    16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093, 20: 2.086,
    21: 2.080, 22: 2.074, 23: 2.069, 24: 2.064, 25: 2.060,
    26: 2.056, 27: 2.052, 28: 2.048, 29: 2.045,
}


def t_crit_95(df: int) -> float:
    if df <= 0:
        return math.inf
    return T_CRIT_95.get(df, 1.96)


def _is_finite_number(x: Any) -> bool:
    if isinstance(x, bool):
        return False
    try:
        return math.isfinite(float(x))
    except (TypeError, ValueError):
        return False


def _contains_nonfinite(obj: Any, _depth: int = 0) -> bool:
    if _depth > 16 or obj is None or isinstance(obj, (str, bytes, bytearray, bool)):
        return False
    if isinstance(obj, complex):
        return not (math.isfinite(obj.real) and math.isfinite(obj.imag))
    if isinstance(obj, (int, float)):
        return not math.isfinite(float(obj))
    if isinstance(obj, dict):
        return any(_contains_nonfinite(v, _depth + 1) for v in obj.values())
    if isinstance(obj, (list, tuple, set)):
        return any(_contains_nonfinite(v, _depth + 1) for v in obj)
    if hasattr(obj, "tolist") and callable(obj.tolist):
        try:
            return _contains_nonfinite(obj.tolist(), _depth + 1)
        except Exception:
            pass
    try:
        return not math.isfinite(float(obj))
    except (TypeError, ValueError):
        try:
            it = iter(obj)
        except TypeError:
            return False
        return any(_contains_nonfinite(v, _depth + 1) for v in it)


def _percentile(sorted_vals: Sequence[float], q: float) -> float:
    if not sorted_vals:
        raise ValueError("Cannot compute percentile of empty sequence")
    if len(sorted_vals) == 1:
        return float(sorted_vals[0])
    pos = max(0.0, min(1.0, q)) * (len(sorted_vals) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    frac = pos - lo
    return float(sorted_vals[lo]) * (1.0 - frac) + float(sorted_vals[hi]) * frac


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


def quantize_float32(x: float) -> float:
    """Exact IEEE-754 binary32 round-trip preserving NaN/Inf and overflowing safely."""
    xf = float(x)
    if math.isnan(xf) or math.isinf(xf):
        return xf
    try:
        return float(struct.unpack("<f", struct.pack("<f", xf))[0])
    except OverflowError:
        return math.copysign(math.inf, xf)


def quantize_fixed(x: float, int_bits: int, frac_bits: int, signed: bool = True) -> dict[str, Any]:
    """Simulate Q(int_bits.frac_bits) fixed-point quantization with saturation clipping.

    For signed=True and int_bits >= 1, total_bits = int_bits + frac_bits (ARM Qm.n convention,
    e.g., Q1.15 -> [-1, 1 - 2^-15], Q8.8 -> [-128, 128 - 2^-8]).
    For signed=True and int_bits == 0, an implicit sign bit is reserved (TI Q0.n -> [-1, 1 - 2^-n]).
    For signed=False, range is [0, 2^int_bits - 2^-frac_bits].
    """
    if int_bits < 0 or frac_bits < 0:
        raise ValueError(f"int_bits ({int_bits}) and frac_bits ({frac_bits}) must be >= 0")

    lsb = math.ldexp(1.0, -frac_bits)
    scale = 1 << frac_bits
    if signed:
        eff_total = (int_bits + frac_bits) if int_bits >= 1 else (1 + frac_bits)
        min_q = -(1 << (eff_total - 1))
        max_q = (1 << (eff_total - 1)) - 1
    else:
        total = int_bits + frac_bits
        min_q = 0
        max_q = (1 << total) - 1

    min_val = min_q * lsb
    max_val = max_q * lsb
    xf = float(x)

    if math.isnan(xf):
        return {"value": float("nan"), "saturated": True, "lsb": lsb, "abs_error": float("nan")}
    if math.isinf(xf):
        val = max_val if xf > 0 else min_val
        return {"value": val, "saturated": True, "lsb": lsb, "abs_error": math.inf}

    if xf > max_val + lsb:
        q = max_q
        saturated = True
    elif xf < min_val - lsb:
        q = min_q
        saturated = True
    else:
        raw_q = round(xf * scale)
        if raw_q > max_q:
            q = max_q
            saturated = True
        elif raw_q < min_q:
            q = min_q
            saturated = True
        else:
            q = raw_q
            saturated = False

    val = q * lsb
    return {
        "value": float(val),
        "saturated": saturated,
        "lsb": float(lsb),
        "abs_error": abs(float(val) - xf),
    }


def wilcoxon_signed_rank_p(diffs: list[float]) -> dict[str, Any]:
    """Two-sided Wilcoxon signed-rank test (exact permutation for n_nonzero <= 14, normal approx for > 14)."""
    nz = [float(d) for d in diffs if float(d) != 0.0]
    n = len(nz)
    if n == 0:
        return {"n_nonzero": 0, "w_stat": 0.0, "p_value": 1.0, "method": "exact"}

    order = sorted(range(n), key=lambda i: abs(nz[i]))
    ranks = [0.0] * n
    tie_sizes: list[int] = []

    idx = 0
    while idx < n:
        end = idx
        abs_val = abs(nz[order[idx]])
        while end + 1 < n and abs(nz[order[end + 1]]) == abs_val:
            end += 1
        avg_rank = 0.5 * ((idx + 1) + (end + 1))
        for k in range(idx, end + 1):
            ranks[order[k]] = avg_rank
        t = end - idx + 1
        if t > 1:
            tie_sizes.append(t)
        idx = end + 1

    w_plus = sum(r for d, r in zip(nz, ranks) if d > 0.0)
    w_minus = sum(r for d, r in zip(nz, ranks) if d < 0.0)
    w_stat = min(w_plus, w_minus)

    if n <= 14:
        # Exact sign-flip permutation distribution over doubled ranks (exact integers even with ties).
        ranks2 = [int(round(2.0 * r)) for r in ranks]
        total2 = sum(ranks2)
        w_min2 = int(round(2.0 * w_stat))
        dp: dict[int, int] = {0: 1}
        for r2 in ranks2:
            nxt: dict[int, int] = {}
            for s, cnt in dp.items():
                nxt[s] = nxt.get(s, 0) + cnt
                nxt[s + r2] = nxt.get(s + r2, 0) + cnt
            dp = nxt
        extreme = sum(cnt for s, cnt in dp.items() if s <= w_min2 or s >= total2 - w_min2)
        p_value = min(1.0, extreme / float(1 << n))
        return {
            "n_nonzero": n,
            "w_stat": float(w_stat),
            "p_value": float(p_value),
            "method": "exact",
        }

    # Tie-corrected normal approximation with continuity correction.
    mu = n * (n + 1) / 4.0
    tie_corr = sum(t * t * t - t for t in tie_sizes)
    var = (n * (n + 1) * (2 * n + 1) - 0.5 * tie_corr) / 24.0
    if var <= 0.0:
        p_value = 1.0
    else:
        diff = abs(w_stat - mu)
        z = max(0.0, diff - 0.5) / math.sqrt(var)
        p_value = min(1.0, math.erfc(z / math.sqrt(2.0)))
    return {
        "n_nonzero": n,
        "w_stat": float(w_stat),
        "p_value": float(p_value),
        "method": "normal",
    }


def bootstrap_ci_95(diffs: list[float], n_boot: int = 2000, seed: int = 42) -> tuple[float, float]:
    """Deterministic seeded percentile 95% bootstrap CI for mean paired difference."""
    if not diffs:
        raise ValueError("diffs cannot be empty")
    if n_boot <= 0:
        raise ValueError("n_boot must be > 0")
    vals = [float(d) for d in diffs]
    n = len(vals)
    if n == 1:
        return (vals[0], vals[0])
    rng = random.Random(seed)
    boot_means = [sum(rng.choices(vals, k=n)) / n for _ in range(n_boot)]
    boot_means.sort()
    return (_percentile(boot_means, 0.025), _percentile(boot_means, 0.975))


def _benchmark_single(
    fn: Callable[[Any], Any],
    inputs: Sequence[Any],
    *,
    score_fn: Callable[[Any, Any], float] | None,
    warmup: int,
) -> dict[str, Any]:
    n = len(inputs)
    for w in range(max(0, warmup)):
        fn(inputs[w % n])

    # Pass 1: unbiased wall-clock latency (never stop caller's active tracemalloc session).
    caller_tracing = tracemalloc.is_tracing()
    gc.collect()
    latencies_ms: list[float] = []
    outputs: list[Any] = []
    for inp in inputs:
        t0 = time.perf_counter_ns()
        out = fn(inp)
        t1 = time.perf_counter_ns()
        latencies_ms.append((t1 - t0) / 1e6)
        outputs.append(out)

    # Pass 2: isolated peak memory delta measurement via tracemalloc.
    gc.collect()
    if not caller_tracing:
        tracemalloc.start()
    try:
        if not caller_tracing:
            tracemalloc.reset_peak()
        start_cur, _ = tracemalloc.get_traced_memory()
        _mem_hold = [fn(inp) for inp in inputs]
        _, peak_bytes = tracemalloc.get_traced_memory()
        del _mem_hold
        peak_mem_kb = max(0.0, (peak_bytes - start_cur) / 1024.0)
    finally:
        if not caller_tracing:
            tracemalloc.stop()

    has_nonfinite = any(_contains_nonfinite(o) for o in outputs)
    scores: list[float] | None = None
    if score_fn is not None:
        scores = [float(score_fn(out, inp)) for out, inp in zip(outputs, inputs)]
        if any(not math.isfinite(s) for s in scores):
            has_nonfinite = True

    sorted_lats = sorted(latencies_ms)
    return {
        "latencies_ms": latencies_ms,
        "mean_ms": sum(latencies_ms) / n,
        "p50_ms": _percentile(sorted_lats, 0.50),
        "p95_ms": _percentile(sorted_lats, 0.95),
        "p99_ms": _percentile(sorted_lats, 0.99),
        "peak_mem_kb": peak_mem_kb,
        "has_nonfinite": has_nonfinite,
        "scores": scores,
    }


def benchmark_callables(
    baseline_fn: Callable[[Any], Any],
    candidate_fn: Callable[[Any], Any],
    inputs: list[Any],
    *,
    score_fn: Callable[[Any, Any], float] | None = None,
    warmup: int = 1,
) -> dict[str, Any]:
    """Benchmark paired callables on identical inputs for latency, peak memory, scores, and NaN/Inf."""
    if not inputs:
        raise ValueError("inputs cannot be empty")
    base = _benchmark_single(baseline_fn, inputs, score_fn=score_fn, warmup=warmup)
    cand = _benchmark_single(candidate_fn, inputs, score_fn=score_fn, warmup=warmup)
    return {
        "n_inputs": len(inputs),
        "baseline": base,
        "candidate": cand,
        "baseline_scores": base["scores"],
        "candidate_scores": cand["scores"],
        "baseline_latency_ms": base["mean_ms"],
        "candidate_latency_ms": cand["mean_ms"],
        "baseline_p99_ms": base["p99_ms"],
        "candidate_p99_ms": cand["p99_ms"],
        "baseline_mem_kb": base["peak_mem_kb"],
        "candidate_mem_kb": cand["peak_mem_kb"],
        "has_nonfinite": bool(base["has_nonfinite"] or cand["has_nonfinite"]),
    }


def paired_stats(baseline: list[float], candidate: list[float], higher_is_better: bool) -> dict[str, float]:
    n = len(baseline)
    diffs = [(c - b) if higher_is_better else (b - c) for b, c in zip(baseline, candidate)]
    base_mean = sum(baseline) / n
    cand_mean = sum(candidate) / n
    mean_diff = sum(diffs) / n
    if n > 1:
        var = sum((d - mean_diff) ** 2 for d in diffs) / (n - 1)
        std_diff = math.sqrt(var)
        se = std_diff / math.sqrt(n)
        half = t_crit_95(n - 1) * se
    else:
        std_diff = 0.0
        half = math.inf
    denom = abs(base_mean) if abs(base_mean) > 1e-12 else 1.0
    rel_improvement = mean_diff / denom
    return {
        "n": float(n),
        "baseline_mean": base_mean,
        "candidate_mean": cand_mean,
        "mean_diff": mean_diff,
        "std_diff": std_diff,
        "ci_low": mean_diff - half,
        "ci_high": mean_diff + half,
        "rel_improvement": rel_improvement,
    }


def _mean_value(val: float | list[float]) -> float:
    if isinstance(val, list):
        if not val:
            raise ValueError("Empty resource measurement list")
        return sum(float(x) for x in val) / len(val)
    return float(val)


def _p99_value(val: float | list[float]) -> float:
    if isinstance(val, list):
        if not val:
            raise ValueError("Empty p99 measurement list")
        return _percentile(sorted(float(x) for x in val), 0.99)
    return float(val)


def _safe_ratio(cand: float, base: float, label: str) -> float:
    if base < 0.0 or cand < 0.0:
        raise ValueError(f"{label} measurements must be >= 0")
    if base == 0.0:
        return 1.0 if cand == 0.0 else math.inf
    return cand / base


def _find_nonfinite_sources(
    baseline_scores: Sequence[Any],
    candidate_scores: Sequence[Any],
    quantized_scores: Sequence[Any] | None,
    stress_cases: list[dict[str, Any]] | None,
    resource_fields: dict[str, Any],
) -> list[str]:
    bad: list[str] = []
    if any(not _is_finite_number(x) for x in baseline_scores):
        bad.append("baseline_scores")
    if any(not _is_finite_number(x) for x in candidate_scores):
        bad.append("candidate_scores")
    if quantized_scores is not None and any(not _is_finite_number(x) for x in quantized_scores):
        bad.append("quantized_scores")
    for idx, case in enumerate(stress_cases or []):
        name = str(case.get("name") or f"case_{idx}")
        if any(not _is_finite_number(x) for x in case.get("baseline", [])):
            bad.append(f"stress[{name}].baseline")
        if any(not _is_finite_number(x) for x in case.get("candidate", [])):
            bad.append(f"stress[{name}].candidate")
    for key, val in resource_fields.items():
        if val is None:
            continue
        if isinstance(val, list):
            if any(not _is_finite_number(x) for x in val):
                bad.append(key)
        elif not _is_finite_number(val):
            bad.append(key)
    return bad


def evaluate_gate(
    baseline_scores: list[float],
    candidate_scores: list[float],
    *,
    higher_is_better: bool = True,
    min_seeds: int = 10,
    min_improvement_rel: float = 0.0,
    require_wilcoxon: bool = True,
    wilcoxon_alpha: float = 0.05,
    baseline_latency_ms: float | list[float] | None = None,
    candidate_latency_ms: float | list[float] | None = None,
    max_latency_ratio: float | None = None,
    baseline_p99_ms: float | list[float] | None = None,
    candidate_p99_ms: float | list[float] | None = None,
    max_p99_ratio: float | None = None,
    baseline_mem_kb: float | list[float] | None = None,
    candidate_mem_kb: float | list[float] | None = None,
    max_mem_ratio: float | None = None,
    quantized_scores: list[float] | None = None,
    max_quant_drop_rel: float = 0.05,
    stress_cases: list[dict[str, Any]] | None = None,
    stress_max_drop_rel: float = 0.0,
    n_boot: int = 2000,
    boot_seed: int = 42,
) -> dict[str, Any]:
    failed_gates: list[str] = []

    if len(baseline_scores) != len(candidate_scores):
        raise ValueError(f"Mismatched lengths: baseline={len(baseline_scores)}, candidate={len(candidate_scores)}")
    if not baseline_scores:
        raise ValueError("Score lists cannot be empty")
    if quantized_scores is not None and len(quantized_scores) != len(candidate_scores):
        raise ValueError(
            f"Mismatched quantized_scores length: {len(quantized_scores)} vs candidate={len(candidate_scores)}"
        )

    # 1. KS-SEEDS
    if len(baseline_scores) < min_seeds:
        failed_gates.append(f"KS-SEEDS: got {len(baseline_scores)} paired seeds, need >= {min_seeds}")

    # 2. KS-NUMERICS
    nonfinite_sources = _find_nonfinite_sources(
        baseline_scores,
        candidate_scores,
        quantized_scores,
        stress_cases,
        {
            "baseline_latency_ms": baseline_latency_ms,
            "candidate_latency_ms": candidate_latency_ms,
            "baseline_p99_ms": baseline_p99_ms,
            "candidate_p99_ms": candidate_p99_ms,
            "baseline_mem_kb": baseline_mem_kb,
            "candidate_mem_kb": candidate_mem_kb,
        },
    )
    if nonfinite_sources:
        failed_gates.append(f"KS-NUMERICS: NaN/Inf detected in {', '.join(nonfinite_sources)}")

    main_scores_finite = "baseline_scores" not in nonfinite_sources and "candidate_scores" not in nonfinite_sources

    base_f = [float(x) for x in baseline_scores]
    cand_f = [float(x) for x in candidate_scores]

    stats: dict[str, float]
    boot_ci: tuple[float, float]
    wilcoxon_res: dict[str, Any]

    if main_scores_finite:
        stats = paired_stats(base_f, cand_f, higher_is_better=higher_is_better)
        diffs = [(c - b) if higher_is_better else (b - c) for b, c in zip(base_f, cand_f)]
        boot_ci = bootstrap_ci_95(diffs, n_boot=n_boot, seed=boot_seed)
        wilcoxon_res = wilcoxon_signed_rank_p(diffs)

        # 3. KS-BASELINE-CI
        if (
            stats["ci_low"] <= 0.0
            or boot_ci[0] <= 0.0
            or stats["rel_improvement"] < min_improvement_rel
        ):
            failed_gates.append(
                f"KS-BASELINE-CI: mean_diff={stats['mean_diff']:.6g}, "
                f"t_95%CI=[{stats['ci_low']:.6g}, {stats['ci_high']:.6g}], "
                f"boot_95%CI=[{boot_ci[0]:.6g}, {boot_ci[1]:.6g}], "
                f"rel={stats['rel_improvement'] * 100:.2f}% "
                f"(need ci_low > 0, boot_ci_low > 0, rel >= {min_improvement_rel * 100:.2f}%)"
            )

        # 4. KS-WILCOXON
        if require_wilcoxon and wilcoxon_res["p_value"] >= wilcoxon_alpha:
            failed_gates.append(
                f"KS-WILCOXON: p={wilcoxon_res['p_value']:.6g} >= alpha={wilcoxon_alpha} "
                f"(W={wilcoxon_res['w_stat']:.6g}, n_nonzero={wilcoxon_res['n_nonzero']}, "
                f"method={wilcoxon_res['method']})"
            )
    else:
        stats = {
            "n": float(len(base_f)),
            "baseline_mean": math.nan,
            "candidate_mean": math.nan,
            "mean_diff": math.nan,
            "std_diff": math.nan,
            "ci_low": math.nan,
            "ci_high": math.nan,
            "rel_improvement": math.nan,
        }
        boot_ci = (math.nan, math.nan)
        wilcoxon_res = {"n_nonzero": 0, "w_stat": math.nan, "p_value": math.nan, "method": "skipped"}

    # 5. KS-BUDGET-LATENCY (fail-closed if budget declared but measurements omitted)
    lat_ratio: float | None = None
    if max_latency_ratio is not None:
        if baseline_latency_ms is None or candidate_latency_ms is None:
            failed_gates.append(
                f"KS-BUDGET-LATENCY: policy requires max_latency_ratio={max_latency_ratio:.3f}x but latency measurements are missing"
            )
        elif "baseline_latency_ms" not in nonfinite_sources and "candidate_latency_ms" not in nonfinite_sources:
            b_lat = _mean_value(baseline_latency_ms)
            c_lat = _mean_value(candidate_latency_ms)
            lat_ratio = _safe_ratio(c_lat, b_lat, "latency_ms")
            if lat_ratio > max_latency_ratio:
                failed_gates.append(
                    f"KS-BUDGET-LATENCY: ratio={lat_ratio:.3f}x ({c_lat:.3g}ms / {b_lat:.3g}ms) > limit {max_latency_ratio:.3f}x"
                )

    # 6. KS-BUDGET-P99 (fail-closed if budget declared but measurements omitted)
    p99_ratio: float | None = None
    eff_base_p99 = baseline_p99_ms if baseline_p99_ms is not None else (
        baseline_latency_ms if isinstance(baseline_latency_ms, list) else None
    )
    eff_cand_p99 = candidate_p99_ms if candidate_p99_ms is not None else (
        candidate_latency_ms if isinstance(candidate_latency_ms, list) else None
    )
    if max_p99_ratio is not None:
        if eff_base_p99 is None or eff_cand_p99 is None:
            failed_gates.append(
                f"KS-BUDGET-P99: policy requires max_p99_ratio={max_p99_ratio:.3f}x but p99 measurements are missing"
            )
        elif (
            "baseline_p99_ms" not in nonfinite_sources
            and "candidate_p99_ms" not in nonfinite_sources
            and (baseline_p99_ms is not None or "baseline_latency_ms" not in nonfinite_sources)
            and (candidate_p99_ms is not None or "candidate_latency_ms" not in nonfinite_sources)
        ):
            b_p99 = _p99_value(eff_base_p99)
            c_p99 = _p99_value(eff_cand_p99)
            p99_ratio = _safe_ratio(c_p99, b_p99, "p99_ms")
            if p99_ratio > max_p99_ratio:
                failed_gates.append(
                    f"KS-BUDGET-P99: ratio={p99_ratio:.3f}x ({c_p99:.3g}ms / {b_p99:.3g}ms) > limit {max_p99_ratio:.3f}x"
                )

    # 7. KS-BUDGET-MEM (fail-closed if budget declared but measurements omitted)
    mem_ratio: float | None = None
    if max_mem_ratio is not None:
        if baseline_mem_kb is None or candidate_mem_kb is None:
            failed_gates.append(
                f"KS-BUDGET-MEM: policy requires max_mem_ratio={max_mem_ratio:.3f}x but memory measurements are missing"
            )
        elif "baseline_mem_kb" not in nonfinite_sources and "candidate_mem_kb" not in nonfinite_sources:
            b_mem = _mean_value(baseline_mem_kb)
            c_mem = _mean_value(candidate_mem_kb)
            mem_ratio = _safe_ratio(c_mem, b_mem, "mem_kb")
            if mem_ratio > max_mem_ratio:
                failed_gates.append(
                    f"KS-BUDGET-MEM: ratio={mem_ratio:.3f}x ({c_mem:.3g}KB / {b_mem:.3g}KB) > limit {max_mem_ratio:.3f}x"
                )

    # 8. KS-QUANT (enforce full paired CI + bootstrap + Wilcoxon against baseline)
    quant_summary: dict[str, Any] | None = None
    if (
        quantized_scores is not None
        and main_scores_finite
        and "quantized_scores" not in nonfinite_sources
    ):
        q_f = [float(x) for x in quantized_scores]
        q_mean = sum(q_f) / len(q_f)
        c_mean = stats["candidate_mean"]
        degradation = (c_mean - q_mean) if higher_is_better else (q_mean - c_mean)
        c_denom = abs(c_mean) if abs(c_mean) > 1e-12 else 1.0
        quant_drop_rel = degradation / c_denom
        q_vs_base = paired_stats(base_f, q_f, higher_is_better=higher_is_better)
        q_diffs = [(q - b) if higher_is_better else (b - q) for b, q in zip(base_f, q_f)]
        q_boot_ci = bootstrap_ci_95(q_diffs, n_boot=n_boot, seed=boot_seed)
        q_wilcox = wilcoxon_signed_rank_p(q_diffs)
        beats_base_stat = (
            q_vs_base["ci_low"] > 0.0
            and q_boot_ci[0] > 0.0
            and (not require_wilcoxon or q_wilcox["p_value"] < wilcoxon_alpha)
        )
        passed_quant = (quant_drop_rel <= max_quant_drop_rel) and beats_base_stat
        quant_summary = {
            "quantized_mean": q_mean,
            "quant_drop_rel": quant_drop_rel,
            "vs_baseline_mean_diff": q_vs_base["mean_diff"],
            "vs_baseline_ci_low": q_vs_base["ci_low"],
            "vs_baseline_boot_ci_low": q_boot_ci[0],
            "vs_baseline_wilcoxon_p": q_wilcox["p_value"],
            "beats_baseline": beats_base_stat,
            "passed": passed_quant,
        }
        if not passed_quant:
            failed_gates.append(
                f"KS-QUANT: drop_rel={quant_drop_rel * 100:.2f}% (limit {max_quant_drop_rel * 100:.2f}%), "
                f"vs_baseline_diff={q_vs_base['mean_diff']:+.6g}, ci_low={q_vs_base['ci_low']:.6g}, "
                f"boot_low={q_boot_ci[0]:.6g}, wilcoxon_p={q_wilcox['p_value']:.4g}"
            )

    # 9. KS-STRESS
    stress_summaries: list[dict[str, Any]] = []
    for idx, case in enumerate(stress_cases or []):
        name = str(case.get("name") or f"case_{idx}")
        b_raw = case["baseline"]
        c_raw = case["candidate"]
        if len(b_raw) != len(c_raw) or not b_raw:
            raise ValueError(f"Invalid stress case '{name}': mismatched or empty paired arrays")
        if f"stress[{name}].baseline" in nonfinite_sources or f"stress[{name}].candidate" in nonfinite_sources:
            stress_summaries.append({"name": name, "passed": False, "mean_diff": math.nan, "rel_improvement": math.nan})
            failed_gates.append(f"KS-STRESS[{name}]: non-finite value in stress case")
            continue
        b_list = [float(x) for x in b_raw]
        c_list = [float(x) for x in c_raw]
        st = paired_stats(b_list, c_list, higher_is_better=higher_is_better)
        if stress_max_drop_rel <= 0.0:
            passed = st["mean_diff"] >= 0.0
        else:
            passed = st["rel_improvement"] >= -stress_max_drop_rel
        stress_summaries.append({"name": name, "passed": passed, **st})
        if not passed:
            failed_gates.append(
                f"KS-STRESS[{name}]: mean_diff={st['mean_diff']:.6g}, "
                f"rel={st['rel_improvement'] * 100:.2f}% (limit >= -{stress_max_drop_rel * 100:.2f}%)"
            )

    verdict = "PASS" if not failed_gates else "REJECT"
    summary: dict[str, Any] = {
        "verdict": verdict,
        "failed_gates": failed_gates,
        "summary": {
            **stats,
            "boot_ci_low": boot_ci[0],
            "boot_ci_high": boot_ci[1],
            "wilcoxon": wilcoxon_res,
            "higher_is_better": higher_is_better,
            "latency_ratio": lat_ratio,
            "p99_ratio": p99_ratio,
            "mem_ratio": mem_ratio,
            "quantization": quant_summary,
            "stress_cases": stress_summaries,
        },
    }
    summary["markdown"] = format_markdown(summary)
    return summary


def format_markdown(result: dict[str, Any]) -> str:
    s = result["summary"]
    w = s["wilcoxon"]
    lines = [
        f"### Theory Forge Probe Gate: **{result['verdict']}**",
        f"- **Paired Seeds**: `{int(s['n'])}` (`higher_is_better={s['higher_is_better']}`)",
        f"- **Baseline Mean**: `{s['baseline_mean']:.6g}` | **Candidate Mean**: `{s['candidate_mean']:.6g}`",
        f"- **Paired Gain & 95% CIs**: `{s['mean_diff']:+.6g}` (`{s['rel_improvement'] * 100:+.2f}%`), "
        f"Student-t `[{s['ci_low']:.6g}, {s['ci_high']:.6g}]`, "
        f"Bootstrap `[{s['boot_ci_low']:.6g}, {s['boot_ci_high']:.6g}]`",
        f"- **Wilcoxon Signed-Rank**: `p={w['p_value']:.6g}` (`W={w['w_stat']:.6g}`, `n_nonzero={w['n_nonzero']}`, `{w['method']}`)",
    ]
    if s["latency_ratio"] is not None:
        lines.append(f"- **Latency Ratio**: `{s['latency_ratio']:.3f}x`")
    if s["p99_ratio"] is not None:
        lines.append(f"- **Tail p99 Ratio**: `{s['p99_ratio']:.3f}x`")
    if s["mem_ratio"] is not None:
        lines.append(f"- **Memory Ratio**: `{s['mem_ratio']:.3f}x`")
    if s["quantization"] is not None:
        q = s["quantization"]
        tag = "PASS" if q["passed"] else "FAIL"
        lines.append(
            f"- **Quantization**: `{tag}` (mean `{q['quantized_mean']:.6g}`, drop `{q['quant_drop_rel'] * 100:+.2f}%`, "
            f"vs baseline `{q['vs_baseline_mean_diff']:+.6g}`)"
        )
    for sc in s["stress_cases"]:
        tag = "PASS" if sc["passed"] else "FAIL"
        lines.append(
            f"- **Stress `{sc['name']}`**: `{tag}` (gain `{sc['mean_diff']:+.6g}`, `{sc['rel_improvement'] * 100:+.2f}%`)"
        )
    if result["failed_gates"]:
        lines.append("- **Failed Kill-Switches**:")
        for g in result["failed_gates"]:
            lines.append(f"  - `{g}`")
    return "\n".join(lines)


def run_self_test() -> int:
    # 0. Unit checks on quantization helpers, Wilcoxon exact/normal, bootstrap, and benchmark_callables
    q32 = quantize_float32(1.0 / 3.0)
    assert abs(q32 - (1.0 / 3.0)) > 0.0 and abs(q32 - (1.0 / 3.0)) < 1e-7, q32
    assert math.isnan(quantize_float32(float("nan")))
    assert math.isinf(quantize_float32(float("inf"))) and quantize_float32(float("inf")) > 0
    assert math.isinf(quantize_float32(1e300)) and quantize_float32(1e300) > 0

    qf_ok = quantize_fixed(0.5, int_bits=1, frac_bits=15, signed=True)
    assert not qf_ok["saturated"] and abs(qf_ok["value"] - 0.5) < 1e-12 and qf_ok["lsb"] == 2.0 ** -15, qf_ok
    qf_sat = quantize_fixed(2.5, int_bits=1, frac_bits=15, signed=True)
    assert qf_sat["saturated"] and abs(qf_sat["value"] - (1.0 - 2.0 ** -15)) < 1e-12 and qf_sat["abs_error"] > 1.4, qf_sat
    qf_neg_sat = quantize_fixed(-5.0, int_bits=8, frac_bits=8, signed=False)
    assert qf_neg_sat["saturated"] and qf_neg_sat["value"] == 0.0, qf_neg_sat

    w_zero = wilcoxon_signed_rank_p([0.0] * 10)
    assert w_zero["n_nonzero"] == 0 and w_zero["p_value"] == 1.0, w_zero
    w_exact = wilcoxon_signed_rank_p([1.0] * 10)
    assert w_exact["method"] == "exact" and abs(w_exact["p_value"] - (2.0 / 1024.0)) < 1e-12, w_exact
    w_norm = wilcoxon_signed_rank_p([0.5 + 0.01 * i for i in range(20)])
    assert w_norm["method"] == "normal" and w_norm["p_value"] < 1e-3, w_norm

    b1 = bootstrap_ci_95([1.0, 1.2, 0.9, 1.1, 1.05, 0.95, 1.15, 0.85, 1.0, 1.1], n_boot=500, seed=7)
    b2 = bootstrap_ci_95([1.0, 1.2, 0.9, 1.1, 1.05, 0.95, 1.15, 0.85, 1.0, 1.1], n_boot=500, seed=7)
    assert b1 == b2 and b1[0] > 0.9 and b1[1] < 1.2, (b1, b2)

    bm = benchmark_callables(
        lambda x: sum(range(x)),
        lambda x: (x * (x - 1)) // 2,
        [200, 210, 220, 230, 240],
        score_fn=lambda out, inp: float(out),
        warmup=1,
    )
    assert bm["n_inputs"] == 5 and not bm["has_nonfinite"] and bm["baseline_p99_ms"] >= bm["baseline"]["p50_ms"], bm
    bm_nan = benchmark_callables(lambda x: x, lambda x: float("nan"), [1.0, 2.0], warmup=0)
    assert bm_nan["has_nonfinite"], bm_nan

    # 1. Clean PASS (all budgets, quantization, stress, Wilcoxon, CIs pass)
    base_10 = [10.0, 10.2, 9.8, 10.1, 9.9, 10.3, 10.0, 9.7, 10.2, 10.1]
    cand_10 = [8.5, 8.6, 8.3, 8.4, 8.5, 8.7, 8.4, 8.2, 8.6, 8.5]
    quant_10 = [quantize_float32(v) + 0.05 for v in cand_10]
    r_pass = evaluate_gate(
        base_10,
        cand_10,
        higher_is_better=False,
        min_seeds=10,
        min_improvement_rel=0.05,
        require_wilcoxon=True,
        wilcoxon_alpha=0.05,
        baseline_latency_ms=2.0,
        candidate_latency_ms=2.4,
        max_latency_ratio=1.5,
        baseline_p99_ms=3.0,
        candidate_p99_ms=3.6,
        max_p99_ratio=1.5,
        baseline_mem_kb=100.0,
        candidate_mem_kb=120.0,
        max_mem_ratio=1.5,
        quantized_scores=quant_10,
        max_quant_drop_rel=0.05,
        stress_cases=[{"name": "drift_+15%", "baseline": [11.0, 11.2, 10.9], "candidate": [9.4, 9.5, 9.3]}],
    )
    assert r_pass["verdict"] == "PASS", r_pass

    # 2. KS-SEEDS
    r_seeds = evaluate_gate([1.0, 2.0, 3.0], [2.0, 3.0, 4.0], min_seeds=10, require_wilcoxon=False)
    assert r_seeds["verdict"] == "REJECT" and any("KS-SEEDS" in g for g in r_seeds["failed_gates"]), r_seeds

    # 3. KS-NUMERICS
    r_num = evaluate_gate([1.0] * 10, [2.0] * 9 + [float("nan")], min_seeds=10)
    assert r_num["verdict"] == "REJECT" and any("KS-NUMERICS" in g for g in r_num["failed_gates"]), r_num

    # 4. KS-BASELINE-CI
    r_ci = evaluate_gate(
        [1.0] * 10,
        [1.1, 0.9, 1.05, 0.95, 1.0, 1.02, 0.98, 1.0, 1.01, 0.99],
        min_seeds=10,
    )
    assert r_ci["verdict"] == "REJECT" and any("KS-BASELINE-CI" in g for g in r_ci["failed_gates"]), r_ci

    # 5. KS-WILCOXON (independent trigger: 5 ties + 5 wins -> CIs > 0, but exact Wilcoxon p = 2/32 = 0.0625 >= 0.05)
    r_wil = evaluate_gate(
        [1.0] * 10,
        [1.0, 1.0, 1.0, 1.0, 1.0, 2.0, 2.0, 2.0, 2.0, 2.0],
        min_seeds=10,
        require_wilcoxon=True,
        wilcoxon_alpha=0.05,
    )
    assert r_wil["verdict"] == "REJECT" and any("KS-WILCOXON" in g for g in r_wil["failed_gates"]), r_wil
    assert not any("KS-BASELINE-CI" in g for g in r_wil["failed_gates"]), r_wil

    # 6. KS-BUDGET-LATENCY
    r_lat = evaluate_gate(
        [1.0] * 10,
        [2.0] * 10,
        baseline_latency_ms=1.0,
        candidate_latency_ms=3.2,
        max_latency_ratio=2.0,
    )
    assert r_lat["verdict"] == "REJECT" and any("KS-BUDGET-LATENCY" in g for g in r_lat["failed_gates"]), r_lat

    # 7. KS-BUDGET-P99
    r_p99 = evaluate_gate(
        [1.0] * 10,
        [2.0] * 10,
        baseline_p99_ms=2.0,
        candidate_p99_ms=5.0,
        max_p99_ratio=1.5,
    )
    assert r_p99["verdict"] == "REJECT" and any("KS-BUDGET-P99" in g for g in r_p99["failed_gates"]), r_p99

    # 8. KS-BUDGET-MEM
    r_mem = evaluate_gate(
        [1.0] * 10,
        [2.0] * 10,
        baseline_mem_kb=64.0,
        candidate_mem_kb=256.0,
        max_mem_ratio=2.0,
    )
    assert r_mem["verdict"] == "REJECT" and any("KS-BUDGET-MEM" in g for g in r_mem["failed_gates"]), r_mem

    # 9. KS-QUANT (excessive drop relative to float64 candidate + losing to baseline)
    r_q1 = evaluate_gate(
        [1.0] * 10,
        [2.0] * 10,
        quantized_scores=[1.5] * 10,
        max_quant_drop_rel=0.05,
    )
    assert r_q1["verdict"] == "REJECT" and any("KS-QUANT" in g for g in r_q1["failed_gates"]), r_q1
    r_q2 = evaluate_gate(
        [1.0] * 10,
        [1.03] * 10,
        quantized_scores=[0.99] * 10,
        max_quant_drop_rel=0.10,
    )
    assert r_q2["verdict"] == "REJECT" and any("KS-QUANT" in g for g in r_q2["failed_gates"]), r_q2

    # 10. KS-STRESS (strict stress_max_drop_rel=0 and tolerance check)
    r_stress = evaluate_gate(
        [1.0] * 10,
        [1.5] * 10,
        stress_cases=[{"name": "temp_drift", "baseline": [1.0, 1.0, 1.0], "candidate": [0.7, 0.8, 0.75]}],
        stress_max_drop_rel=0.0,
    )
    assert r_stress["verdict"] == "REJECT" and any("KS-STRESS" in g for g in r_stress["failed_gates"]), r_stress
    r_stress_tol = evaluate_gate(
        [1.0] * 10,
        [1.5] * 10,
        stress_cases=[{"name": "mild_drift", "baseline": [1.0, 1.0, 1.0], "candidate": [0.98, 0.99, 0.98]}],
        stress_max_drop_rel=0.05,
    )
    assert r_stress_tol["verdict"] == "PASS", r_stress_tol

    # 11. Audit regressions (B1 missing budget, M5 quant statistical significance, M6 complex/tolist NaN)
    r_miss_lat = evaluate_gate([1.0] * 10, [1.5] * 10, max_latency_ratio=1.5)
    assert r_miss_lat["verdict"] == "REJECT" and any("KS-BUDGET-LATENCY" in g for g in r_miss_lat["failed_gates"]), r_miss_lat
    r_q_noisy = evaluate_gate(
        [1.0] * 10,
        [1.2] * 10,
        quantized_scores=[1.05, 0.96, 1.04, 0.97, 1.03, 0.98, 1.02, 0.99, 1.01, 0.99],
        max_quant_drop_rel=0.5,
    )
    assert r_q_noisy["verdict"] == "REJECT" and any("KS-QUANT" in g for g in r_q_noisy["failed_gates"]), r_q_noisy

    class _FakeArray:
        def tolist(self) -> list[float]:
            return [1.0, float("nan")]

    assert _contains_nonfinite(complex(1.0, float("nan"))) is True
    assert _contains_nonfinite(_FakeArray()) is True

    print("PROBE_GATE_SELF_TEST_PASS=11/11 (9/9 kill-switches + helpers + audit regressions)")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="/theory-forge v2.0 quantitative falsification gate")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--input", help="Path to probe results JSON file")
    group.add_argument("--self-test", action="store_true", help="Run built-in unit tests for all 9 kill-switches")
    parser.add_argument("--json", action="store_true", help="Print structured JSON output instead of Markdown")
    # Policy flags (hard floors prevent results.json from weakening gate rigor)
    parser.add_argument("--min-seeds", type=int, default=10, help="Hard floor for paired seeds (>=10)")
    parser.add_argument("--min-improvement-rel", type=float, default=None, help="Minimum relative improvement floor")
    parser.add_argument("--wilcoxon-alpha", type=float, default=0.05, help="Hard ceiling for Wilcoxon alpha (<=0.05)")
    parser.add_argument("--max-latency-ratio", type=float, default=None, help="Policy ceiling for mean latency ratio")
    parser.add_argument("--max-p99-ratio", type=float, default=None, help="Policy ceiling for p99 latency ratio")
    parser.add_argument("--max-mem-ratio", type=float, default=None, help="Policy ceiling for peak memory ratio")
    parser.add_argument("--max-quant-drop-rel", type=float, default=None, help="Policy ceiling for quantization drop")
    parser.add_argument("--stress-max-drop-rel", type=float, default=None, help="Policy ceiling for stress drop")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    raw = json.loads(Path(args.input).read_text(encoding="utf-8"))

    # Enforce strict policy floors: results.json can only tighten (never weaken) CLI/hard defaults.
    eff_min_seeds = max(10, int(args.min_seeds), int(raw.get("min_seeds", 10)))
    eff_alpha = min(0.05, float(args.wilcoxon_alpha), float(raw.get("wilcoxon_alpha", 0.05)))
    eff_min_imp = float(raw.get("min_improvement_rel", 0.0))
    if args.min_improvement_rel is not None:
        eff_min_imp = max(eff_min_imp, float(args.min_improvement_rel))

    def _stricter_cap(cli_val: float | None, json_val: Any) -> float | None:
        jv = float(json_val) if json_val is not None else None
        if cli_val is not None and jv is not None:
            return min(float(cli_val), jv)
        return float(cli_val) if cli_val is not None else jv

    res = evaluate_gate(
        baseline_scores=raw["baseline_scores"],
        candidate_scores=raw["candidate_scores"],
        higher_is_better=bool(raw.get("higher_is_better", True)),
        min_seeds=eff_min_seeds,
        min_improvement_rel=eff_min_imp,
        require_wilcoxon=True,
        wilcoxon_alpha=eff_alpha,
        baseline_latency_ms=raw.get("baseline_latency_ms"),
        candidate_latency_ms=raw.get("candidate_latency_ms"),
        max_latency_ratio=_stricter_cap(args.max_latency_ratio, raw.get("max_latency_ratio")),
        baseline_p99_ms=raw.get("baseline_p99_ms"),
        candidate_p99_ms=raw.get("candidate_p99_ms"),
        max_p99_ratio=_stricter_cap(args.max_p99_ratio, raw.get("max_p99_ratio")),
        baseline_mem_kb=raw.get("baseline_mem_kb"),
        candidate_mem_kb=raw.get("candidate_mem_kb"),
        max_mem_ratio=_stricter_cap(args.max_mem_ratio, raw.get("max_mem_ratio")),
        quantized_scores=raw.get("quantized_scores"),
        max_quant_drop_rel=_stricter_cap(args.max_quant_drop_rel, raw.get("max_quant_drop_rel", 0.05)) or 0.05,
        stress_cases=raw.get("stress_cases"),
        stress_max_drop_rel=_stricter_cap(args.stress_max_drop_rel, raw.get("stress_max_drop_rel", 0.0)) or 0.0,
    )
    if args.json:
        payload = _json_safe({k: v for k, v in res.items() if k != "markdown"})
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(res["markdown"])
    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
