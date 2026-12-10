#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (c) 2026 BlackBuddle
"""Numerical & physical invariant falsifier for /theory-forge v2.0."""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import sys
from pathlib import Path
from typing import Any, Callable, Sequence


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


def _as_vector(val: Any) -> tuple[list[float], bool]:
    """Return (vector_of_floats, was_scalar)."""
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        return ([float(val)], True)
    if isinstance(val, (list, tuple)):
        return ([float(v) for v in val], False)
    raise TypeError(f"Expected scalar or sequence of floats, got {type(val).__name__}")


def _flatten_numbers(obj: Any) -> list[float]:
    out: list[float] = []
    if isinstance(obj, bool):
        return out
    if isinstance(obj, (int, float)):
        out.append(float(obj))
    elif isinstance(obj, (list, tuple)):
        for item in obj:
            out.extend(_flatten_numbers(item))
    elif isinstance(obj, dict):
        for val in obj.values():
            out.extend(_flatten_numbers(val))
    else:
        try:
            out.append(float(obj))
        except (TypeError, ValueError):
            pass
    return out


def _scale_input(x: Any, k: float) -> Any:
    if isinstance(x, bool):
        return x
    if isinstance(x, (int, float)):
        return float(x) * k
    if isinstance(x, tuple):
        return tuple(_scale_input(v, k) for v in x)
    if isinstance(x, list):
        return [_scale_input(v, k) for v in x]
    raise TypeError(f"Unsupported input type for scaling: {type(x).__name__}")


def _max_abs_and_rel_diff(lhs: Any, rhs: Any) -> tuple[float, float, bool]:
    """Return (max_abs_err, max_rel_err, shape_ok) comparing two scalar/vector outputs."""
    lv = _flatten_numbers(lhs)
    rv = _flatten_numbers(rhs)
    if len(lv) != len(rv) or not lv:
        return (math.inf, math.inf, False)
    max_abs = 0.0
    max_rel = 0.0
    for a, b in zip(lv, rv):
        if not (math.isfinite(a) and math.isfinite(b)):
            return (math.inf, math.inf, True)
        ae = abs(a - b)
        re = ae / max(1.0, abs(b))
        if ae > max_abs:
            max_abs = ae
        if re > max_rel:
            max_rel = re
    return (max_abs, max_rel, True)


def check_finite_diff_gradient(
    f: Callable[[Any], float],
    grad_f: Callable[[Any], Any],
    points: Sequence[Any],
    eps: float = 1e-6,
    rtol: float = 1e-4,
    atol: float = 1e-6,
) -> dict[str, Any]:
    """Verify analytical gradient grad_f(x) against central finite differences (KS-INV-GRAD)."""
    if not points:
        raise ValueError("points cannot be empty")
    if eps <= 0.0:
        raise ValueError("eps must be > 0")

    max_abs_err = 0.0
    max_rel_err = 0.0
    violations: list[dict[str, Any]] = []

    for p_idx, pt in enumerate(points):
        try:
            x_vec, is_scalar = _as_vector(pt)
            g_vec, _ = _as_vector(grad_f(pt))
            if len(g_vec) != len(x_vec):
                violations.append(
                    {"point_idx": p_idx, "error": f"grad dim {len(g_vec)} != input dim {len(x_vec)}"}
                )
                continue
            for dim in range(len(x_vec)):
                h = eps * max(1.0, abs(x_vec[dim]))
                if is_scalar:
                    y_plus = float(f(x_vec[0] + h))
                    y_minus = float(f(x_vec[0] - h))
                else:
                    xp = list(x_vec)
                    xm = list(x_vec)
                    xp[dim] += h
                    xm[dim] -= h
                    arg_p: Any = tuple(xp) if isinstance(pt, tuple) else xp
                    arg_m: Any = tuple(xm) if isinstance(pt, tuple) else xm
                    y_plus = float(f(arg_p))
                    y_minus = float(f(arg_m))

                fd = (y_plus - y_minus) / (2.0 * h)
                ga = g_vec[dim]
                if not (math.isfinite(fd) and math.isfinite(ga)):
                    violations.append(
                        {"point_idx": p_idx, "dim": dim, "analytical": ga, "numeric": fd, "error": "non-finite"}
                    )
                    max_abs_err = math.inf
                    max_rel_err = math.inf
                    continue

                abs_err = abs(ga - fd)
                scale = max(abs(ga), abs(fd))
                rel_err = abs_err / max(scale, 1e-15)
                if abs_err > max_abs_err:
                    max_abs_err = abs_err
                if rel_err > max_rel_err:
                    max_rel_err = rel_err

                eff_atol = min(atol, 0.01 * scale) if scale > 1e-12 else atol
                if abs_err > eff_atol + rtol * scale:
                    violations.append(
                        {
                            "point_idx": p_idx,
                            "dim": dim,
                            "analytical": ga,
                            "numeric": fd,
                            "abs_err": abs_err,
                            "rel_err": rel_err,
                        }
                    )
        except Exception as exc:
            violations.append({"point_idx": p_idx, "error": f"{type(exc).__name__}: {exc}"})

    passed = len(violations) == 0
    failed_gates = (
        []
        if passed
        else [
            f"KS-INV-GRAD: {len(violations)} gradient mismatch(es), "
            f"max_abs_err={max_abs_err:.3e}, max_rel_err={max_rel_err:.3e}"
        ]
    )
    return {
        "gate": "KS-INV-GRAD",
        "name": "finite_diff_gradient",
        "passed": passed,
        "failed_gates": failed_gates,
        "metrics": {
            "n_points": len(points),
            "max_abs_err": max_abs_err,
            "max_rel_err": max_rel_err,
            "n_violations": len(violations),
            "sample_violations": violations[:5],
        },
        "details": "PASS" if passed else failed_gates[0],
    }


