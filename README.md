# Parametric Pair Bonding - theory mapping note

Prepared for: Dr. Chunshan Lin (Jagiellonian University) - author of arXiv:2612.28316

Specific question: Does the mapping of your mass-dependent band + pair creation + entanglement-before-backreaction to a driven two-mode vibrational system look correct, or is the analogy forced where the physics differs?

## Read in this order
1. PARAMETRIC_PAIR_BONDING_PROPOSAL.md - section 1 mapping table and section 6 prior-art audit
2. ppb_fig1_tongue.png - isotope tongue (H inside, D outside, same pump)
3. ppb_fig4_quantum.png - vacuum to entangled pairs
4. parametric_pair_bonding_quantum.py - Lindblad model
5. parametric_pair_bonding_demo.py - classical model

## Headline results
- Isotope tongue: pump amplifies H (+0.0275 w0) while D stays stable (-0.0025 w0); band shifts as 1/sqrt(mu).
- Pair conversion: growth 0.0422 (theory 0.045), correlation 0.992, E2/E1 = 1.254 vs Manley-Rowe 1.250.
- Quantum from vacuum: entanglement entropy approx. 0.87 nats on-tongue vs 0.18 off-tongue; squeezing to 0.45 (vacuum = 1.0); n2/n1 = 1.002.

## Run
    pip install numpy scipy matplotlib
    python parametric_pair_bonding_demo.py
    python parametric_pair_bonding_quantum.py

## Full project
Master repository (proposal, validation plan, contacts, outreach drafts): https://github.com/danielosinor123-gif/parametric-pair-bonding

## Honest framing
Gravity does not act in molecules at chemical scales. What transfers from arXiv:2612.28316 is the dynamical architecture: driven pump, mass-dependent band, pair creation, vanishing back-reaction. Parametric vibrational excitation and polariton chemistry are prior art; this is their integration as a bonding mechanism. See the prior-art audit in the master repo proposal.

Seed: Lin, arXiv:2612.28316 (2026). Witness toolbox: Dorlis, Mavromatos & Sarkar, arXiv:2612.28593 (2026).
