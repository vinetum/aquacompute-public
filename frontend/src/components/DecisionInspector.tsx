import TableScroll from "./TableScroll";
import { useMemo, useState } from "react";
import type { Algorithm, CompareResponse } from "../api/types";
import {
  integer,
  number,
  policies,
  POLICY_LABELS,
  siteName,
} from "../presentation";

const PAGE_SIZE = 10;
export default function DecisionInspector({
  result,
  selectedJob,
  onSelect,
}: {
  result: CompareResponse;
  selectedJob?: string;
  onSelect?: (id: string) => void;
}) {
  const runs = useMemo(() => policies(result), [result]);
  const indexed = useMemo(
    () =>
      runs.map((run) => new Map(run.outcomes.map((row) => [row.job_id, row]))),
    [runs],
  );
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState("all");
  const [page, setPage] = useState(0);
  const [localJob, setLocalJob] = useState(result.jobs[0]?.id);
  const selected = selectedJob ?? localJob;
  const setSelected = onSelect ?? setLocalJob;
  const [policy, setPolicy] = useState<Algorithm>("water_aware");
  const filtered = useMemo(
    () =>
      result.jobs.filter((job) => {
        if (!job.id.toLowerCase().includes(query.toLowerCase().trim()))
          return false;
        const outcomes = indexed.map((index) => index.get(job.id));
        if (filter === "rejected")
          return outcomes.some((row) => row?.status === "rejected");
        if (filter === "different")
          return new Set(outcomes.map((row) => row?.facility_id)).size > 1;
        return true;
      }),
    [result, indexed, query, filter],
  );
  const shown = filtered.slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE);
  const job = result.jobs.find((row) => row.id === selected);
  const run = runs.find((row) => row.algorithm === policy) ?? runs[0];
  const outcome = run.outcomes.find((row) => row.job_id === selected);
  const decision = run.decisions.find((row) => row.job_id === selected);
  return (
    <section
      id="decisions"
      className="panel decisions"
      aria-labelledby="decisions-title"
    >
      <div className="section-heading">
        <div>
          <span className="eyebrow">Job decisions</span>
          <h3 id="decisions-title">Follow the placement logic</h3>
        </div>
        <span className="tag">Complete job outcomes</span>
      </div>
      <p className="field-note">
        Every generated job is listed. Detailed candidate traces cover the first{" "}
        {result.parameters.decision_limit} arrivals per policy; later jobs
        retain their complete outcome.
      </p>
      <div className="inspector-tools">
        <div>
          <label htmlFor="job-search">Find job ID</label>
          <input
            id="job-search"
            type="search"
            value={query}
            placeholder="e.g. job-000001"
            onChange={(e) => {
              setQuery(e.target.value);
              setPage(0);
            }}
          />
        </div>
        <div>
          <label htmlFor="job-filter">Outcome filter</label>
          <select
            id="job-filter"
            value={filter}
            onChange={(e) => {
              setFilter(e.target.value);
              setPage(0);
            }}
          >
            <option value="all">All jobs</option>
            <option value="rejected">Any rejection</option>
            <option value="different">Different placements</option>
          </select>
        </div>
      </div>
      {filtered.length === 0 ? (
        <p className="empty-notice" role="status">
          No jobs match these filters. Clear the search or choose All jobs.
        </p>
      ) : (
        <>
          <TableScroll label="Job placements">
            <table className="job-table">
              <caption className="sr-only">
                Job placements and modeled water per policy
              </caption>
              <thead>
                <tr>
                  <th scope="col">Job / arrival</th>
                  {runs.map((row) => (
                    <th
                      className={row.algorithm}
                      key={row.algorithm}
                      scope="col"
                    >
                      <span className="policy-dot" />{" "}
                      {POLICY_LABELS[row.algorithm]}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {shown.map((item) => (
                  <tr
                    className={item.id === selected ? "selected-row" : ""}
                    key={item.id}
                  >
                    <th scope="row">
                      <button
                        className="text-button mono"
                        onClick={() => setSelected(item.id)}
                        aria-pressed={item.id === selected}
                      >
                        {item.id}
                      </button>
                      <small>{number(item.arrival_min)} min</small>
                    </th>
                    {indexed.map((index, i) => {
                      const row = index.get(item.id);
                      return (
                        <td key={runs[i].algorithm}>
                          {row ? (
                            <>
                              <strong
                                className={
                                  row.status === "rejected"
                                    ? "rejected-text"
                                    : ""
                                }
                              >
                                {siteName(result, row.facility_id)}
                              </strong>
                              <small>
                                {number(row.resources.total_water_l)} L ·{" "}
                                {number(row.latency_ms)} ms
                              </small>
                            </>
                          ) : (
                            "Outcome unavailable"
                          )}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </TableScroll>
          <div className="pagination">
            <span>
              {page * PAGE_SIZE + 1}–
              {Math.min((page + 1) * PAGE_SIZE, filtered.length)} of{" "}
              {integer(filtered.length)} jobs
            </span>
            <div>
              <button
                className="button quiet compact"
                disabled={page === 0}
                onClick={() => setPage(page - 1)}
              >
                Previous
              </button>
              <button
                className="button quiet compact"
                disabled={(page + 1) * PAGE_SIZE >= filtered.length}
                onClick={() => setPage(page + 1)}
              >
                Next
              </button>
            </div>
          </div>
        </>
      )}
      {job && (
        <div
          id="job-detail"
          className="decision-detail"
          aria-label={"Decision for " + job.id}
        >
          <div className="section-heading">
            <div>
              <span className="eyebrow">Selected job</span>
              <h4 className="mono">{job.id}</h4>
            </div>
            <span className="unit">
              {number(job.energy_it_kwh)} IT kWh · {job.slots_required} slots
            </span>
          </div>
          <dl className="job-inputs">
            <div>
              <dt>Arrival</dt>
              <dd>{number(job.arrival_min)} min</dd>
            </div>
            <div>
              <dt>Runtime</dt>
              <dd>{number(job.duration_min)} min</dd>
            </div>
            <div>
              <dt>Deadline</dt>
              <dd>{number(job.deadline_min)} min</dd>
            </div>
            <div>
              <dt>Max network latency</dt>
              <dd>{number(job.max_network_latency_ms)} ms</dd>
            </div>
          </dl>
          <div className="policy-switch" aria-label="Policy to inspect">
            {runs.map((row) => (
              <button
                key={row.algorithm}
                className={row.algorithm}
                aria-pressed={row.algorithm === policy}
                onClick={() => setPolicy(row.algorithm)}
              >
                <span className="policy-dot" />
                {POLICY_LABELS[row.algorithm]}
              </button>
            ))}
          </div>
          {outcome && (
            <p className="outcome-line">
              <strong>
                {outcome.status === "rejected"
                  ? "Rejected"
                  : "Completed at " + siteName(result, outcome.facility_id)}
              </strong>{" "}
              · {number(outcome.resources.total_water_l)} L ·{" "}
              {number(outcome.latency_ms)} ms · completion{" "}
              {number(outcome.completion_min)} min
              {outcome.rejection_reason && (
                <span className="rejected-text">
                  {" "}
                  · {outcome.rejection_reason}
                </span>
              )}
            </p>
          )}
          {decision ? (
            <>
              <p className="decision-explanation">{decision.explanation}</p>
              <TableScroll label="Candidate feasibility and scores">
                <table>
                  <caption className="sr-only">
                    Candidate facilities at this job's arrival under{" "}
                    {POLICY_LABELS[run.algorithm]}
                  </caption>
                  <thead>
                    <tr>
                      <th scope="col">Candidate</th>
                      <th scope="col">Available slots</th>
                      <th scope="col">Latency ms</th>
                      <th scope="col">Completion min</th>
                      <th scope="col">Predicted water L</th>
                      <th scope="col">
                        Score
                        {run.algorithm === "water_aware"
                          ? " L"
                          : run.algorithm === "local_first"
                            ? " ms"
                            : " (unitless)"}
                      </th>
                      <th scope="col">Feasibility</th>
                    </tr>
                  </thead>
                  <tbody>
                    {decision.candidates.map((candidate) => (
                      <tr
                        key={candidate.facility_id}
                        className={
                          candidate.facility_id === decision.chosen_facility_id
                            ? "selected-row"
                            : ""
                        }
                      >
                        <th scope="row">
                          {siteName(result, candidate.facility_id)}
                          {candidate.facility_id ===
                            decision.chosen_facility_id && (
                            <small>Selected</small>
                          )}
                        </th>
                        <td>{candidate.available_slots}</td>
                        <td>{number(candidate.latency_ms)}</td>
                        <td>{number(candidate.completion_min)}</td>
                        <td>
                          {number(candidate.predicted_resources?.total_water_l)}
                        </td>
                        <td>{number(candidate.score, 4)}</td>
                        <td>
                          {candidate.feasible
                            ? "Feasible"
                            : candidate.failures.join(", ")}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </TableScroll>
              <p className="field-note">
                Candidate water estimates are hypothetical. Only the selected
                assignment contributes to totals. Feasible sites can differ
                between policies because each has independent capacity state.
              </p>
            </>
          ) : (
            <p className="empty-notice">
              Detailed trace not included for this job. The outcome is complete.
              To see candidate checks, inspect an earlier arrival or rerun with
              more decision previews (maximum 50).
            </p>
          )}
        </div>
      )}
    </section>
  );
}
