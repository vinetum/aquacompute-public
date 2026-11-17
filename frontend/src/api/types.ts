import type { components } from "./schema";

// Aliases only: the backend-generated contract is the source of all wire types.
export type CompareRequest = components["schemas"]["CompareRequest"];
export type CompareResponse = components["schemas"]["CompareResponse"];
export type Metadata = components["schemas"]["MetadataResponse"];
export type Health = components["schemas"]["HealthResponse"];
export type Policy = components["schemas"]["PolicyResponse"];
export type Comparison = components["schemas"]["ComparisonResponse"];
export type Algorithm = Policy["algorithm"];
export type Weights = components["schemas"]["WeightRequest"];
export type Job = components["schemas"]["JobResponse"];
export type Outcome = components["schemas"]["OutcomeResponse"];
