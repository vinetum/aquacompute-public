import { useState } from "react";
import type { CompareResponse } from "../api/types";
import { integer, number, policies, POLICY_LABELS } from "../presentation";

export default function FacilityDiagram({
  result,
}: {
  result: CompareResponse;
}) {
  const [selected, setSelected] = useState(result.facilities[0]?.id);
  const site =
    result.facilities.find((row) => row.id === selected) ??
    result.facilities[0];
  if (!site)
    return (
      <section className="panel">
        <h3>No facility records returned</h3>
      </section>
    );
  return (
    <section
      id="facilities"
      className="panel"
      aria-labelledby="facilities-title"
    >
      <div className="section-heading">
        <div>
          <span className="eyebrow">Synthetic regional network</span>
          <h3 id="facilities-title">Eight regions. Different constraints.</h3>
        </div>
        <span className="tag">Conceptual diagram</span>
      </div>
      <p className="field-note">
        Select a fictional facility to inspect its assumptions. This layout is
        not a geographic map or live network.
      </p>
      <div className="facility-layout">
        <div className="facility-grid" aria-label="Fictional facilities">
          {result.facilities.map((row, index) => (
            <button
              className={
                "facility-node " + (site.id === row.id ? "selected" : "")
              }
              key={row.id}
              onClick={() => setSelected(row.id)}
              aria-pressed={site.id === row.id}
            >
              <span className="node-index" aria-hidden="true">
                {String(index + 1).padStart(2, "0")}
              </span>
              <strong>{row.region_label}</strong>
              <small>{integer(row.capacity_slots)} concurrent slots</small>
            </button>
          ))}
        </div>
        <div className="facility-detail" aria-live="polite">
          <span className="eyebrow">Selected model region</span>
          <h4>{site.region_label}</h4>
          <dl className="definition-grid">
            <div>
              <dt>Capacity</dt>
              <dd>{integer(site.capacity_slots)} slots</dd>
            </div>
            <div>
              <dt>PUE</dt>
              <dd>{number(site.pue)} facility / IT kWh</dd>
            </div>
            <div>
              <dt>WUE proxy</dt>
              <dd>{number(site.wue_l_per_kwh_it)} L / IT kWh</dd>
            </div>
            <div>
              <dt>Grid water</dt>
              <dd>
                {number(site.grid_water_l_per_kwh_facility)} L / facility kWh
              </dd>
            </div>
            <div>
              <dt>Grid carbon</dt>
              <dd>
                {number(site.carbon_kg_per_kwh_facility, 3)} kg CO₂e / facility
                kWh
              </dd>
            </div>
            <div>
              <dt>Electricity price</dt>
              <dd>${number(site.usd_per_kwh_facility, 3)} / facility kWh</dd>
            </div>
          </dl>
          <h5>Completed work at this facility</h5>
          {policies(result).map((run) => {
            const row = run.by_facility.find(
              (item) => item.facility_id === site.id,
            );
            return (
              <p
                className={"facility-policy " + run.algorithm}
                key={run.algorithm}
              >
                <span>
                  <i className="policy-dot" />
                  {POLICY_LABELS[run.algorithm]}
                </span>
                <strong>
                  {integer(row?.jobs_accepted ?? 0)} jobs ·{" "}
                  {number(row?.resources.total_water_l ?? 0)} L
                </strong>
              </p>
            );
          })}
          <p className="field-note">
            Provenance: {site.data_provenance}. WUE is an assumed
            consumptive-intensity proxy, not a measured facility metric.
          </p>
        </div>
      </div>
    </section>
  );
}
