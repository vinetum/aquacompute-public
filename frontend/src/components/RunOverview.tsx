import type { CompareResponse, Policy } from "../api/types";
import {
  integer,
  number,
  policies,
  POLICY_LABELS,
  POLICY_DESCRIPTIONS,
  siteName,
} from "../presentation";
import Icon from "./Icon";

function PolicyName({ run }: { run: Policy }) {
  return (
    <span
      className={"pol " + run.algorithm}
      title={POLICY_DESCRIPTIONS[run.algorithm]}
    >
      <i className="policy-dot" aria-hidden="true" />
      {POLICY_LABELS[run.algorithm]}
    </span>
  );
}

// Use a shared, zero-based axis. Never round amounts before sizing segments.
function waterScale(runs: Policy[]) {
  const peak = Math.max(...runs.map((p) => p.summary.resources.total_water_l));
  if (peak === 0) return 1;
  const step = 10 ** (Math.floor(Math.log10(peak)) - 1);
  const rounded = Math.ceil(peak / step) * step;
  return Number.isFinite(rounded) && rounded > 0 ? rounded : peak;
}

function WaterRow({ run, max }: { run: Policy; max: number }) {
  const { resources: r, jobs_generated, jobs_completed } = run.summary;
  const portions = [r.direct_water_l, r.indirect_water_l];
  return (
    <article
      className="water-card barrow"
      aria-label={POLICY_LABELS[run.algorithm] + " water summary"}
    >
      <PolicyName run={run} />
      <span className="count">
        {integer(jobs_completed)}{" "}
        <small className="field-note">
          / {integer(jobs_generated)}
          <span className="mobile"> completed</span>
        </small>
      </span>
      <div className="track" aria-hidden="true">
        {portions.map((amount, i) => {
          const width = 100 * (amount / max);
          return (
            <div
              key={i}
              className={"segment " + run.algorithm + (i ? " hat" : "")}
              style={{ width: width + "%" }}
            >
              <span>{number(amount)}</span>
            </div>
          );
        })}
      </div>
      <div className="total" data-testid={run.algorithm + "-water"}>
        {number(r.total_water_l)}
        <small>L</small>
      </div>
      <div className="components">
        Direct {number(r.direct_water_l)} L · Grid-related{" "}
        {number(r.indirect_water_l)} L
      </div>
    </article>
  );
}