def check_finite_diff_jacobian(
    f: Callable[[Any], Sequence[float]],
    jac_f: Callable[[Any], Sequence[Sequence[float]]],
    points: Sequence[Any],
    eps: float = 1e-6,
    rtol: float = 1e-4,
    atol: float = 1e-6,
) -> dict[str, Any]:
    """Verify analytical Jacobian jac_f(x) against central finite differences (KS-INV-JAC)."""
    if not points:
        raise ValueError("points cannot be empty")
    if eps <= 0.0:
        raise ValueError("eps must be > 0")

    max_abs_err = 0.0
    max_rel_err = 0.0
    violations: list[dict[str, Any]] = []

    for p_idx, pt in enumerate(points):
        try:
            x_vec, is_scalar = _as_vector(pt)
            y0_vec, _ = _as_vector(f(pt))
            m = len(y0_vec)
            n = len(x_vec)
            jac_raw = jac_f(pt)
            if len(jac_raw) != m or any(len(row) != n for row in jac_raw):
                violations.append(
                    {"point_idx": p_idx, "error": f"Jacobian shape mismatch, expected ({m}, {n})"}
                )
                continue

            for j in range(n):
                h = eps * max(1.0, abs(x_vec[j]))
                if is_scalar:
                    yp_vec, _ = _as_vector(f(x_vec[0] + h))
                    ym_vec, _ = _as_vector(f(x_vec[0] - h))
                else:
                    xp = list(x_vec)
                    xm = list(x_vec)
                    xp[j] += h
                    xm[j] -= h
                    arg_p: Any = tuple(xp) if isinstance(pt, tuple) else xp
                    arg_m: Any = tuple(xm) if isinstance(pt, tuple) else xm
                    yp_vec, _ = _as_vector(f(arg_p))
                    ym_vec, _ = _as_vector(f(arg_m))

                if len(yp_vec) != m or len(ym_vec) != m:
                    violations.append({"point_idx": p_idx, "col": j, "error": "output dim changed under perturbation"})
                    continue

                for i in range(m):
                    fd = (yp_vec[i] - ym_vec[i]) / (2.0 * h)
                    ja = float(jac_raw[i][j])
                    if not (math.isfinite(fd) and math.isfinite(ja)):
                        violations.append(
                            {
                                "point_idx": p_idx,
                                "row": i,
                                "col": j,
                                "analytical": ja,
                                "numeric": fd,
                                "error": "non-finite",
                            }
                        )
                        max_abs_err = math.inf
                        max_rel_err = math.inf
                        continue

                    abs_err = abs(ja - fd)
                    scale = max(abs(ja), abs(fd))
                    rel_err = abs_err / max(scale, 1e-15)
                    if abs_err > max_abs_err:
                        max_abs_err = abs_err
                    if rel_err > max_rel_err:
                        max_rel_err = rel_err

                    eff_atol = min(atol, 0.01 * scale) if scale > 1e-12 else atol
                    if abs_err > eff_atol + rtol * scale:
                        violations.append(
                            {
                                "point_idx": p_idx,
                                "row": i,
                                "col": j,
                                "analytical": ja,
                                "numeric": fd,
                                "abs_err": abs_err,
                                "rel_err": rel_err,
                            }
                        )
        except Exception as exc:
            violations.append({"point_idx": p_idx, "error": f"{type(exc).__name__}: {exc}"})

    passed = len(violations) == 0
    failed_gates = (
        []
        if passed
        else [
            f"KS-INV-JAC: {len(violations)} Jacobian mismatch(es), "
            f"max_abs_err={max_abs_err:.3e}, max_rel_err={max_rel_err:.3e}"
        ]
    )
    return {
        "gate": "KS-INV-JAC",
        "name": "finite_diff_jacobian",
        "passed": passed,
        "failed_gates": failed_gates,
        "metrics": {
            "n_points": len(points),
            "max_abs_err": max_abs_err,
            "max_rel_err": max_rel_err,
            "n_violations": len(violations),
            "sample_violations": violations[:5],
        },
        "details": "PASS" if passed else failed_gates[0],
    }


