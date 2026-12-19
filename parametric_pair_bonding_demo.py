"""
Parametric Pair Bonding -- mechanistic demo
============================================
Translation of arXiv:2612.28316 ("Gravitational Parametric Instability:
A Dynamical Route towards Quantum Gravity", C. Lin) into a molecular
vibration model.

The QG paper's transferable structure:
  1. A coherently driven "pump" mode (scalar oscillation in AdS)
     parametrically amplifies a target mode (gravitational wave).
  2. The amplification only occurs inside a MASS-DEPENDENT instability
     band ("tongue") -> in chemistry: isotope/bond selectivity.
  3. The interaction converts pump quanta into PAIRS of target
     excitations and entangles them -> in chemistry: one pump quantum
     splits into one correlated quantum in each of two bonds
     (Manley-Rowe stoichiometry), a "pair bond".
  4. The amplified fraction vanishes in the weak-backreaction limit
     -> in chemistry: the bath/pump stays cold while the target bond
     mode is strongly excited ("dark, cold bond activation").

All quantities are dimensionless, omega0 = 1 (one vibrational period
~ 16.7 fs for a 2000 cm^-1 C-H stretch; time unit ~ 0.27 fs).

Run:  python parametric_pair_bonding_demo.py
Outputs figures ppb_fig1..3 and a console summary.
"""

import numpy as np
from scipy.integrate import solve_ivp
from scipy.signal import hilbert
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

GAMMA = 0.005          # modal damping (rate)
SEED = 1e-6            # initial amplitude (thermal/vacuum seed)


# ----------------------------------------------------------------------------
# Part A: damped Mathieu equation  ->  instability "tongue" structure
#   y'' + 2g y' + w0^2 (1 + h cos(wp t)) y = 0,   wp = 2 w0 (1 + delta)
# Floquet analysis: growth rate = max Re(mu), mu = Log(eig(M))/T_period
# ----------------------------------------------------------------------------
def mathieu_growth(delta, h, w0=1.0, gamma=GAMMA):
    wp = 2.0 * w0 * (1.0 + delta)
    Tp = 2.0 * np.pi / wp

    def rhs(t, s, w0=w0, h=h, wp=wp, gamma=gamma):
        y, v = s
        a = w0 * w0 * (1.0 + h * np.cos(wp * t))
        return [v, -a * y - gamma * v]

    # monodromy matrix over one pump period: integrate the two ICs
    sol1 = solve_ivp(rhs, [0.0, Tp], [1.0, 0.0], rtol=1e-9, atol=1e-12)
    sol2 = solve_ivp(rhs, [0.0, Tp], [0.0, 1.0], rtol=1e-9, atol=1e-12)
    M = np.array([[sol1.y[0, -1], sol2.y[0, -1]],
                  [sol1.y[1, -1], sol2.y[1, -1]]])
    eig = np.linalg.eigvals(M).astype(complex)
    mu = np.log(eig) / Tp
    return float(np.max(mu.real))


def mathieu_trace(delta, h, w0=1.0, gamma=GAMMA, kappa=0.0, T_end=800.0,
                  n_pts=32000, seed=SEED):
    """Direct integration of the (optionally anharmonic) driven oscillator."""
    wp = 2.0 * w0 * (1.0 + delta)

    def rhs(t, s, w0=w0, h=h, wp=wp, gamma=gamma, kappa=kappa):
        y, v = s
        a = w0 * w0 * (1.0 + h * np.cos(wp * t))
        return [v, -a * y - kappa * y**3 - gamma * v]

    t_eval = np.linspace(0.0, T_end, n_pts)
    sol = solve_ivp(rhs, [0.0, T_end], [seed, 0.0], t_eval=t_eval,
                    rtol=1e-9, atol=1e-12)
    return sol.t, sol.y[0]


# ----------------------------------------------------------------------------
# Part B: cross-mode pair generation (sum-frequency parametric conversion)
#   x(t) = A cos(wp t)  (classical pump: cavity photon / Raman phonon)
#   y1'' + 2g y1' + w1^2 y1 + lam x y2 = 0
#   y2'' + 2g y2' + w2^2 y2 + lam x y1 = 0
#   resonance at wp = w1 + w2 : one pump quantum -> one quantum in each mode
# ----------------------------------------------------------------------------
def pair_trace(w1, w2, wp, lam, T_end=300.0, gamma=GAMMA, A=1.0,
               n_pts=30000, seed=SEED):
    def rhs(t, s, w1=w1, w2=w2, wp=wp, lam=lam, gamma=gamma, A=A):
        y1, v1, y2, v2 = s
        x = A * np.cos(wp * t)
        return [v1, -w1 * w1 * y1 - lam * x * y2 - gamma * v1,
                v2, -w2 * w2 * y2 - lam * x * y1 - gamma * v2]

    t_eval = np.linspace(0.0, T_end, n_pts)
    sol = solve_ivp(rhs, [0.0, T_end], [seed, 0.0, seed, 0.0],
                    t_eval=t_eval, rtol=1e-9, atol=1e-12)
    t, y1, y2 = sol.t, sol.y[0], sol.y[2]
    v1, v2 = sol.y[1], sol.y[3]
    E1 = 0.5 * (v1**2 + w1 * w1 * y1**2)
    E2 = 0.5 * (v2**2 + w2 * w2 * y2**2)
    return t, y1, y2, E1, E2


