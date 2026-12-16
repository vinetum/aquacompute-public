import Ajv2020 from "ajv/dist/2020";
import contract from "../../../docs/openapi.json";
import type { CompareResponse, Health, Metadata } from "./types";

const ajv = new Ajv2020({
  strict: false,
  strictNumbers: true,
  validateFormats: false,
});
ajv.addSchema({ $id: "aquacompute", components: contract.components });
const ref = (name: string) => ({
  $ref: "aquacompute#/components/schemas/" + name,
});
export const validHealth = ajv.compile<Health>(ref("HealthResponse"));
export const validMetadata = ajv.compile<Metadata>(ref("MetadataResponse"));
export const validComparison = ajv.compile<CompareResponse>(
  ref("CompareResponse"),
);

export function assertConsistent(result: CompareResponse) {
  const jobs = new Set(result.jobs.map((job) => job.id));
  const sites = new Set(result.facilities.map((site) => site.id));
  const runs = [
    result.baseline,
    result.water_aware,
    ...(result.multi_objective ? [result.multi_objective] : []),
  ];
  const ids = runs.map(
    (run) =>
      new Set(
        run.outcomes
          .filter((row) => row.status === "accepted")
          .map((row) => row.job_id),
      ),
  );
  if (
    (result.parameters.seed !== undefined &&
      result.parameters.seed !== result.seed) ||
    (result.parameters.job_count !== undefined &&
      result.parameters.job_count !== result.job_count) ||
    (result.parameters.scenario !== undefined &&
      result.parameters.scenario !== result.scenario) ||
    result.job_count !== jobs.size ||
    result.jobs.length !== jobs.size ||
    sites.size !== result.facilities.length ||
    sites.size === 0 ||
    result.baseline.algorithm !== "local_first" ||
    result.water_aware.algorithm !== "water_aware" ||
    (result.multi_objective !== null &&
      result.multi_objective.algorithm !== "multi_objective") ||
    Boolean(result.multi_objective) !==
      Boolean(result.multi_objective_comparison) ||
    result.algorithms.length !== runs.length ||
    new Set(result.algorithms).size !== runs.length ||
    runs.some(
      (run) =>
        !result.algorithms.includes(run.algorithm) ||
        run.scenario_hash !== result.scenario_hash ||
        run.scenario_version !== result.scenario_version ||
        run.policy_version !== result.policy_version ||
        run.outcomes.length !== jobs.size ||
        new Set(run.outcomes.map((row) => row.job_id)).size !== jobs.size ||
        run.outcomes.some(
          (row) =>
            !jobs.has(row.job_id) ||
            (row.status === "accepted" && row.facility_id === null) ||
            (row.facility_id !== null && !sites.has(row.facility_id)),
        ) ||
        run.decisions.some((row) => !jobs.has(row.job_id)) ||
        new Set(run.decisions.map((row) => row.job_id)).size !==
          run.decisions.length ||
        run.decisions_available !== result.job_count ||
        run.decisions_returned !== run.decisions.length ||
        run.decisions_truncated !==
          run.decisions_returned < run.decisions_available ||
        (result.parameters.decision_limit !== undefined &&
          run.decisions_returned > result.parameters.decision_limit) ||
        run.summary.jobs_generated !== jobs.size ||
        run.summary.jobs_completed !==
          run.outcomes.filter((row) => row.status === "accepted").length,
    )
  ) {
    throw new Error(
      "The API returned incomplete or inconsistent results. No results were displayed.",
    );
  }
  const pairs = [result.comparison, result.multi_objective_comparison];
  pairs.forEach((pair, index) => {
    if (!pair) return;
    const candidate = ids[index + 1];
    if (!candidate) throw new Error("Missing policy comparison.");
    const parity =
      ids[0].size === candidate.size &&
      [...ids[0]].every((id) => candidate.has(id));
    const shared = [...ids[0]].filter((id) => candidate.has(id));
    if (
      pair.baseline_policy !== "local_first" ||
      pair.candidate_policy !== runs[index + 1].algorithm ||
      pair.baseline_jobs_completed !== ids[0].size ||
      pair.candidate_jobs_completed !== candidate.size ||
      pair.shared_job_count !== shared.length ||
      pair.shared_job_ids.length !== shared.length ||
      new Set(pair.shared_job_ids).size !== shared.length ||
      shared.some((id) => !pair.shared_job_ids.includes(id)) ||
      pair.service_parity !== parity ||
      (!parity &&
        (pair.headline_total_water_change_pct !== null ||
          pair.water_difference_l !== null))
    ) {
      throw new Error(
        "The API returned an inconsistent completed-job comparison. No results were displayed.",
      );
    }
  });
}