def check_bounds_and_fuzz(
    fn: Callable[[Any], Any],
    extreme_inputs: Sequence[Any],
    lower: float | Sequence[float] | None = None,
    upper: float | Sequence[float] | None = None,
    allow_exception: bool = False,
) -> dict[str, Any]:
    """Fuzz extreme inputs for uncaught exceptions / NaN / Inf (KS-INV-FUZZ) and bound violations (KS-INV-BOUNDS)."""
    if not extreme_inputs:
        raise ValueError("extreme_inputs cannot be empty")

    fuzz_violations: list[dict[str, Any]] = []
    bound_violations: list[dict[str, Any]] = []

    for idx, inp in enumerate(extreme_inputs):
        try:
            out = fn(inp)
        except Exception as exc:
            if not allow_exception:
                fuzz_violations.append({"input_idx": idx, "error": f"{type(exc).__name__}: {exc}"})
            continue

        nums = _flatten_numbers(out)
        nonfinite = [v for v in nums if not math.isfinite(v)]
        if nonfinite:
            fuzz_violations.append({"input_idx": idx, "error": f"non-finite output ({len(nonfinite)} value(s))"})
            continue

        if isinstance(lower, (list, tuple)) and len(lower) != len(nums):
            bound_violations.append({"input_idx": idx, "error": f"lower len {len(lower)} != output len {len(nums)}"})
            continue
        if isinstance(upper, (list, tuple)) and len(upper) != len(nums):
            bound_violations.append({"input_idx": idx, "error": f"upper len {len(upper)} != output len {len(nums)}"})
            continue

        for elem_idx, v in enumerate(nums):
            lo = (
                float(lower[elem_idx])
                if isinstance(lower, (list, tuple))
                else (float(lower) if lower is not None else None)
            )
            hi = (
                float(upper[elem_idx])
                if isinstance(upper, (list, tuple))
                else (float(upper) if upper is not None else None)
            )
            if lo is not None and v < lo:
                bound_violations.append({"input_idx": idx, "elem_idx": elem_idx, "value": v, "lower": lo})
            if hi is not None and v > hi:
                bound_violations.append({"input_idx": idx, "elem_idx": elem_idx, "value": v, "upper": hi})

    failed_gates: list[str] = []
    if fuzz_violations:
        failed_gates.append(
            f"KS-INV-FUZZ: {len(fuzz_violations)}/{len(extreme_inputs)} extreme inputs raised exception or NaN/Inf"
        )
    if bound_violations:
        failed_gates.append(
            f"KS-INV-BOUNDS: {len(bound_violations)} bound violation(s) outside [{lower}, {upper}]"
        )

    passed = not failed_gates
    return {
        "gate": "KS-INV-FUZZ/KS-INV-BOUNDS",
        "name": "bounds_and_fuzz",
        "passed": passed,
        "failed_gates": failed_gates,
        "metrics": {
            "n_inputs": len(extreme_inputs),
            "n_fuzz_violations": len(fuzz_violations),
            "n_bound_violations": len(bound_violations),
            "sample_fuzz_violations": fuzz_violations[:5],
            "sample_bound_violations": bound_violations[:5],
        },
        "details": "PASS" if passed else "; ".join(failed_gates),
    }


