"""
Logarithmic negativity for Parametric Pair Bonding (response to C. Lin critique).

For a MIXED bipartite state (Lindblad evolution), positive reduced von Neumann
entropy does NOT prove entanglement (mixing alone raises it).
Correct witness: logarithmic negativity
    E_N = log2 || rho^{T_B} ||_1
where rho^{T_B} is the partial transpose on mode 2 and ||.||_1 is the trace norm
(sum of |eigenvalues|). E_N > 0 proves entanglement (PPT criterion);
E_N = 0 is inconclusive in higher dimensions but rules out NPT entanglement.

Runs resonant (wp = w1+w2) and far-detuned control at the validated parameters.
Outputs console summary + ppb_fig5_lognegativity.png + CSV.
"""
import importlib.util
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "ppbq", os.path.join(HERE, "parametric_pair_bonding_quantum.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
m.N = 8                      # populations beyond n=3 are negligible at lam=0.2
N = m.N
m.T_END = 300.0
t_eval = np.linspace(0.0, 300.0, 61)


def log_negativity(rho):
    R = rho.reshape(N, N, N, N)                 # R[a,b,c,d] = |a b><c d|
    Rpt = np.transpose(R, (0, 3, 2, 1))          # partial transpose on mode 2
    ev = np.linalg.eigvalsh(Rpt.reshape(N * N, N * N).real if np.allclose(Rpt.imag, 0)
                             else Rpt.reshape(N * N, N * N))
    tnorm = np.sum(np.abs(ev))
    return float(np.log2(tnorm)) if tnorm > 0 else 0.0


for wp, label in [(m.WP_RES, "resonant"), (m.WP_DET, "detuned")]:
    print(f"evolving {label} (wp={wp:.3f}) ...", flush=True)
    t, rhos = m.evolve(wp, t_eval)
    n1, n2, S, VX, VP = m.analyze(t, rhos)
    EN = np.array([log_negativity(rho) for rho in rhos])
    np.savetxt(os.path.join(HERE, f"ppb_logneg_{label}.csv"),
               np.column_stack([t, n1, n2, S, EN]),
               delimiter=",", header="t,n1,n2,S_vN,logneg", comments="")
    print(f"  {label}: max E_N = {EN.max():.4f}, "
          f"plateau(t>240) E_N = {EN[t > 240].mean():.4f} +- {EN[t > 240].std():.4f}, "
          f"max S = {S.max():.4f}, late n1 = {n1[-1]:.3f}", flush=True)

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.plot(t, EN, lw=1.4, label="logarithmic negativity E_N")
    ax.plot(t, S / np.log(2), lw=1.0, ls="--", label="S_vN / ln2 (NOT an entanglement proof when mixed)")
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xlabel("t"); ax.set_ylabel("bits")
    ax.set_title(f"Entanglement witness under Lindblad mixing — {label} pump")
    ax.legend(fontsize=9); fig.tight_layout()
    fig.savefig(os.path.join(HERE, f"ppb_fig5_logneg_{label}.png"), dpi=160)
    plt.close(fig)
print("saved ppb_logneg_{resonant,detuned}.csv and ppb_fig5_logneg_*.png")
