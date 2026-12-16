import { describe, expect, it } from "vitest";
import { assertConsistent } from "../api/validate";
import type { CompareResponse } from "../api/types";
import { fixtures } from "./fixtures";

describe("Stage 07 identity and trace integrity", () => {
  for (const [name, mutate] of [
    [
      "echoed seed",
      (r: CompareResponse) => {
        r.parameters.seed = r.seed + 1;
      },
    ],
    [
      "echoed size",
      (r: CompareResponse) => {
        r.parameters.job_count = r.job_count + 1;
      },
    ],
    [
      "echoed preset",
      (r: CompareResponse) => {
        r.parameters.scenario =
          r.scenario === "typical" ? "capacity" : "typical";
      },
    ],
    [
      "run version",
      (r: CompareResponse) => {
        r.baseline.scenario_version = "invented-wrong-version";
      },
    ],
    [
      "trace count",
      (r: CompareResponse) => {
        r.baseline.decisions_returned++;
      },
    ],
    [
      "trace disclosure",
      (r: CompareResponse) => {
        r.baseline.decisions_truncated = !r.baseline.decisions_truncated;
      },
    ],
    [
      "duplicate traces",
      (r: CompareResponse) => {
        r.baseline.decisions.push(r.baseline.decisions[0]);
        r.baseline.decisions_returned++;
      },
    ],
  ] as const) {
    it("rejects contradictory " + name, () => {
      const result = structuredClone(fixtures.hand);
      mutate(result);
      expect(() => assertConsistent(result)).toThrow(/inconsistent/);
    });
  }
  it("retains every genuine captured scientific response unchanged", () => {
    for (const result of Object.values(fixtures)) {
      const before = JSON.stringify(result);
      assertConsistent(result);
      expect(JSON.stringify(result)).toBe(before);
    }
  });
});
