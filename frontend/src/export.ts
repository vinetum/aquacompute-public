import type { CompareResponse } from "./api/types";
import { policies } from "./presentation";

export const exportJson = (result: CompareResponse): string =>
  JSON.stringify(result, null, 2) + "\n";

// RFC 4180 quoting; neutralize spreadsheet formulas only in string cells.
export function csvCell(value: unknown): string {
  if (value === null || value === undefined) return '""';
  let text = typeof value === "string" ? value : String(value);
  if (typeof value === "string" && /^\s*[=+\-@\t\r]/.test(text))
    text = "'" + text;
  return '"' + text.replaceAll('"', '""') + '"';
}
export function exportCsv(result: CompareResponse): string {
  const jobs = new Map(result.jobs.map((job) => [job.id, job]));
  const sites = new Map(result.facilities.map((site) => [site.id, site]));
  const records = policies(result).flatMap((policy) =>
    policy.outcomes.map((outcome) => {
      const job = jobs.get(outcome.job_id);
      if (!job)
        throw new Error("Cannot export an outcome without its job input.");
      const site = outcome.facility_id
        ? sites.get(outcome.facility_id)
        : undefined;
      const pair =
        policy.algorithm === "water_aware"
          ? result.comparison
          : policy.algorithm === "multi_objective"
            ? result.multi_objective_comparison
            : null;
      return {
        schema_version: result.schema_version,
        model_version: result.model_version,
        scenario_version: result.scenario_version,
        policy_version: result.policy_version,
        scenario_hash: result.scenario_hash,
        experiment_hash: result.experiment_hash,
        synthetic: result.synthetic,
        data_provenance: job.data_provenance,
        scenario: result.scenario,
        seed: result.seed,
        job_count: result.job_count,
        run_parameters_json: JSON.stringify(result.parameters),
        policy: policy.algorithm,
        normalized_weights_json: JSON.stringify(policy.normalized_weights),
        job_id: job.id,
        origin_latitude: job.origin.latitude,
        origin_longitude: job.origin.longitude,
        arrival_min: job.arrival_min,
        duration_min: job.duration_min,
        deadline_min: job.deadline_min,
        requested_it_energy_kwh: job.energy_it_kwh,
        slots_required: job.slots_required,
        max_network_latency_ms: job.max_network_latency_ms,
        eligible_facility_ids_json: JSON.stringify(job.eligible_facility_ids),
        status: outcome.status,
        facility_id: outcome.facility_id,
        region_label: site?.region_label,
        facility_capacity_slots: site?.capacity_slots,
        pue: site?.pue,
        wue_l_per_it_kwh: site?.wue_l_per_kwh_it,
        grid_water_l_per_facility_kwh: site?.grid_water_l_per_kwh_facility,
        grid_carbon_kg_co2e_per_facility_kwh: site?.carbon_kg_per_kwh_facility,
        price_usd_per_facility_kwh: site?.usd_per_kwh_facility,
        completion_min: outcome.completion_min,
        latency_ms: outcome.latency_ms,
        it_energy_kwh: outcome.resources.it_energy_kwh,
        facility_energy_kwh: outcome.resources.facility_energy_kwh,
        direct_water_l: outcome.resources.direct_water_l,
        indirect_water_l: outcome.resources.indirect_water_l,
        total_water_l: outcome.resources.total_water_l,
        carbon_kg_co2e: outcome.resources.carbon_kg_co2e,
        electricity_cost_usd: outcome.resources.electricity_cost_usd,
        rejection_reason: outcome.rejection_reason,
        service_parity_vs_baseline: pair?.service_parity,
        comparison_basis: pair
          ? pair.service_parity
            ? "same completed job IDs"
            : "shared completed jobs only; conditional subset, not unbiased full-service comparison"
          : "baseline reference",
        shared_completed_job: pair
          ? pair.shared_job_ids.includes(job.id)
          : undefined,
        headline_total_water_change_pct: pair?.service_parity
          ? pair.headline_total_water_change_pct
          : null,
        decisions_available: policy.decisions_available,
        decisions_returned: policy.decisions_returned,
        source_disclaimer: result.source_disclaimer,
      };
    }),
  );
  if (!records.length) return "";
  const headers = Object.keys(records[0]) as (keyof (typeof records)[number])[];
  return (
    [
      headers.map(csvCell).join(","),
      ...records.map((row) =>
        headers.map((key) => csvCell(row[key])).join(","),
      ),
    ].join("\r\n") + "\r\n"
  );
}
export function download(result: CompareResponse, format: "json" | "csv") {
  const contents = format === "json" ? exportJson(result) : exportCsv(result);
  const blob = new Blob([contents], {
    type:
      format === "json"
        ? "application/json;charset=utf-8"
        : "text/csv;charset=utf-8",
  });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download =
    "aquacompute-" +
    result.scenario +
    "-seed" +
    result.seed +
    "-" +
    result.experiment_hash.slice(0, 8) +
    "." +
    format;
  document.body.append(anchor);
  try {
    anchor.click();
  } finally {
    anchor.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
}
