import type { CompareResponse, Metadata } from "../api/types";

export default function Methodology({
  metadata,
  result,
}: {
  metadata?: Metadata;
  result?: CompareResponse;
}) {
  const assumptions =
    result?.assumptions.model_boundary ?? metadata?.model_boundary;
  return (
    <section
      id="methodology"
      className="panel methodology"
      aria-labelledby="methodology-title"
    >
      <div className="section-heading">
        <div>
          <span className="eyebrow">Read the model, not just the result</span>
          <h2 id="methodology-title">What these numbers mean</h2>
        </div>
        <span className="tag">Transparent by design</span>
      </div>
      <p>
        AquaCompute is an educational experiment in workload placement. It
        estimates operational consumption using{" "}
        <strong>illustrative synthetic values</strong> for fictional facilities
        and generated jobs. These are not verified real-world water savings.
      </p>
      <div className="method-grid">
        <div>
          <span className="method-index">01 / Workload</span>
          <h3>One common starting point</h3>
          <p>
            A seed generates one immutable workload. Each policy processes the
            same arrivals with its own capacity state, enforcing eligibility,
            slots, latency and deadlines.
          </p>
        </div>
        <div>
          <span className="method-index">02 / Scheduling</span>
          <h3>Greedy, with trade-offs</h3>
          <p>
            Local-first minimizes feasible latency. Water-aware minimizes direct
            + indirect liters per arrival. Multi-objective weights normalized
            water, carbon, cost and latency. None sees future jobs or guarantees
            a global optimum.
          </p>
        </div>
        <div>
          <span className="method-index">03 / Comparison</span>
          <h3>Service comes first</h3>
          <p>
            Overall changes require the exact same completed-job IDs. Shared-job
            comparisons are conditional on a selected subset. Infeasible work is
            rejected, never queued or counted as water saved.
          </p>
        </div>
      </div>
      <details>
        <summary>Accounting equations and units</summary>
        <div className="equations">
          <p>
            <code>Facility energy [kWh] = IT energy [kWh] × PUE</code>
          </p>
          <p>
            <code>
              Direct water [L] = IT energy [kWh] × WUE proxy [L / IT kWh]
            </code>
          </p>
          <p>
            <code>
              Indirect water [L] = Facility energy [kWh] × grid water intensity
              [L / facility kWh]
            </code>
          </p>
          <p>
            <code>
              Total operational water [L] = Direct water + Indirect water
            </code>
          </p>
          <p>
            <code>
              Carbon [kg CO₂e] = Facility energy × grid carbon intensity
            </code>
          </p>
          <p>
            <code>
              Electricity cost [USD] = Facility energy × price per facility kWh
            </code>
          </p>
          <p>
            Direct water is not multiplied by PUE. WUE is an assumed on-site
            consumptive-intensity proxy; published water usage measures do not
            necessarily have the same boundary. Grid water is counted
            separately.
          </p>
        </div>
      </details>
      <details>
        <summary>Assumptions, boundaries and limitations</summary>
        <p>
          Constant intensities; homogeneous compute slots; simplified
          distance-based network latency. Excludes idle energy, capital and
          embodied impacts, water withdrawals, time-varying cooling dynamics,
          regional supply-chain effects, network transport energy, congestion,
          migration and rebound effects. No queues, retries or preemption.
        </p>
        <p>
          Scarcity changes a hypothetical cooling consumptive-intensity proxy;
          it does not turn a water-stress index into physical liters. Weights
          express preferences, not learned or scientifically optimal trade-offs.
          A single seed does not establish a population benefit.
        </p>
        {assumptions && (
          <ul>
            {assumptions.map((line, index) => (
              <li key={index}>{line}</li>
            ))}
          </ul>
        )}
        <p>
          Display values round to two decimals unless labeled otherwise; small
          nonzero values use a “less than” notation. Full-precision values
          remain in downloads. p95 latency uses nearest rank over completed
          jobs. N/A indicates an undefined or suppressed value.
        </p>
        <p>
          The public demo was verified on Render Free on December 22, 2026 at
          revision <code>6f34377</code>. The service may take time to wake after
          inactivity. Comparisons are bounded and processed one at a time.
          Response times can vary.
        </p>
      </details>
      <a href="https://github.com/vinetum/aquacompute-public/blob/main/docs/MODEL_SPEC.md">
        Read the scientific model →
      </a>
      <span className="link-divider">/</span>
      <a href="https://github.com/vinetum/aquacompute-public/blob/main/docs/SOURCES.md">
        Definitions and sources →
      </a>
    </section>
  );
}
