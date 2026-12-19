"""
Parametric Pair Bonding -- QUANTUM version
==========================================
Two anharmonic bond modes + a classical (undepleted, "cold") pump at
wp = w1 + w2.  Quantum treatment of the parametric pair conversion:

  H(t) = w1 a1'a1 + w2 a2'a2 + lam cos(wp t) (a1+a1')(a2+a2')
         + chi (n1^2 + n2^2)          [self-anharmonism saturates growth]
  Lindblad damping gamma on both modes.

Initial state: vacuum |0,0>  ->  SPONTANEOUS pair creation from vacuum,
exactly the QG-paper story (pump -> entangled graviton pairs).

Outputs:
  n1(t), n2(t)                      (saturation at a few quanta)
  S(t) = von Neumann entropy of one bond   (entanglement growth)
  Var(X1-X2), Var(P1+P2)            (two-mode squeezing, vacuum = 1)
  late-time |n,n> pair populations  (the "pair bond" Fock structure)
  off-resonant control (entanglement stays ~0)

Run: python parametric_pair_bonding_quantum.py
Figure: ppb_fig4_quantum.png
"""

import numpy as np
from scipy.integrate import solve_ivp
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---------------------------------------------------------------- parameters
N = 10                 # Fock truncation per mode
W1, W2 = 1.0, 1.25     # bond mode frequencies
LAM = 0.20             # pair-conversion (pump) coupling
CHI = 0.08             # self-anharmonism
GAM = 0.005            # modal damping
WP_RES = W1 + W2       # resonant pump
WP_DET = 1.5 * WP_RES  # far-off tongue control (forced response ~1%)
T_END = 300.0
N_T = 2400


def build_ops():
    a = np.diag(np.sqrt(np.arange(1, N)), k=1)          # annihilation
    I = np.eye(N)
    a1 = np.kron(a, I)
    a2 = np.kron(I, a)
    a1d, a2d = a1.conj().T, a2.conj().T
    n1 = a1d @ a1
    n2 = a2d @ a2
    V = (a1 + a1d) @ (a2 + a2d)                     # pair-conversion op
    H0 = W1 * n1 + W2 * n2 + CHI * (n1 @ n1 + n2 @ n2)
    return a1, a2, V, H0


def evolve(wp, t_eval):
    a1, a2, V, H0 = build_ops()
    n1 = a1.conj().T @ a1
    n2 = a2.conj().T @ a2

    def rhs(t, rho_flat):
        rho = rho_flat.reshape(N * N, N * N)
        H = H0 + LAM * np.cos(wp * t) * V
        dr = -1j * (H @ rho - rho @ H)
        for a in (a1, a2):
            ad = a.conj().T
            dr += GAM * (2 * a @ rho @ ad - ad @ a @ rho - rho @ ad @ a)
        return dr.ravel()

    rho0 = np.zeros((N * N, N * N), dtype=complex)
    rho0[0, 0] = 1.0                                    # vacuum |0,0>
    sol = solve_ivp(rhs, [0.0, T_END], rho0.ravel(), t_eval=t_eval,
                    method="DOP853", rtol=1e-8, atol=1e-10)
    rhos = sol.y.reshape(N * N, N * N, len(t_eval)).transpose(2, 0, 1)
    return sol.t, rhos


def analyze(t, rhos):
    a1, a2, V, H0 = build_ops()
    n1 = a1.conj().T @ a1
    n2 = a2.conj().T @ a2
    X1, X2 = (a1 + a1.conj().T) / np.sqrt(2), (a2 + a2.conj().T) / np.sqrt(2)
    P1, P2 = (a1 - a1.conj().T) / (1j * np.sqrt(2)), (a2 - a2.conj().T) / (1j * np.sqrt(2))

    n1_t, n2_t, S_t, VX_t, VP_t = [], [], [], [], []
    for rho in rhos:
        n1_t.append(np.real(np.trace(n1 @ rho)))
        n2_t.append(np.real(np.trace(n2 @ rho)))
        R = rho.reshape(N, N, N, N)          # R[a,b,c,d] = |a b><c d|
        rho1 = np.einsum("abcb->ac", R)      # trace out mode 2
        ev = np.linalg.eigvalsh(rho1)
        ev = np.clip(ev, 1e-12, None)
        S_t.append(float(-np.sum(ev * np.log(ev))))
        VX_t.append(np.real(np.trace((X1 - X2) @ rho @ (X1 - X2).conj().T)))
        VP_t.append(np.real(np.trace((P1 + P2) @ rho @ (P1 + P2).conj().T)))
    return (np.array(n1_t), np.array(n2_t), np.array(S_t),
            np.array(VX_t), np.array(VP_t))


