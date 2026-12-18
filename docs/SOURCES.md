# Research sources, provenance, and truthfulness

The references below explain the *real-world concept*. **They do not validate the invented numerical intensities of our fictional data centers.** Every seed fixture must carry `synthetic_illustrative` provenance and UI disclosure.

## Foundational definitions

1. U.S. Department of Energy, *Cooling Water Efficiency Opportunities for Federal Data Centers*:
   https://www.energy.gov/cmei/femp/cooling-water-efficiency-opportunities-federal-data-centers
   - Explains total facility energy / IT energy for PUE, and site water use / IT energy for WUE, including units of liters per kWh.
2. U.S. Department of Energy, *Best Practices Guide for Energy-Efficient Data Center Design*:
   https://www.energy.gov/sites/default/files/2024-07/best-practice-guide-data-center-design_0.pdf
   - Provides engineering discussion of efficiency metrics and cooling practices.
3. The Green Grid, *Water Usage Effectiveness (WUE): A Green Grid Data Center Sustainability Metric*, white paper 35:
   https://www.thegreengrid.org/system/files/store/WUE_v1.pdf
   - Describes water usage effectiveness and system boundary.

## For future research, not for fabricated fixture attribution

4. World Resources Institute, Aqueduct Water Risk Atlas:
   https://www.wri.org/data/aqueduct-water-risk-atlas
   - Resource for water-stress risk; never present stress scores as physical liters.
5. Google Cluster Data GitHub:
   https://github.com/google/cluster-data
   - Potential future real workload traces; not automatically representative of AI training workloads.
6. Lawrence Berkeley National Laboratory, *2024 United States Data Center Energy Usage Report*:
   https://doi.org/10.71468/P1WC7Q
   - Useful research context, not a source for arbitrary regional site intensities.

## Source-handling rules

- State which assumptions are entirely invented for this educational model.
- Do not invent citations to real individual Google, Amazon, Microsoft or other proprietary facilities.
- Explicitly distinguish **water consumption** (e.g., evaporated/consumed) versus **withdrawals** (removed from a source, some may return).
- PUE/WUE often describe annualized site-level aggregates; applying constants per job is a coarse approximation. Do not call it a measured job-level impact.
- A reported model output such as "X liters" is a **scenario estimate**, not water physically saved by running AquaCompute.
- If future research adds real data, record dataset edition, access date, license, aggregation, gaps and uncertainty; retain a fallback fully offline synthetic mode.
- No need to pull external APIs or scrape websites to ship MVP.
