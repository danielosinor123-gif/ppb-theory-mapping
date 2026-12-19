# CONCEPT NOTE — Parametric Pair Bonding (PPB)
### Quantum-controlled bond activation by instability-band engineering
*One-page concept note for collaborators / funding bodies — December 2026*

---

**One-line summary.** Use a coherently driven "pump" mode to parametrically amplify two coupled bond vibrations *inside a mass-dependent instability band*, converting pump quanta into **phase-locked, stoichiometric excitation pairs shared across two bonds** — a transient bonding element ("pair bond") that is neither a shared electron pair nor simple vibrational heating — with the pump/bath remaining cold.

**Why now.** (i) Vibrational strong coupling (VSC)/polariton chemistry has matured into a real platform that modifies ground-state reactivity and branching ratios in the dark (Ebbesen, Moran, and 2021–2025 theory), but its microscopic mechanism is still contested. (ii) Mode-/bond-selective chemistry is demonstrated (Zare, Crim: CH₃D + Cl; CH₄ on Pt) but only by *direct resonant* excitation, which is inefficient in condensed phase. (iii) Quantum-simulation and cavity-QED communities now routinely generate two-mode squeezed/entangled phonon pairs (e.g., arXiv:2410.11630; PRL 117, 277401), proving the mechanism is controllable. PPB imports this control into *chemical bonding* itself.

**Mechanism (four elements, all demonstrated in our demo `parametric_pair_bonding_demo.py` / `parametric_pair_bonding_quantum.py`).**
1. **Instability-band (tongue) engineering.** Driving a bond's stiffness at ω_p ≈ 2ω₀ (or two bonds at ω_p = ω₁+ω₂) produces exponential amplification only inside a Mathieu-type tongue whose position scales with ω₀ ∝ 1/√μ. *Design consequence:* one pump activates C–H but not C–D (isotope targeting by band structure, not by resonance absorption).
2. **Pair stoichiometry.** At sum-frequency resonance, one pump quantum down-converts into one quantum in *each* bond, phase-locked (envelope correlation 0.992 in demo), with energy ratio locked at ω₂/ω₁ (Manley–Rowe). The two bonds then share a correlated excitation pair — the "pair bond."
3. **Anharmonic saturation at a designed excitation level.** Mode anharmonism detunes the growing pair out of the tongue, capping excitation at a* ≈ √(2hω₀/3κ): controllable bond loosening without runaway heating.
4. **Cold, dark operation.** The pump is treated as an undepleted c-number field (cavity mode / electrical drive): the bath stays cold while the target bond is strongly amplified — a candidate explanation for "action in the dark" in VSC and a route to non-thermal, non-Arrhenius selectivity.

**What is new (honest delta).** Each ingredient exists in the physics literature: parametric OPOs with vibropolariton idlers (PRL 117, 277401, 2016), two-mode squeezed acoustic-mode entanglement (arXiv:2410.11630), tripartite parametric entanglement in cavity-QED (arXiv:2112.11608), a "chemical Manley–Rowe" for enzymatic energy flow (1982), and direct-resonance isotope selectivity. **Not found anywhere:** (a) tongue/band structure used as the *design parameter* for bond- and isotope-selective activation; (b) the parametric excitation *pair* treated as the bond-forming element with Manley–Rowe stoichiometry ("pair bond"); (c) the back-reaction-free limit exploited for cold, dark bond activation. PPB is an *integration* that reframes these as a chemical-bonding mechanism — to be cited honestly, never claimed as new physics of parametric amplification.

**Falsifiable predictions.**
1. Growth rate vs pump amplitude shows a sharp tongue, √(h²−h_th²) near center; anharmonic cap at a*.
2. H/D isotopologues in one sample: tongue shifts by √2 → selective activation of one.
3. 2D-IR cross-peaks grow superlinearly, phase-locked, with Manley–Rowe energy ratio.
4. Reaction yield without optical excitation of the target bond and with a cold bath (non-Arrhenius branching).
5. Quantum witnesses (borrowed from squeezed-graviton detection, arXiv:2612.28593): sub-Poissonian statistics, two-mode squeezing, bond–bond entanglement entropy.

**Platform shortlist.** (1) Low-barrier/bifurcated hydrogen bonds in enzyme active sites (pair bond = shared-proton correlation); (2) STM break junctions — electrical pump at 2ω or ω₁+ω₂, single-molecule scission, most actionable; (3) VSC microcavities — dark activation with built-in cold-bath control; (4) Si–C/Si–O oxysilane branching (ready comparative VSC data); (5) bridging metal hydrides M–H–M.

**Plan (12–24 months).** *Aim 1 (theory):* platform-specific parameter extraction (DFT + literature: ω's, anharmonicities, couplings, T₁/IVR), quantum master-equation model with squeezing/entanglement witnesses. *Aim 2 (simulation):* full tongue maps, isotope selectivity, saturation and decoherence budgets; race against IVR quantified. *Aim 3 (proposal):* joint experimental proposal (junction or cavity group) for the three headline signatures.

**Risks & mitigations.** IVR/T₁ competition (marginal at ~1 ps for C–H) → cavity collective coupling (Ω_R ∝ √N), cryogenics, or junction driving; anharmonic ladder leakage → smaller pump depth, shorter pulses; selectivity vs neighboring modes → tongue width h/4 vs mode spacing; entanglement claim → requires quantum model (in progress) before any experimental claim.

**Key references.** arXiv:2612.28316 (seed mechanism); arXiv:2612.28593 (witnesses); PRL 117, 277401 (2016); arXiv:2410.11630; arXiv:2112.11608; PubMed 7185062 (1982); Kovarskii JETP 83, 673 (1996); Annu. Rev. Phys. Chem. 73 (2022) polariton review; Chem. Rev. 124 (2024) molecular polaritons; Crim/Zare mode-selective chemistry (PubMed 16851984 et al.).

**Preliminary results (validated Dec 2026).** *Classical* (`parametric_pair_bonding_demo.py`): H growth +0.0275 ω₀ vs D −0.0025 ω₀ under identical pump (isotope tongue); pair growth 0.0422 (theory 0.045); envelope corr 0.992; E₂/E₁ = 1.254 vs 1.250. *Quantum* (`parametric_pair_bonding_quantum.py`, Lindblad master equation, vacuum → spontaneous pair creation, 10 quanta/mode, null test λ=0 stays exactly vacuum): entanglement-entropy plateau ≈ 0.87 nats (resonant) vs ≈ 0.13–0.18 nats (off-tongue control, ~5× contrast); two-mode squeezing to 0.45 in both combined quadratures (vacuum = 1.0); Manley–Rowe stoichiometry at the quantum level (n₂/n₁ = 1.002, E₂/E₁ = 1.252); late-time |n,n⟩ populations dominated by (0,0)+(1,1). Figures: `ppb_fig1..4*.png`; validation log: `diagnose_ppb_quantum.py`.