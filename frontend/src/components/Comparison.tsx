import type { CompareResponse, Comparison as Pair, Policy } from "../api/types";
import {
  integer,
  number,
  policies,
  POLICY_DESCRIPTIONS,
  POLICY_LABELS,
  rate,
} from "../presentation";

function Interpretation({ pair }: { pair: Pair }) {
  const pct = pair.headline_total_water_change_pct;
  let headline = "Overall water change unavailable";
  if (!pair.service_parity)
    headline = "Different jobs completed — compare with care";
  else if (pct === 0) headline = "No modeled water difference";
  else if (pct !== null)
    headline =
      number(Math.abs(pct)) +
      "% " +
      (pct > 0 ? "lower" : "higher") +
      " modeled water";
  return (
    <div
      className={
        "interpretation " +
        (!pair.service_parity
          ? "caution"
          : pct !== null && pct > 0
            ? "comparable"
            : "neutral")
      }
    >
      <div className="interpretation-heading">
        <span className="mini-label">
          {POLICY_LABELS[pair.candidate_policy]} vs baseline
        </span>
        <span className={"tag " + (pair.service_parity ? "" : "warning")}>
          {pair.service_parity
            ? "Same completed job IDs"
            : "Unequal completed job IDs"}
        </span>
      </div>
      <h3>{headline}</h3>
      <p>
        {pair.service_parity
          ? "Strict service parity compares the exact completed-job sets, not just their counts."
          : "Overall water savings are suppressed. Lower total water may reflect different work being served."}
      </p>
      {pair.service_parity && pair.water_difference_l !== null && (
        <p className="field-note">
          Baseline minus candidate: {number(pair.water_difference_l)} L.
          Positive means lower candidate use; negative means higher.
        </p>
      )}
      {!pair.service_parity && (
        <div className="matched">
          <strong>
            Shared completed jobs only · {integer(pair.shared_job_count)} jobs
          </strong>
          <p>
            Baseline {number(pair.matched_job_totals.baseline.total_water_l)} L
            · {POLICY_LABELS[pair.candidate_policy]}{" "}
            {number(pair.matched_job_totals.candidate.total_water_l)} L
          </p>
          <p>
            Conditional change:{" "}
            {pair.matched_water_change_pct === null
              ? "N/A"
              : number(pair.matched_water_change_pct) + "%"}{" "}
            (baseline minus candidate).
          </p>
          <p className="field-note">
            This selected subset is not an unbiased estimate of equal
            full-workload service.
          </p>
        </div>
      )}
      {pair.warnings.length > 0 && (
        <ul className="warning-list">
          {pair.warnings.map((warning, i) => (
            <li key={i}>{warning}</li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default function Comparison({ result }: { result: CompareResponse }) {
  const runs = policies(result);
  const rows: { label: string; value: (run: Policy) => string }[] = [
    {
      label: "Completed / generated jobs",
      value: (p) =>
        integer(p.summary.jobs_completed) +
        " / " +
        integer(p.summary.jobs_generated),
    },
    {
      label: "Accepted / rejected jobs",
      value: (p) =>
        integer(p.summary.jobs_accepted) +
        " / " +
        integer(p.summary.jobs_rejected),
    },
    { label: "Acceptance rate", value: (p) => rate(p.summary.acceptance_rate) },
    {
      label: "IT energy served (kWh)",
      value: (p) => number(p.summary.it_energy_served_kwh),
    },
    {
      label: "Facility electricity (kWh)",
      value: (p) => number(p.summary.resources.facility_energy_kwh),
    },
    {
      label: "Operational carbon (kg CO₂e)",
      value: (p) => number(p.summary.resources.carbon_kg_co2e),
    },
    {
      label: "Electricity cost (USD)",
      value: (p) => "$" + number(p.summary.resources.electricity_cost_usd),
    },
    {
      label: "Water intensity (L / IT kWh served)",
      value: (p) => number(p.summary.water_per_it_kwh),
    },
    {
      label: "Deadline-compliant / missed jobs",
      value: (p) =>
        integer(p.summary.deadline_compliant_jobs) +
        " / " +
        integer(p.summary.deadline_missed_jobs),
    },
    {
      label: "On-time share of completed jobs",
      value: (p) => rate(p.summary.deadline_compliance_rate),
    },
    {
      label: "On-time share of generated jobs",
      value: (p) => rate(p.summary.deadline_service_rate),
    },
    {
      label: "Mean network latency (ms)",
      value: (p) => number(p.summary.mean_latency_ms),
    },
    {
      label: "p95 network latency (ms)",
      value: (p) => number(p.summary.p95_latency_ms),
    },
    {
      label: "Max network latency (ms)",
      value: (p) => number(p.summary.max_latency_ms),
    },
  ];
  return (
    <>
      <div
        className="kpi-grid"
        style={{ "--policy-count": runs.length } as React.CSSProperties}
      >
        {runs.map((run) => (
          <article
            className={"water-card " + run.algorithm}
            key={run.algorithm}
            aria-label={POLICY_LABELS[run.algorithm] + " water summary"}
          >
            <div className="card-title">
              <span className="policy-dot" />
              <h3>{POLICY_LABELS[run.algorithm]}</h3>
            </div>
            <p className="field-note">{POLICY_DESCRIPTIONS[run.algorithm]}</p>
            <p className="kpi-value" data-testid={run.algorithm + "-water"}>
              {number(run.summary.resources.total_water_l)}
              <span>L</span>
            </p>
            <p className="kpi-label">Estimated operational water</p>
            <dl className="water-breakdown">
              <div>
                <dt>Direct</dt>
                <dd>{number(run.summary.resources.direct_water_l)} L</dd>
              </div>
              <div>
                <dt>Indirect</dt>
                <dd>{number(run.summary.resources.indirect_water_l)} L</dd>
              </div>
            </dl>
            <div className="card-service">
              <strong>
                {integer(run.summary.jobs_completed)} /{" "}
                {integer(result.job_count)}
              </strong>
              <span>jobs completed</span>
            </div>
          </article>
        ))}
      </div>
      {runs.every((run) => run.summary.jobs_completed === 0) && (
        <div className="empty-notice" role="status">
          <strong>No jobs completed.</strong> Every job was rejected under these
          constraints. Zero resource use is not evidence of improved efficiency.
          Inspect the job outcomes below.
        </div>
      )}
      <Interpretation pair={result.comparison} />
      {result.multi_objective_comparison && (
        <Interpretation pair={result.multi_objective_comparison} />
      )}
      <section
        className="panel metrics-panel"
        aria-labelledby="tradeoffs-title"
      >
        <div className="section-heading">
          <div>
            <span className="eyebrow">Beyond water</span>
            <h3 id="tradeoffs-title">The service and resource trade-offs</h3>
          </div>
          <span className="tag">Modeled estimates</span>
        </div>
        <p className="field-note">
          Totals describe each policy's actual completed work. A higher
          conditional deadline rate does not mean every generated job was
          served.
        </p>
        <div
          className="table-scroll"
          role="region"
          aria-label="Policy metric comparison"
          tabIndex={0}
        >
          <table>
            <caption className="sr-only">
              Resource use and service quality, by policy
            </caption>
            <thead>
              <tr>
                <th scope="col">Metric</th>
                {runs.map((p) => (
                  <th scope="col" className={p.algorithm} key={p.algorithm}>
                    <span className="policy-dot" /> {POLICY_LABELS[p.algorithm]}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.label}>
                  <th scope="row">{row.label}</th>
                  {runs.map((p) => (
                    <td key={p.algorithm}>{row.value(p)}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {result.multi_objective && (
          <p className="field-note">
            Server-normalized water / carbon / cost / latency weights:{" "}
            {result.multi_objective.normalized_weights
              ?.map((v) => number(v, 3))
              .join(" / ")}
            . Subjective per-arrival scores are dimensionless, not comparable
            across jobs.
          </p>
        )}
      </section>
    </>
  );
}
