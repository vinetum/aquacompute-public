import type { CompareResponse, Metadata } from "../api/types";
import actual from "../../../docs/examples/compare-response.json";
import meta from "./fixtures/metadata.json";
import health from "./fixtures/health.json";
import hand from "./fixtures/hand.json";
import negative from "./fixtures/negative.json";
import unequal from "./fixtures/unequal.json";
import different_ids from "./fixtures/different_ids.json";
import equal from "./fixtures/equal.json";
import zero from "./fixtures/zero.json";
import rejected from "./fixtures/rejected.json";
export const metadata = meta as Metadata;
export const healthResponse = health;
export const example = actual as CompareResponse;
export const fixtures: Record<string, CompareResponse> = {
  hand,
  negative,
  unequal,
  different_ids,
  equal,
  zero,
  rejected,
} as Record<string, CompareResponse>;
export function jsonResponse(value: unknown, status = 200) {
  return new Response(JSON.stringify(value), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}