def check_monotonicity(
    fn: Callable[[Any], float],
    ordered_inputs: Sequence[Any],
    direction: str = "nondecreasing",
    tol: float = 1e-9,
) -> dict[str, Any]:
    """Check monotonic ordering across ordered_inputs (KS-INV-MONO)."""
    valid_dirs = {
        "nondecreasing",
        "nonincreasing",
        "increasing",
        "strictly_increasing",
        "decreasing",
        "strictly_decreasing",
    }
    if direction not in valid_dirs:
        raise ValueError(f"Unsupported direction {direction!r}; expected one of {sorted(valid_dirs)}")
    if len(ordered_inputs) < 2:
        raise ValueError("ordered_inputs must have at least 2 elements")

    outputs: list[float] = []
    violations: list[dict[str, Any]] = []
    for idx, inp in enumerate(ordered_inputs):
        try:
            y = float(fn(inp))
        except Exception as exc:
            violations.append({"index": idx, "error": f"{type(exc).__name__}: {exc}"})
            outputs.append(math.nan)
            continue
        if not math.isfinite(y):
            violations.append({"index": idx, "error": f"non-finite output {y}"})
        outputs.append(y)

    worst_violation = 0.0
    for i in range(len(outputs) - 1):
        y0, y1 = outputs[i], outputs[i + 1]
        if not (math.isfinite(y0) and math.isfinite(y1)):
            continue
        delta = y1 - y0
        ok = True
        viol_mag = 0.0
        if direction == "nondecreasing":
            ok = delta >= -tol
            viol_mag = max(0.0, -delta)
        elif direction == "nonincreasing":
            ok = delta <= tol
            viol_mag = max(0.0, delta)
        elif direction in ("increasing", "strictly_increasing"):
            ok = delta > tol
            viol_mag = max(0.0, tol - delta)
        elif direction in ("decreasing", "strictly_decreasing"):
            ok = delta < -tol
            viol_mag = max(0.0, delta + tol)
        if not ok:
            worst_violation = max(worst_violation, viol_mag)
            violations.append({"pair": [i, i + 1], "y0": y0, "y1": y1, "delta": delta})

    passed = len(violations) == 0
    failed_gates = (
        []
        if passed
        else [
            f"KS-INV-MONO: {len(violations)} monotonicity violation(s) for '{direction}' "
            f"(worst_violation={worst_violation:.3e}, tol={tol:.3e})"
        ]
    )
    return {
        "gate": "KS-INV-MONO",
        "name": f"monotonicity[{direction}]",
        "passed": passed,
        "failed_gates": failed_gates,
        "metrics": {
            "n_inputs": len(ordered_inputs),
            "direction": direction,
            "worst_violation": worst_violation,
            "n_violations": len(violations),
            "sample_violations": violations[:5],
        },
        "details": "PASS" if passed else failed_gates[0],
    }