if __name__ == "__main__":
    t_eval = np.linspace(0.0, T_END, N_T)
    print("evolving resonant pump...")
    t_r, rho_r = evolve(WP_RES, t_eval)
    print("evolving detuned control...")
    t_d, rho_d = evolve(WP_DET, t_eval)

    n1_r, n2_r, S_r, VX_r, VP_r = analyze(t_r, rho_r)
    n1_d, n2_d, S_d, VX_d, VP_d = analyze(t_d, rho_d)

    # late-time pair-state structure: populations of |n,n>
    rho_late = rho_r[-1]
    R_late = rho_late.reshape(N, N, N, N)      # R[a,b,c,d] = |a b><c d|
    pair_pop = [R_late[k, k, k, k].real for k in range(N)]

    print("=" * 72)
    print("QUANTUM PAIR GENERATION FROM VACUUM (resonant pump)")
    print("=" * 72)
    print(f"  max n1 = {n1_r.max():.3f}, max n2 = {n2_r.max():.3f} "
          f"(saturates at a few quanta via anharmonism)")
    print(f"  n2/n1 at late time = {n2_r[-1] / n1_r[-1]:.3f}  "
          f"(Manley-Rowe photon numbers: 1.000)")
    print(f"  energy ratio E2/E1 = {(W2 * n2_r[-1]) / (W1 * n1_r[-1]):.3f}  "
          f"(Manley-Rowe: {W2 / W1:.3f})")
    print(f"  max entanglement entropy S = {S_r.max():.4f} nats; "
          f"plateau (t>0.8T) = {S_r[t_r > 0.8 * T_END].mean():.4f}")
    print(f"  detuned control: max S = {S_d.max():.2e}  (stays ~0)")
    print(f"  two-mode squeezing: min Var(X1-X2) = {VX_r.min():.4f}, "
          f"min Var(P1+P2) = {VP_r.min():.4f}  (vacuum value = 1.0)")
    print("  late-time |n,n> populations:",
          ", ".join(f"n={k}:{pair_pop[k]:.3f}" for k in range(6)
                    if pair_pop[k] > 1e-3))

    fig, axs = plt.subplots(2, 2, figsize=(11.0, 7.6))
    axs[0, 0].plot(t_r, n1_r, lw=1.0, label="n1 (bond 1)")
    axs[0, 0].plot(t_r, n2_r, lw=1.0, label="n2 (bond 2)")
    axs[0, 0].set_title("Bond quanta grow together, then oscillate at the\n"
                        "anharmonic cap (bounded, no runaway heating)")
    axs[0, 0].set_xlabel("t")
    axs[0, 0].legend(fontsize=9)

    axs[0, 1].plot(t_r, S_r, lw=1.2, label="resonant pump")
    axs[0, 1].plot(t_d, S_d, lw=1.2, ls="--", color="gray", label="detuned control")
    axs[0, 1].set_title("Entanglement entropy of one bond\n"
                        "S = -Tr rho1 ln rho1")
    axs[0, 1].set_xlabel("t")
    axs[0, 1].set_ylabel("S (nats)")
    axs[0, 1].legend(fontsize=9)

    axs[1, 0].plot(t_r, VX_r, lw=1.0, label="Var(X1-X2)")
    axs[1, 0].plot(t_r, VP_r, lw=1.0, label="Var(P1+P2)")
    axs[1, 0].axhline(1.0, color="k", ls=":", lw=1.0, label="vacuum = 1")
    axs[1, 0].set_ylim(0, 1.4)
    axs[1, 0].set_title("Two-mode squeezing (variance below vacuum)")
    axs[1, 0].set_xlabel("t")
    axs[1, 0].legend(fontsize=9)

    ks = np.arange(6)
    axs[1, 1].bar(ks, [pair_pop[k] for k in ks], color="steelblue")
    axs[1, 1].set_xticks(ks)
    axs[1, 1].set_title("Late-time population of pair states |n,n>\n"
                        "the 'pair bond' Fock structure")
    axs[1, 1].set_xlabel("n (quanta per bond)")
    axs[1, 1].set_ylabel("P(|n,n>)")

    fig.suptitle("Quantum parametric pair bonding: entangled vibrational pairs "
                 "from vacuum + cold pump", y=1.00)
    fig.tight_layout()
    fig.savefig("ppb_fig4_quantum.png", dpi=160)
    plt.close(fig)
    print("\nFigure saved: ppb_fig4_quantum.png")