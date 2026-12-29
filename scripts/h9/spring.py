#!/usr/bin/env python3
"""spring — interface feel from a real damped spring, as a seek-safe ease the GSAP timeline can use.

A mass of 1 on a spring of stiffness k with damping c starts at x = 0 with velocity v0 and is pulled to x = 1:

    x'' = -k (x - 1) - c x'

The motion is integrated here in Python (RK4, 1/4000 s steps) and sampled into a table. GSAP 3 accepts any function
of progress as an ease, and the repo's runtime does not bundle CustomEase, so the ease is emitted as a plain JS
function that interpolates that table linearly: a pure function of progress, so every frame can be seeked and
renders the same. No dependency, no network.

Four named feels with fixed numbers (overshoot = how far past 1 it goes; settle = the time after which |x − 1| stays
under 0.5 %):

    snap    k 900  c 60    critically damped: no overshoot, settles in ≤ 0.28 s   (presses, toggles, checks)
    soft    k 300  c 28.4  overshoot ≤ 2 %,  settles in ≤ 0.45 s                  (releases, sheets, rows)
    bounce  k 340  c 22.1  overshoot 8–12 %, settles in ≤ 0.6 s                   (small things: badges, dots)
    heavy   k 150  c 18.4  overshoot ≤ 4 %,  settles in ≤ 0.7 s                   (big surfaces moving far)

    feel("soft")          -> Feel(ease=<JS function expression>, dur=settle seconds, overshoot, name)
    exit_of("soft")       -> Feel for leaving: 60–70 % of the entrance time on an accelerating curve
    runtime_js()          -> one JS statement defining window.H9SP = {snap, soft, bounce, heavy, exit} (put it in the
                             timeline script once; tweens then write ease: H9SP.soft)
    use(X)                -> adds runtime_js() to a build once (X.tw) and returns the JS name "H9SP"

    python3 scripts/h9/spring.py --selftest       # checks every feel against the bounds above
    python3 scripts/h9/spring.py --k 380 --c 12   # overshoot and settle time of any spring
"""
import argparse
import math
import sys
from dataclasses import dataclass

DT = 1.0 / 4000.0
TOL = 0.005               # settled = |x − 1| < 0.5 %
SAMPLES = 72              # table points over [0, settle] (linear interpolation between them)
EXIT_SHARE = 0.65         # an exit takes 65 % of the entrance time

FEELS = {
    #          k      c      v0   bounds: (max overshoot, min overshoot, max settle s)
    "snap":   (900.0, 60.0, 0.0, (0.0005, 0.0, 0.28)),
    "soft":   (300.0, 28.4, 0.0, (0.02, 0.0, 0.45)),
    "bounce": (340.0, 22.1, 0.0, (0.12, 0.08, 0.60)),
    "heavy":  (150.0, 18.4, 0.0, (0.04, 0.0, 0.70)),
}


@dataclass
class Feel:
    name: str
    ease: str          # a JS function expression of progress u in [0, 1]
    dur: float         # seconds: the settle time (use it as the tween duration)
    overshoot: float   # fraction past 1 (0.1 = 10 %)


def simulate(k, c, v0=0.0, t_max=3.0):
    """positions x(t) every DT from x(0) = 0, x'(0) = v0 toward 1 → list of x."""
    x = 0.0
    v = float(v0)
    xs = [x]
    n = int(t_max / DT)

    def acc(xx, vv):
        return -k * (xx - 1.0) - c * vv

    for _ in range(n):
        k1x = v
        k1v = acc(x, v)
        k2x = v + 0.5 * DT * k1v
        k2v = acc(x + 0.5 * DT * k1x, v + 0.5 * DT * k1v)
        k3x = v + 0.5 * DT * k2v
        k3v = acc(x + 0.5 * DT * k2x, v + 0.5 * DT * k2v)
        k4x = v + DT * k3v
        k4v = acc(x + DT * k3x, v + DT * k3v)
        x = x + DT * (k1x + 2 * k2x + 2 * k3x + k4x) / 6.0
        v = v + DT * (k1v + 2 * k2v + 2 * k3v + k4v) / 6.0
        xs.append(x)
    return xs


def measure(xs):
    """(overshoot fraction, settle seconds) of a sampled response."""
    peak = max(xs)
    over = max(0.0, peak - 1.0)
    last_out = 0
    for i in range(len(xs)):
        if abs(xs[i] - 1.0) >= TOL:
            last_out = i
    settle = (last_out + 1) * DT
    return over, settle


