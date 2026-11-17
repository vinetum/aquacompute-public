import type { CompareRequest, Metadata, Weights } from "./api/types";

export type Draft = {
  scenario: CompareRequest["scenario"];
  jobs: string;
  seed: string;
  decisionLimit: string;
  multi: boolean;
  weights: Record<keyof Weights, string>;
};
export const WEIGHT_KEYS: (keyof Weights)[] = [
  "water",
  "carbon",
  "cost",
  "latency",
];
export function defaults(metadata: Metadata): Draft {
  const d = metadata.defaults;
  const w = d.objective_weights ?? metadata.default_objective_weights;
  return {
    scenario: d.scenario,
    jobs: String(d.job_count),
    seed: String(d.seed),
    decisionLimit: String(d.decision_limit),
    multi: d.algorithms?.includes("multi_objective") ?? false,
    weights: {
      water: String(w.water),
      carbon: String(w.carbon),
      cost: String(w.cost),
      latency: String(w.latency),
    },
  };
}
export function validateDraft(
  draft: Draft,
  metadata: Metadata,
): { request?: CompareRequest; errors: Record<string, string> } {
  const errors: Record<string, string> = {};
  const limits = metadata.limits;
  function bounded(key: string, value: string, low: number, high: number) {
    if (
      !/^\d+$/.test(value) ||
      !Number.isSafeInteger(Number(value)) ||
      Number(value) < low ||
      Number(value) > high
    ) {
      errors[key] =
        "Enter a whole number from " +
        low.toLocaleString("en-US") +
        " to " +
        high.toLocaleString("en-US") +
        ".";
    }
    return Number(value);
  }
  const job_count = bounded(
    "jobs",
    draft.jobs,
    limits.job_count_min,
    limits.job_count_max,
  );
  const seed = bounded("seed", draft.seed, limits.seed_min, limits.seed_max);
  const decision_limit = bounded(
    "decisionLimit",
    draft.decisionLimit,
    limits.decision_limit_min,
    limits.decision_limit_max,
  );
  if (!metadata.scenarios.some((scenario) => scenario.id === draft.scenario))
    errors.scenario = "Choose a supported preset.";
  const weights = {} as Weights;
  if (draft.multi) {
    for (const key of WEIGHT_KEYS) {
      const raw = draft.weights[key].trim();
      weights[key] = Number(raw);
      if (raw === "" || !Number.isFinite(weights[key]) || weights[key] < 0)
        errors[key] = "Enter a finite, nonnegative weight.";
    }
    if (
      !Object.keys(errors).some((key) =>
        WEIGHT_KEYS.includes(key as keyof Weights),
      ) &&
      !WEIGHT_KEYS.some((key) => weights[key] > 0)
    ) {
      errors.weights =
        "At least one objective weight must be greater than zero.";
    }
  }
  if (Object.keys(errors).length) return { errors };
  return {
    errors,
    request: {
      scenario: draft.scenario,
      seed,
      job_count,
      decision_limit,
      algorithms: draft.multi
        ? ["local_first", "water_aware", "multi_objective"]
        : ["local_first", "water_aware"],
      objective_weights: draft.multi ? weights : null,
    },
  };
}
export function sameConfiguration(
  a: CompareRequest,
  b: CompareRequest,
): boolean {
  return (
    a.scenario === b.scenario &&
    a.seed === b.seed &&
    a.job_count === b.job_count &&
    a.decision_limit === b.decision_limit &&
    JSON.stringify(a.algorithms) === JSON.stringify(b.algorithms) &&
    WEIGHT_KEYS.every(
      (key) =>
        (a.objective_weights?.[key] ?? null) ===
        (b.objective_weights?.[key] ?? null),
    )
  );
}