def check_conservation(
    fn: Callable[[Any], Any],
    inputs: Sequence[Any],
    invariant_fn: Callable[[Any], Any],
    tol: float = 1e-6,
) -> dict[str, Any]:
    """Check |invariant_fn(fn(x)) - invariant_fn(x)| <= tol across inputs (KS-INV-CONSERVE)."""
    if not inputs:
        raise ValueError("inputs cannot be empty")

    max_drift = 0.0
    violations: list[dict[str, Any]] = []
    for idx, x in enumerate(inputs):
        try:
            inv_before = invariant_fn(x)
            y = fn(x)
            inv_after = invariant_fn(y)
            abs_err, _, shape_ok = _max_abs_and_rel_diff(inv_after, inv_before)
            if not shape_ok or not math.isfinite(abs_err):
                max_drift = math.inf
                violations.append({"input_idx": idx, "error": "non-finite or mismatched invariant shape"})
                continue
            if abs_err > max_drift:
                max_drift = abs_err
            if abs_err > tol:
                violations.append(
                    {"input_idx": idx, "before": inv_before, "after": inv_after, "drift": abs_err}
                )
        except Exception as exc:
            violations.append({"input_idx": idx, "error": f"{type(exc).__name__}: {exc}"})

    passed = len(violations) == 0
    failed_gates = (
        []
        if passed
        else [f"KS-INV-CONSERVE: {len(violations)}/{len(inputs)} conservation drift(s) > tol={tol:.3e} (max={max_drift:.3e})"]
    )
    return {
        "gate": "KS-INV-CONSERVE",
        "name": "conservation",
        "passed": passed,
        "failed_gates": failed_gates,
        "metrics": {
            "n_inputs": len(inputs),
            "max_drift": max_drift,
            "tol": tol,
            "n_violations": len(violations),
            "sample_violations": violations[:5],
        },
        "details": "PASS" if passed else failed_gates[0],
    }


def check_scaling_homogeneity(
    fn: Callable[[Any], Any],
    inputs: Sequence[Any],
    scale_factors: Sequence[float],
    degree: float = 1.0,
    tol: float = 1e-5,
) -> dict[str, Any]:
    """Check fn(k * x) ≈ (k ** degree) * fn(x) for homogeneous scaling invariance (KS-INV-SCALE)."""
    if not inputs:
        raise ValueError("inputs cannot be empty")
    if not scale_factors:
        raise ValueError("scale_factors cannot be empty")

    max_abs_err = 0.0
    max_rel_err = 0.0
    violations: list[dict[str, Any]] = []

    for idx, x in enumerate(inputs):
        try:
            fx = fn(x)
        except Exception as exc:
            violations.append({"input_idx": idx, "error": f"{type(exc).__name__}: {exc}"})
            continue

        for k in scale_factors:
            kf = float(k)
            try:
                factor = kf ** degree
                if isinstance(factor, complex) or not math.isfinite(float(factor)):
                    violations.append({"input_idx": idx, "scale": kf, "error": "invalid scale^degree"})
                    continue
                lhs = fn(_scale_input(x, kf))
                rhs = _scale_input(fx, float(factor))
                abs_err, rel_err, shape_ok = _max_abs_and_rel_diff(lhs, rhs)
                if not shape_ok or not math.isfinite(abs_err):
                    max_abs_err = math.inf
                    max_rel_err = math.inf
                    violations.append({"input_idx": idx, "scale": kf, "error": "non-finite or shape mismatch"})
                    continue
                if abs_err > max_abs_err:
                    max_abs_err = abs_err
                if rel_err > max_rel_err:
                    max_rel_err = rel_err
                if rel_err > tol:
                    violations.append(
                        {"input_idx": idx, "scale": kf, "abs_err": abs_err, "rel_err": rel_err}
                    )
            except Exception as exc:
                violations.append({"input_idx": idx, "scale": kf, "error": f"{type(exc).__name__}: {exc}"})

    passed = len(violations) == 0
    failed_gates = (
        []
        if passed
        else [
            f"KS-INV-SCALE: {len(violations)} scaling homogeneity violation(s) "
            f"(degree={degree}, max_abs={max_abs_err:.3e}, max_rel={max_rel_err:.3e}, tol={tol:.3e})"
        ]
    )
    return {
        "gate": "KS-INV-SCALE",
        "name": f"scaling_homogeneity[deg={degree}]",
        "passed": passed,
        "failed_gates": failed_gates,
        "metrics": {
            "n_inputs": len(inputs),
            "n_scales": len(scale_factors),
            "degree": degree,
            "max_abs_err": max_abs_err,
            "max_rel_err": max_rel_err,
            "n_violations": len(violations),
            "sample_violations": violations[:5],
        },
        "details": "PASS" if passed else failed_gates[0],
    }