function ResourceSummary({ runs }: { runs: Policy[] }) {
  const metrics: [string, string, (run: Policy) => string][] = [
    [
      "Facility electricity",
      "kWh",
      (p) => number(p.summary.resources.facility_energy_kwh),
    ],
    ["Carbon", "kg CO₂e", (p) => number(p.summary.resources.carbon_kg_co2e)],
    [
      "Electricity cost",
      "USD",
      (p) => number(p.summary.resources.electricity_cost_usd),
    ],
    ["Mean latency", "ms", (p) => number(p.summary.mean_latency_ms)],
    ["Met deadline", "jobs", (p) => integer(p.summary.deadline_compliant_jobs)],
  ];
  return (
    <section className="panel compact-metrics">
      <h2>
        <a href="#tradeoffs-title" className="line">
          Resource trade-offs <Icon name="bars" />
        </a>
      </h2>
      <table>
        <thead>
          <tr>
            <th scope="col">Metric</th>
            {runs.map((run) => (
              <th key={run.algorithm} scope="col">
                <PolicyName run={run} />
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {metrics.map(([title, unit, value]) => (
            <tr key={title}>
              <th scope="row">
                {title} <small>{unit}</small>
              </th>
              {runs.map((run) => (
                <td key={run.algorithm}>{value(run)}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}

type Selection = {
  result: CompareResponse;
  job?: string;
  onSelect: (id: string) => void;
};
function Trace({
  result,
  runs,
  job,
  onSelect,
}: Selection & { runs: Policy[]; job: string }) {
  // Offer just the bounded decision previews and the current inspector selection.
  const choices = new Set(result.baseline.decisions.map((d) => d.job_id));
  choices.add(job);
  const height = runs.length * 60;
  return (
    <section className="panel trace">
      <div className="line">
        <h2>Decision trace</h2>
        <select
          className="trace-job"
          aria-label="Trace job"
          value={job}
          onChange={(e) => onSelect(e.target.value)}
        >
          {[...choices].map((id) => (
            <option key={id} value={id}>
              {id}
            </option>
          ))}
        </select>
      </div>
      <div className="route">
        <a
          href="#job-detail"
          className="origin"
          aria-label={"Inspect inputs and placement for " + job}
        >
          <Icon name="job" size={24} />
          <small>Input</small>
        </a>
        <svg
          className="fork"
          aria-hidden="true"
          viewBox={"0 0 100 " + height}
          preserveAspectRatio="none"
          fill="none"
          strokeWidth="2"
        >
          {runs.map((r, i) => {
            const y = i * 60 + 30;
            return (
              <path
                key={r.algorithm}
                className={r.algorithm}
                stroke="var(--policy-color)"
                d={`M0 ${height / 2}H10C44 ${height / 2} 36 ${y} 75 ${y}H100`}
              />
            );
          })}
        </svg>
        <div>
          {runs.map((run) => {
            const outcome = run.outcomes.find((o) => o.job_id === job);
            if (!outcome) return null;
            return (
              <div className={"lane " + run.algorithm} key={run.algorithm}>
                <i className="policy-dot" aria-hidden="true" />
                <span>
                  {POLICY_LABELS[run.algorithm]}
                  <strong>{siteName(result, outcome.facility_id)}</strong>
                </span>
                <small>
                  {outcome.latency_ms === null
                    ? "N/A"
                    : number(outcome.latency_ms) + " ms"}
                </small>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}

export default function RunOverview({ result, job, onSelect }: Selection) {
  const runs = policies(result);
  const pairs = result.multi_objective_comparison
    ? [result.comparison, result.multi_objective_comparison]
    : [result.comparison];
  const mismatched = pairs.filter((pair) => !pair.service_parity);
  const empty = runs.every((run) => run.summary.jobs_completed === 0);
  const max = waterScale(runs);
  const noneEqual = mismatched.length === pairs.length;
  return (
    <>
      <a
        href="#comparisons"
        className={"validity " + (empty || mismatched.length ? "caution" : "")}
      >
        <Icon
          name={empty || mismatched.length ? "warning" : "check"}
          size={21}
        />
        <div>
          <strong>
            {empty
              ? "No jobs completed"
              : noneEqual
                ? "Different jobs completed"
                : mismatched.length
                  ? "Some completed job sets differ"
                  : "Same completed job IDs"}
          </strong>
          <p>
            {empty
              ? "Zero resource use does not indicate improved efficiency."
              : noneEqual
                ? "Overall water savings withheld."
                : mismatched.length
                  ? "Overall savings withheld for " +
                    POLICY_LABELS[mismatched[0].candidate_policy] +
                    " vs baseline."
                  : "Compare modeled differences for the same workload."}
            {mismatched.length > 0 && (
              <span className="wide">
                {" "}
                Shared results describe a selected subset.
              </span>
            )}
          </p>
        </div>
        <span className="right wide">
          {mismatched.length ? "Shared jobs" : "Interpretation"}{" "}
          <Icon name="down" size={16} />
        </span>
      </a>
      <section className="panel waters" aria-labelledby="water-title">
        <div className="line">
          <h2 id="water-title">Operational water</h2>
          <div className="legend">
            <i />
            Direct
            <i className="hat" />
            Grid-related
          </div>
        </div>
        <div className="barrow keys" aria-hidden="true">
          <span>Policy</span>
          <span>Completed</span>
          <div className="ruler">
            {[0, 1, 2, 3, 4].map((i) => (
              <span key={i}>
                {(max * (i / 4)).toLocaleString("en-US", {
                  maximumSignificantDigits: 5,
                })}
                {i === 4 ? " L" : ""}
              </span>
            ))}
          </div>
          <span>Total</span>
        </div>
        {runs.map((run) => (
          <WaterRow key={run.algorithm} run={run} max={max} />
        ))}
        <a href="#comparisons" className="more">
          <span>
            {mismatched.length
              ? "Shared subset with baseline"
              : "Comparison details"}
          </span>
          {mismatched.length
            ? mismatched
                .map(
                  (p) =>
                    integer(p.shared_job_count) +
                    " " +
                    POLICY_LABELS[p.candidate_policy].toLowerCase(),
                )
                .join("  /  ")
            : empty
              ? "View rejection details"
              : "View modeled water differences"}
          <Icon name="next" size={15} />
        </a>
      </section>
      <div className="bottom">
        <ResourceSummary runs={runs} />
        {job && (
          <Trace result={result} runs={runs} job={job} onSelect={onSelect} />
        )}
      </div>
    </>
  );
}
