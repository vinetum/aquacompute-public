import type { CompareResponse } from "../api/types";
import { integer, number, policies, POLICY_LABELS } from "../presentation";

export default function Charts({ result }: { result: CompareResponse }) {
  const runs = policies(result);
  const maxWater = Math.max(
    ...runs.map((run) => run.summary.resources.total_water_l),
    0.001,
  );
  const maxAllocation = Math.max(
    1,
    ...runs.flatMap((run) => run.by_facility.map((row) => row.jobs_accepted)),
  );
  return (
    <>
      <div className="charts-grid">
        <section
          className="panel chart-panel"
          aria-labelledby="water-chart-title"
        >
          <div className="section-heading">
            <div>
              <span className="eyebrow">Water accounting</span>
              <h3 id="water-chart-title">Direct + indirect</h3>
            </div>
            <span className="unit">Liters</span>
          </div>
          <p className="field-note">
            Total estimates; completed work may differ.
          </p>
          <div className="bar-legend">
            <span>
              <i className="legend-square" />
              On-site consumption
            </span>
            <span>
              <i className="legend-square indirect" />
              Electricity-related
            </span>
          </div>
          <div className="water-bars" aria-hidden="true">
            {runs.map((p) => (
              <div className={p.algorithm + " chart-row"} key={p.algorithm}>
                <div className="chart-row-label">
                  <span>{POLICY_LABELS[p.algorithm]}</span>
                  <strong>{number(p.summary.resources.total_water_l)} L</strong>
                </div>
                <div className="bar-track">
                  <span
                    className="bar direct"
                    style={{
                      width:
                        (p.summary.resources.direct_water_l / maxWater) * 100 +
                        "%",
                    }}
                  />
                  <span
                    className="bar indirect"
                    style={{
                      width:
                        (p.summary.resources.indirect_water_l / maxWater) *
                          100 +
                        "%",
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
          <details className="data-alternative">
            <summary>View water chart data</summary>
            <div
              className="table-scroll"
              role="region"
              aria-label="Water chart data"
              tabIndex={0}
            >
              <table>
                <caption className="sr-only">
                  Water consumption in liters
                </caption>
                <thead>
                  <tr>
                    <th scope="col">Policy</th>
                    <th scope="col">Direct L</th>
                    <th scope="col">Indirect L</th>
                    <th scope="col">Total L</th>
                  </tr>
                </thead>
                <tbody>
                  {runs.map((p) => (
                    <tr key={p.algorithm}>
                      <th scope="row">{POLICY_LABELS[p.algorithm]}</th>
                      <td>{number(p.summary.resources.direct_water_l)}</td>
                      <td>{number(p.summary.resources.indirect_water_l)}</td>
                      <td>{number(p.summary.resources.total_water_l)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </details>
        </section>
        <section
          className="panel chart-panel"
          aria-labelledby="jobs-chart-title"
        >
          <div className="section-heading">
            <div>
              <span className="eyebrow">Workload outcomes</span>
              <h3 id="jobs-chart-title">Work actually served</h3>
            </div>
            <span className="unit">Jobs</span>
          </div>
          <p className="field-note">
            Completed out of {integer(result.job_count)} generated jobs.
          </p>
          <div className="bar-legend">
            <span>
              <i className="legend-square" />
              Completed
            </span>
            <span>
              <i className="legend-square rejected" />
              Rejected
            </span>
          </div>
          <div className="water-bars" aria-hidden="true">
            {runs.map((p) => (
              <div className={p.algorithm + " chart-row"} key={p.algorithm}>
                <div className="chart-row-label">
                  <span>{POLICY_LABELS[p.algorithm]}</span>
                  <strong>
                    {integer(p.summary.jobs_completed)} /{" "}
                    {integer(result.job_count)}
                  </strong>
                </div>
                <div className="bar-track">
                  <span
                    className="bar"
                    style={{
                      width: result.job_count
                        ? (p.summary.jobs_completed / result.job_count) * 100 +
                          "%"
                        : "0%",
                    }}
                  />
                  <span
                    className="bar rejected"
                    style={{
                      width: result.job_count
                        ? (p.summary.jobs_rejected / result.job_count) * 100 +
                          "%"
                        : "0%",
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
          <details className="data-alternative">
            <summary>View workload chart data</summary>
            <div
              className="table-scroll"
              role="region"
              aria-label="Workload chart data"
              tabIndex={0}
            >
              <table>
                <caption className="sr-only">
                  Completed and rejected jobs
                </caption>
                <thead>
                  <tr>
                    <th scope="col">Policy</th>
                    <th scope="col">Completed</th>
                    <th scope="col">Rejected</th>
                  </tr>
                </thead>
                <tbody>
                  {runs.map((p) => (
                    <tr key={p.algorithm}>
                      <th scope="row">{POLICY_LABELS[p.algorithm]}</th>
                      <td>{integer(p.summary.jobs_completed)}</td>
                      <td>{integer(p.summary.jobs_rejected)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </details>
        </section>
      </div>
      <section className="panel" aria-labelledby="allocation-title">
        <div className="section-heading">
          <div>
            <span className="eyebrow">Placement distribution</span>
            <h3 id="allocation-title">Where the workload landed</h3>
          </div>
          <span className="unit">Completed jobs / facility</span>
        </div>
        <div className="inline-legend">
          {runs.map((p) => (
            <span className={p.algorithm} key={p.algorithm}>
              <i className="policy-dot" />
              {POLICY_LABELS[p.algorithm]}
            </span>
          ))}
        </div>
        <div className="allocation-grid" aria-hidden="true">
          {result.facilities.map((site) => (
            <div className="allocation-row" key={site.id}>
              <span>{site.region_label}</span>
              <div>
                {runs.map((run) => {
                  const count =
                    run.by_facility.find((row) => row.facility_id === site.id)
                      ?.jobs_accepted ?? 0;
                  return (
                    <div
                      className={"allocation-bar-row " + run.algorithm}
                      key={run.algorithm}
                    >
                      <div className="bar-track">
                        <span
                          className="bar"
                          style={{ width: (count / maxAllocation) * 100 + "%" }}
                        />
                      </div>
                      <span>{integer(count)}</span>
                    </div>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
        <details className="data-alternative">
          <summary>View facility allocation data</summary>
          <div
            className="table-scroll"
            role="region"
            aria-label="Facility allocation data"
            tabIndex={0}
          >
            <table>
              <caption className="sr-only">
                Completed jobs by fictional region
              </caption>
              <thead>
                <tr>
                  <th scope="col">Region</th>
                  {runs.map((p) => (
                    <th scope="col" key={p.algorithm}>
                      {POLICY_LABELS[p.algorithm]}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {result.facilities.map((site) => (
                  <tr key={site.id}>
                    <th scope="row">{site.region_label}</th>
                    {runs.map((p) => (
                      <td key={p.algorithm}>
                        {p.by_facility.find(
                          (row) => row.facility_id === site.id,
                        )?.jobs_accepted ?? 0}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </details>
      </section>
    </>
  );
}