def table(xs, settle, n=SAMPLES):
    """n + 1 values of x at evenly spaced moments over [0, settle]; the last one is pinned to 1 so the tween ends at
    exactly its target (the residual there is under 0.5 % by definition of settle)."""
    out = []
    for j in range(n + 1):
        tt = settle * j / n
        i = int(round(tt / DT))
        if i >= len(xs):
            i = len(xs) - 1
        out.append(xs[i])
    out[-1] = 1.0
    return out


def js_fn(vals):
    """a JS ease function from a table: linear interpolation, clamped to [0, 1] input."""
    nums = ",".join(f"{v:.4f}" for v in vals)
    n = len(vals) - 1
    return ("((T)=>(u)=>{if(u<=0)return 0;if(u>=1)return 1;const f=u*" + str(n)
            + ",i=Math.floor(f),r=f-i;return T[i]+(T[i+1]-T[i])*r;})([" + nums + "])")


_CACHE = {}


def solve(k, c, v0=0.0):
    """Feel for any spring (name 'custom')."""
    xs = simulate(k, c, v0)
    over, settle = measure(xs)
    return Feel("custom", js_fn(table(xs, settle)), round(settle, 3), over), xs


def feel(name):
    """the named feel → Feel(ease, dur, overshoot)."""
    if name in _CACHE:
        return _CACHE[name]
    if name not in FEELS:
        raise SystemExit(f"spring：没有叫 {name!r} 的手感，可选 {', '.join(FEELS)}")
    k, c, v0, _b = FEELS[name]
    f, _xs = solve(k, c, v0)
    f.name = name
    _CACHE[name] = f
    return f


def exit_js():
    """the leaving curve: accelerating (power-2.4-like), 0 → 1, monotonic, no overshoot."""
    return "((u)=>{u=Math.max(0,Math.min(1,u));return Math.pow(u,2.4);})"


def exit_of(name):
    """the exit for a feel: EXIT_SHARE of its entrance time, accelerating."""
    f = feel(name)
    return Feel(name + "_exit", exit_js(), round(f.dur * EXIT_SHARE, 3), 0.0)


def runtime_js():
    parts = []
    for name in FEELS:
        parts.append(f"{name}:{feel(name).ease}")
    parts.append(f"exit:{exit_js()}")
    return "window.H9SP=window.H9SP||{" + ",".join(parts) + "};"


def use(X):
    """put the spring runtime in a build once; returns the JS name to reference (H9SP.soft …)."""
    if not getattr(X, "_h9sp", False):
        X.tw(runtime_js())
        X._h9sp = True
    return "H9SP"


def selftest():
    ok = True
    print(f"{'feel':<8}{'k':>7}{'c':>7}{'zeta':>7}{'overshoot':>11}{'settle s':>10}  bounds")
    for name, (k, c, v0, (omax, omin, smax)) in FEELS.items():
        xs = simulate(k, c, v0)
        over, settle = measure(xs)
        zeta = c / (2 * math.sqrt(k))
        good = omin <= over <= omax and settle <= smax
        if name == "snap":
            mono = True
            vals = table(xs, settle)
            for i in range(1, len(vals)):
                if vals[i] < vals[i - 1] - 1e-9:
                    mono = False
            for i in range(1, len(xs)):
                if xs[i] < xs[i - 1] - 1e-12:
                    mono = False
            good = good and mono
        print(f"{name:<8}{k:>7.0f}{c:>7.1f}{zeta:>7.3f}{over * 100:>10.2f}%{settle:>10.3f}  "
              f"overshoot {omin * 100:g}–{omax * 100:g} %, settle ≤ {smax} s{' , monotonic' if name == 'snap' else ''}  "
              + ("OK" if good else "FAIL"))
        ok = ok and good
        # the emitted table must reproduce the simulated curve
        vals = table(xs, settle)
        if abs(max(vals) - 1.0 - over) > 0.01:
            print(f"  table peak {max(vals):.4f} vs simulated {1 + over:.4f}: FAIL")
            ok = False
    ex = exit_of("soft")
    print(f"exit of soft: {ex.dur:.3f} s ({ex.dur / feel('soft').dur:.0%} of the entrance), accelerating")
    if not (0.6 <= ex.dur / feel("soft").dur <= 0.7):
        ok = False
    print("selftest:", "OK" if ok else "FAIL")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--k", type=float)
    ap.add_argument("--c", type=float)
    ap.add_argument("--v0", type=float, default=0.0)
    ap.add_argument("--js", help="print the JS ease of a named feel")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if a.k is not None and a.c is not None:
        f, _ = solve(a.k, a.c, a.v0)
        print(f"k {a.k:g} c {a.c:g} v0 {a.v0:g}: overshoot {f.overshoot * 100:.2f} %, settles in {f.dur:.3f} s")
        return
    if a.js:
        print(feel(a.js).ease)
        return
    ap.print_help()


if __name__ == "__main__":
    main()
