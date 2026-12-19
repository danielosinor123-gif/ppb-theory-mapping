"""Quick diagnostic for the quantum pair-bonding script:
null test (lambda=0), resonant, detuned. Checks heating, entropy, purity."""
import os
import importlib.util
import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "ppbq", os.path.join(_HERE, "parametric_pair_bonding_quantum.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

m.T_END = 30.0
te = np.linspace(0.0, 30.0, 601)

for wp, label, lam in [(2.25, "lambda=0 (null test)", 0.0),
                       (2.25, "resonant  ", 0.2),
                       (2.475, "detuned   ", 0.2)]:
    m.LAM = lam
    t, rhos = m.evolve(wp, te)
    n1, n2, S, VX, VP = m.analyze(t, rhos)
    idx = [0, 100, 200, 400, 600]
    print(f"{label} wp={wp}")
    for i in idx:
        rho = rhos[i]
        tr = np.real(np.trace(rho))
        pur = np.real(np.trace(rho @ rho))
        print(f"   t={t[i]:5.1f}  n1={n1[i]:6.3f}  n2={n2[i]:6.3f}  "
              f"S={S[i]:6.3f}  tr={tr:.6f}  purity={pur:.6f}")
    print()