def format_markdown(suite: dict[str, Any]) -> str:
    lines = [
        f"### Theory Forge Invariant Suite: **{suite['verdict']}**",
        f"- **Checks Passed**: `{suite['passed_count']}/{suite['total_count']}`",
    ]
    for chk in suite["checks"]:
        tag = "PASS" if chk.get("passed") else "FAIL"
        lines.append(f"- **`{chk.get('gate', 'UNKNOWN')}` ({chk.get('name', 'unnamed')})**: `{tag}` — {chk.get('details', '')}")
    if suite["failed_gates"]:
        lines.append("- **Failed Invariant Kill-Switches**:")
        for g in suite["failed_gates"]:
            lines.append(f"  - `{g}`")
    return "\n".join(lines)


VALID_INVARIANT_GATES = {
    "KS-INV-GRAD",
    "KS-INV-JAC",
    "KS-INV-FUZZ",
    "KS-INV-BOUNDS",
    "KS-INV-FUZZ/KS-INV-BOUNDS",
    "KS-INV-MONO",
    "KS-INV-CONSERVE",
    "KS-INV-SCALE",
}


def run_invariant_suite(
    results: list[dict[str, Any]],
    *,
    required_gates: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Aggregate invariant check results into PASS/REJECT verdict with anti-forgery validation."""
    failed_gates: list[str] = []
    passed_count = 0
    seen_gates: set[str] = set()

    if not results:
        failed_gates.append("KS-INV-EMPTY: invariant suite requires at least 1 valid check")

    for idx, chk in enumerate(results):
        if not isinstance(chk, dict):
            failed_gates.append(f"KS-INV-INVALID: check[{idx}] is not a dict")
            continue
        gate_id = chk.get("gate")
        passed_val = chk.get("passed")
        if not isinstance(gate_id, str) or gate_id not in VALID_INVARIANT_GATES:
            failed_gates.append(f"KS-INV-INVALID: check[{idx}] has unrecognized/missing gate '{gate_id}'")
            continue
        if not isinstance(passed_val, bool):
            failed_gates.append(f"KS-INV-INVALID: check[{idx}] ('{gate_id}') has non-bool 'passed'")
            continue
        for part in gate_id.split("/"):
            seen_gates.add(part)
        seen_gates.add(gate_id)
        if passed_val:
            passed_count += 1
        else:
            gates = chk.get("failed_gates") or [f"{gate_id}: check failed"]
            failed_gates.extend(str(g) for g in gates)

    if required_gates:
        missing = [g for g in required_gates if g not in seen_gates]
        if missing:
            failed_gates.append(f"KS-INV-MISSING: required gate(s) not executed: {missing}")

    verdict = "PASS" if not failed_gates else "REJECT"
    suite: dict[str, Any] = {
        "verdict": verdict,
        "passed_count": passed_count,
        "failed_count": len(results) - passed_count,
        "total_count": len(results),
        "failed_gates": failed_gates,
        "checks": results,
    }
    suite["markdown"] = format_markdown(suite)
    return suite


def _load_module(module_path: Path) -> Any:
    resolved = module_path.resolve()
    if not resolved.is_file():
        raise FileNotFoundError(f"Module file not found: {resolved}")
    parent = str(resolved.parent)
    added_parent = parent not in sys.path
    if added_parent:
        sys.path.insert(0, parent)
    try:
        spec = importlib.util.spec_from_file_location("tf_invariant_target", str(resolved))
        if spec is None or spec.loader is None:
            raise ImportError(f"Could not load module spec from {resolved}")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        if added_parent and parent in sys.path:
            sys.path.remove(parent)


def run_self_test() -> int:
    # 1. KS-INV-GRAD: PASS & intentional sign-error REJECT
    f_scalar = lambda x: x[0] ** 2 + 3.0 * x[0] * x[1] + math.sin(x[1])
    grad_ok = lambda x: [2.0 * x[0] + 3.0 * x[1], 3.0 * x[0] + math.cos(x[1])]
    grad_bad = lambda x: [2.0 * x[0] + 3.0 * x[1], 3.0 * x[0] - math.cos(x[1])]  # deliberate sign error
    pts = [[0.5, -0.3], [1.2, 0.7], [-0.8, 1.5]]
    r_g_pass = check_finite_diff_gradient(f_scalar, grad_ok, pts)
    r_g_fail = check_finite_diff_gradient(f_scalar, grad_bad, pts)
    # 1b. M8 scale-aware step & tolerance regression (large x=1e12 PASS + tiny 1e-8 zero-grad REJECT)
    r_g_big = check_finite_diff_gradient(lambda x: x[0] ** 2, lambda x: [2.0 * x[0]], [[1e12]])
    assert r_g_big["passed"], r_g_big
    r_g_tiny_zero = check_finite_diff_gradient(lambda x: 1e-8 * x[0], lambda x: [0.0], [[1.0]])
    assert not r_g_tiny_zero["passed"], r_g_tiny_zero

    # 1c. M2 anti-forgery & Nit4 bound-length regression
    assert run_invariant_suite([])["verdict"] == "REJECT"
    assert run_invariant_suite([{"passed": True}])["verdict"] == "REJECT"
    r_short_lo = check_bounds_and_fuzz(lambda x: [1.0, 2.0], [0.0], lower=[0.0])
    assert not r_short_lo["passed"] and any("KS-INV-BOUNDS" in g for g in r_short_lo["failed_gates"]), r_short_lo

    # 2. KS-INV-JAC: PASS & intentional sign-error REJECT
    f_vec = lambda x: [x[0] * x[1], math.exp(x[0]) - x[1] ** 2]
    jac_ok = lambda x: [[x[1], x[0]], [math.exp(x[0]), -2.0 * x[1]]]
    jac_bad = lambda x: [[x[1], x[0]], [math.exp(x[0]), 2.0 * x[1]]]  # deliberate sign error
    r_j_pass = check_finite_diff_jacobian(f_vec, jac_ok, pts)
    r_j_fail = check_finite_diff_jacobian(f_vec, jac_bad, pts)
    assert r_j_pass["passed"], r_j_pass
    assert not r_j_fail["passed"] and any("KS-INV-JAC" in g for g in r_j_fail["failed_gates"]), r_j_fail

    # 3. KS-INV-FUZZ: PASS & NaN/exception REJECT
    extremes = [0.0, 1e-300, -1e-300, 1e100, -1e100]
    r_fz_pass = check_bounds_and_fuzz(lambda x: math.tanh(max(-50.0, min(50.0, x))), extremes, lower=-1.0, upper=1.0)
    r_fz_nan = check_bounds_and_fuzz(
        lambda x: float("nan") if x == 0.0 else math.tanh(max(-50.0, min(50.0, x))), extremes
    )
    r_fz_exc = check_bounds_and_fuzz(lambda x: 1.0 / x, extremes)
    assert r_fz_pass["passed"], r_fz_pass
    assert not r_fz_nan["passed"] and any("KS-INV-FUZZ" in g for g in r_fz_nan["failed_gates"]), r_fz_nan
    assert not r_fz_exc["passed"] and any("KS-INV-FUZZ" in g for g in r_fz_exc["failed_gates"]), r_fz_exc

    # 4. KS-INV-BOUNDS: PASS & out-of-bounds REJECT
    r_bd_pass = check_bounds_and_fuzz(lambda x: math.tanh(x), [-10.0, 0.0, 10.0], lower=-1.0, upper=1.0)
    r_bd_fail = check_bounds_and_fuzz(lambda x: 2.0 * math.tanh(x), [-10.0, 0.0, 10.0], lower=-1.0, upper=1.0)
    assert r_bd_pass["passed"], r_bd_pass
    assert not r_bd_fail["passed"] and any("KS-INV-BOUNDS" in g for g in r_bd_fail["failed_gates"]), r_bd_fail

    # 5. KS-INV-MONO: PASS & REJECT
    grid = [-2.0, -1.0, 0.0, 1.0, 2.0, 3.0]
    r_m_pass = check_monotonicity(lambda x: x ** 3 + x, grid, direction="nondecreasing")
    r_m_fail = check_monotonicity(lambda x: math.sin(x), [0.0, 1.0, 2.0, 3.0, 4.0], direction="nondecreasing")
    assert r_m_pass["passed"], r_m_pass
    assert not r_m_fail["passed"] and any("KS-INV-MONO" in g for g in r_m_fail["failed_gates"]), r_m_fail

    # 6. KS-INV-CONSERVE: PASS (2D rotation preserves energy) & REJECT (damped step loses energy)
    theta = 0.73
    c, s = math.cos(theta), math.sin(theta)
    rot_step = lambda v: [c * v[0] - s * v[1], s * v[0] + c * v[1]]
    damp_step = lambda v: [0.9 * v[0], 0.9 * v[1]]
    energy = lambda v: v[0] ** 2 + v[1] ** 2
    vecs = [[1.0, 0.0], [0.6, -0.8], [2.5, 1.5]]
    r_c_pass = check_conservation(rot_step, vecs, energy, tol=1e-9)
    r_c_fail = check_conservation(damp_step, vecs, energy, tol=1e-6)
    assert r_c_pass["passed"], r_c_pass
    assert not r_c_fail["passed"] and any("KS-INV-CONSERVE" in g for g in r_c_fail["failed_gates"]), r_c_fail

    # 7. KS-INV-SCALE: PASS (homogeneous deg 1 & 2) & REJECT (affine bias breaks homogeneity)
    lin_op = lambda v: [2.0 * v[0] + v[1], -v[0] + 3.0 * v[1]]
    quad_op = lambda v: v[0] ** 2 + v[1] ** 2
    affine_op = lambda v: [2.0 * v[0] + 1.0, -v[0] + 3.0 * v[1]]
    r_s_pass1 = check_scaling_homogeneity(lin_op, vecs, [0.5, 2.0, 10.0], degree=1.0, tol=1e-6)
    r_s_pass2 = check_scaling_homogeneity(quad_op, vecs, [0.5, 3.0], degree=2.0, tol=1e-6)
    r_s_fail = check_scaling_homogeneity(affine_op, vecs, [0.5, 2.0], degree=1.0, tol=1e-5)
    assert r_s_pass1["passed"] and r_s_pass2["passed"], (r_s_pass1, r_s_pass2)
    assert not r_s_fail["passed"] and any("KS-INV-SCALE" in g for g in r_s_fail["failed_gates"]), r_s_fail

    # 8. Suite aggregation check
    suite_pass = run_invariant_suite([r_g_pass, r_j_pass, r_fz_pass, r_bd_pass, r_m_pass, r_c_pass, r_s_pass1])
    assert suite_pass["verdict"] == "PASS" and suite_pass["passed_count"] == 7, suite_pass
    suite_fail = run_invariant_suite([r_g_fail, r_j_fail, r_fz_nan, r_bd_fail, r_m_fail, r_c_fail, r_s_fail])
    assert suite_fail["verdict"] == "REJECT" and len(suite_fail["failed_gates"]) == 7, suite_fail

    print("CHECK_INVARIANTS_SELF_TEST_PASS=7/7 (14 PASS+REJECT checks + suite)")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="/theory-forge v2.0 numerical & physical invariant falsifier")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--module", help="Path to Python probe module defining get_invariants() -> list[dict]")
    group.add_argument("--self-test", action="store_true", help="Run built-in PASS+REJECT self-tests for all 7 checks")
    parser.add_argument("--json", action="store_true", help="Print structured JSON output instead of Markdown")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    mod = _load_module(Path(args.module))
    if not hasattr(mod, "get_invariants") or not callable(mod.get_invariants):
        print(f"ERROR: module '{args.module}' must define callable get_invariants() -> list[dict]", file=sys.stderr)
        return 2

    results = mod.get_invariants()
    suite = run_invariant_suite(list(results))
    if args.json:
        payload = _json_safe({k: v for k, v in suite.items() if k != "markdown"})
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(suite["markdown"])
    return 0 if suite["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