def fit_growth_rate(t, E, lo=0.2, hi=0.8):
    """Fit d/dt ln(sqrt(E)) over a mid-growth window."""
    m = (t >= lo * t[-1]) & (t <= hi * t[-1])
    amp = np.sqrt(E[m])
    p = np.polyfit(t[m], np.log(amp), 1)
    return float(p[0])


def envelope_correlation(t, y1, y2, lo_frac=0.5):
    m = t >= lo_frac * t[-1]
    e1 = np.abs(hilbert(y1[m]))
    e2 = np.abs(hilbert(y2[m]))
    return float(np.corrcoef(e1, e2)[0, 1])


# ----------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 72)
    print("PART A -- Instability tongue (Floquet) + isotope selectivity")
    print("=" * 72)

    # A1: growth-rate map over (detuning delta, pump depth h)
    deltas = np.linspace(-0.55, 0.55, 56)
    hs = np.linspace(0.0, 0.6, 31)
    G = np.zeros((len(hs), len(deltas)))
    for i, h in enumerate(hs):
        for j, d in enumerate(deltas):
            G[i, j] = mathieu_growth(d, h)
        if i % 10 == 0:
            print(f"  tongue map row {i}/{len(hs)} done")

    # A2: isotope point check -- pump fixed at wp = 2*w0(H);
    #     D substitution: w0(D) = w0(H)/sqrt(2)  =>  delta_D = sqrt(2)-1
    H_POINT = (0.0, 0.12)
    D_POINT = (np.sqrt(2.0) - 1.0, 0.12)
    g_H = mathieu_growth(*H_POINT)
    g_D = mathieu_growth(*D_POINT)
    print(f"\n  H  (delta={H_POINT[0]:+.3f}, h={H_POINT[1]}): growth rate = {g_H:+.5f}"
          f"  -> {'UNSTABLE (exponential amplification)' if g_H > 0 else 'stable'}")
    print(f"  D  (delta={D_POINT[0]:+.3f}, h={D_POINT[1]}): growth rate = {g_D:+.5f}"
          f"  -> {'UNSTABLE' if g_D > 0 else 'STABLE (same pump, bond untouched)'}")

    # Figure 1: tongue map with isotope markers
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    pcm = ax.pcolormesh(deltas, hs, G, cmap="coolwarm", shading="auto",
                        vmin=-0.02, vmax=0.05)
    cs = ax.contour(deltas, hs, G, levels=[0.0], colors="k", linewidths=1.2)
    ax.clabel(cs, fmt="threshold", fontsize=9)
    ax.scatter([H_POINT[0]], [H_POINT[1]], c="limegreen", s=90, zorder=5,
               edgecolors="k", label="H: inside tongue -> amplified")
    ax.scatter([D_POINT[0]], [D_POINT[1]], c="crimson", s=90, zorder=5,
               marker="X", edgecolors="k",
               label="D: outside tongue -> untouched")
    ax.set_xlabel(r"detuning  $\delta=\omega_p/2\omega_0-1$")
    ax.set_ylabel(r"pump depth  $h$")
    ax.set_title("Parametric instability tongue (mass-dependent band)\n"
                 "same pump activates H-stretch, not D-stretch")
    ax.legend(loc="upper left", fontsize=9)
    fig.colorbar(pcm, label="Floquet growth rate")
    fig.tight_layout()
    fig.savefig("ppb_fig1_tongue.png", dpi=160)
    plt.close(fig)

    # A3: time traces -- on tongue / off tongue / isotope / anharmonic satn
    fig, axs = plt.subplots(2, 2, figsize=(10.5, 7.2))

    t_on, y_on = mathieu_trace(0.0, 0.12, T_end=600.0)
    axs[0, 0].plot(t_on, np.abs(y_on), lw=0.7)
    axs[0, 0].set_yscale("log")
    axs[0, 0].set_title("On tongue (delta=0, h=0.12): exponential growth")
    axs[0, 0].set_xlabel("t (units of 1/omega0)")

    t_off, y_off = mathieu_trace(0.30, 0.12, T_end=600.0)
    axs[0, 1].plot(t_off, y_off, lw=0.7)
    axs[0, 1].set_title("Off tongue (delta=0.30): bounded / decaying")
    axs[0, 1].set_xlabel("t")

    t_H, y_H = mathieu_trace(0.0, 0.12, w0=1.0, T_end=600.0)
    # Deuterium: same pump wp=2, w0 = 1/sqrt(2)
    wD = 1.0 / np.sqrt(2.0)
    wp_pump = 2.0
    delta_D = wp_pump / (2.0 * wD) - 1.0
    t_D, y_D = mathieu_trace(delta_D, 0.12, w0=wD, T_end=600.0)
    axs[1, 0].plot(t_H, np.abs(y_H), lw=0.8, label="C-H  (on tongue)")
    axs[1, 0].plot(t_D, np.abs(y_D) + 1e-9, lw=0.8, label="C-D  (same pump)")
    axs[1, 0].set_yscale("log")
    axs[1, 0].set_title("Isotope selectivity: one pump, two bonds")
    axs[1, 0].set_xlabel("t")
    axs[1, 0].legend(fontsize=9)

    t_sat, y_sat = mathieu_trace(0.0, 0.30, kappa=0.10, T_end=1200.0)
    axs[1, 1].plot(t_sat, y_sat, lw=0.6)
    axs[1, 1].set_title("Anharmonism saturates the amplification\n"
                        "(kappa=0.10, h=0.30): finite bond excitation")
    axs[1, 1].set_xlabel("t")

    for a in axs.flat:
        a.set_ylabel("|y| (modal amplitude)")
    fig.suptitle("Degenerate parametric amplification of a bond-stretch mode",
                 y=1.00)
    fig.tight_layout()
    fig.savefig("ppb_fig2_traces.png", dpi=160)
    plt.close(fig)

    print()
    print("=" * 72)
    print("PART B -- Cross-mode pair generation (the 'pair bond')")
    print("=" * 72)
    w1, w2 = 1.0, 1.25          # two coupled bond-stretch modes
    lam = 0.20                  # pump-mode coupling (anharmonic / dipolar)
    wp_res = w1 + w2            # sum-frequency resonance: wp = w1 + w2
    wp_det = 1.10 * wp_res      # 10% detuned control

    t_r, y1_r, y2_r, E1_r, E2_r = pair_trace(w1, w2, wp_res, lam)
    t_d, y1_d, y2_d, E1_d, E2_d = pair_trace(w1, w2, wp_det, lam)

    s_res = fit_growth_rate(t_r, E1_r)
    s_det = fit_growth_rate(t_d, E1_d, lo=0.3, hi=0.9)
    corr = envelope_correlation(t_r, y1_r, y2_r)
    ratio = (E2_r / E1_r)[(t_r > 0.5 * t_r[-1])]
    print(f"\n  Resonant pump  wp = w1+w2 = {wp_res:.3f}:")
    print(f"    growth rate (fit)        = {s_res:.5f}   "
          f"(theory ~ lam*A/4 - gamma = {lam / 4 - GAMMA:.5f})")
    print(f"    envelope correlation E1~E2 = {corr:.4f}   <- pair lockstep")
    print(f"    energy ratio E2/E1       = {ratio.mean():.3f} +- {ratio.std():.4f}"
          f"   (Manley-Rowe: w2/w1 = {w2 / w1:.3f})")
    print(f"  Detuned pump (1.1x)        : growth rate = {s_det:+.5f}  -> no pair creation")

    fig, axs = plt.subplots(1, 2, figsize=(11.0, 4.6))
    axs[0].plot(t_r, E1_r, lw=1.0, label="bond 1 (mode w1)")
    axs[0].plot(t_r, E2_r, lw=1.0, label="bond 2 (mode w2)")
    axs[0].plot(t_d, E1_d, lw=1.0, ls="--", color="gray", label="detuned control")
    axs[0].set_yscale("log")
    axs[0].set_xlabel("t")
    axs[0].set_ylabel("modal energy E")
    axs[0].set_title("One pump quantum -> one correlated quantum per bond\n"
                     "(sum-frequency parametric conversion)")
    axs[0].legend(fontsize=9)

    m = t_r > 0.6 * t_r[-1]
    axs[1].plot(t_r[m], y1_r[m], lw=0.7, label="y1")
    axs[1].plot(t_r[m], y2_r[m], lw=0.7, label="y2")
    axs[1].set_xlabel("t")
    axs[1].set_ylabel("amplitude")
    axs[1].set_title(f"Phase-locked growth (corr = {corr:.3f})")
    axs[1].legend(fontsize=9)
    fig.tight_layout()
    fig.savefig("ppb_fig3_pair.png", dpi=160)
    plt.close(fig)

    print("\nFigures saved: ppb_fig1_tongue.png, ppb_fig2_traces.png, ppb_fig3_pair.png")