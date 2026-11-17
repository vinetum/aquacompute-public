import type { Algorithm, CompareResponse, Policy } from "./api/types";

export const POLICY_LABELS: Record<Algorithm, string> = {
  local_first: "Baseline",
  water_aware: "Water-aware",
  multi_objective: "Multi-objective",
};
export const POLICY_DESCRIPTIONS: Record<Algorithm, string> = {
  local_first: "Local-first · lowest feasible latency",
  water_aware: "Lowest feasible direct + indirect water",
  multi_objective: "Weighted water, carbon, cost & latency",
};
export const policies = (result: CompareResponse): Policy[] => [
  result.baseline,
  result.water_aware,
  ...(result.multi_objective ? [result.multi_objective] : []),
];
export function number(value: number | null | undefined, decimals = 2): string {
  if (value == null || !Number.isFinite(value)) return "N/A";
  if (value !== 0 && Math.abs(value) < 10 ** -decimals)
    return (value < 0 ? "−" : "") + "<" + (10 ** -decimals).toFixed(decimals);
  return new Intl.NumberFormat("en-US", {
    maximumFractionDigits: decimals,
    minimumFractionDigits: decimals,
  }).format(value);
}
export const integer = (value: number) =>
  new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 }).format(value);
export const rate = (value: number | null) =>
  value === null ? "N/A" : number(value * 100, 1) + "%";
export const siteName = (result: CompareResponse, id: string | null) =>
  id === null
    ? "Rejected"
    : (result.facilities.find((site) => site.id === id)?.region_label ?? id);
