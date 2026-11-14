import { describe, expect, it, vi } from "vitest";
import { csvCell, download, exportCsv, exportJson } from "../export";
import { fixtures, example } from "./fixtures";
import { policies } from "../presentation";

// Independent RFC 4180 reader exercises quotes, embedded commas and newlines.
function readCsv(text: string): string[][] {
  const rows: string[][] = [];
  let row: string[] = [];
  let cell = "";
  let quoted = false;
  for (let index = 0; index < text.length; index++) {
    const char = text[index];
    if (char === '"') {
      if (quoted && text[index + 1] === '"') {
        cell += '"';
        index++;
      } else quoted = !quoted;
    } else if (char === "," && !quoted) {
      row.push(cell);
      cell = "";
    } else if (char === "\r" && text[index + 1] === "\n" && !quoted) {
      row.push(cell);
      rows.push(row);
      row = [];
      cell = "";
      index++;
    } else cell += char;
  }
  return rows;
}
describe("complete, full-precision selected-run exports", () => {
  it("retains the exact response, inputs, raw weights, provenance, units and preview disclosure in JSON", () => {
    expect(JSON.parse(exportJson(example))).toEqual(example);
    const parsed = JSON.parse(exportJson(fixtures.unequal));
    expect(parsed.comparison.service_parity).toBe(false);
    expect(parsed.comparison.headline_total_water_change_pct).toBeNull();
    expect(parsed.jobs).toHaveLength(50);
    expect(parsed.baseline.outcomes).toHaveLength(50);
  });
  it.each(["hand", "negative", "unequal", "rejected"])(
    "CSV %s reconciles every job/policy resource with actual API totals, preserving nulls and parity",
    (kind) => {
      const response = fixtures[kind];
      const [header, ...rows] = readCsv(exportCsv(response));
      const records = rows.map((row) =>
        Object.fromEntries(header.map((key, index) => [key, row[index]])),
      );
      expect(rows).toHaveLength(
        response.jobs.length * policies(response).length,
      );
      for (const policy of policies(response)) {
        const subset = records.filter((row) => row.policy === policy.algorithm);
        expect(subset.map((row) => row.job_id)).toEqual(
          policy.outcomes.map((row) => row.job_id),
        );
        for (const metric of [
          "total_water_l",
          "facility_energy_kwh",
          "carbon_kg_co2e",
          "electricity_cost_usd",
        ] as const) {
          expect(
            subset.reduce((sum, row) => sum + Number(row[metric]), 0),
          ).toBeCloseTo(policy.summary.resources[metric], 10);
        }
        expect(subset[0].scenario_hash).toBe(response.scenario_hash);
        expect(JSON.parse(subset[0].run_parameters_json)).toEqual(
          response.parameters,
        );
        expect(subset[0].data_provenance).toBe("synthetic_illustrative");
      }
      if (kind === "unequal") {
        const row = records.find((record) => record.policy === "water_aware")!;
        expect(row.service_parity_vs_baseline).toBe("false");
        expect(row.headline_total_water_change_pct).toBe("");
        expect(row.comparison_basis).toContain("conditional subset");
      }
    },
  );
  it("quotes commas/newlines/quotes and neutralizes formulas without changing negative numeric values", () => {
    expect(csvCell('a,"b"\nc')).toBe('"a,""b""\nc"');
    expect(csvCell("=SUM(1,2)")).toBe('"\'=SUM(1,2)"');
    expect(csvCell("  @function")).toBe('"\'  @function"');
    expect(csvCell(-99)).toBe('"-99"');
    expect(csvCell(null)).toBe('""');
  });
  it("creates a genuine Blob download and releases its object URL", () => {
    vi.useFakeTimers();
    const create = vi.fn((_blob: Blob) => "blob:result");
    const revoke = vi.fn();
    vi.stubGlobal("URL", { createObjectURL: create, revokeObjectURL: revoke });
    const click = vi
      .spyOn(HTMLAnchorElement.prototype, "click")
      .mockImplementation(() => {});
    try {
      download(example, "json");
      expect(click).toHaveBeenCalledOnce();
      expect(create.mock.calls[0][0]).toBeInstanceOf(Blob);
      vi.runAllTimers();
      expect(revoke).toHaveBeenCalledWith("blob:result");
      expect(document.querySelector("a[download]")).toBeNull();
    } finally {
      vi.useRealTimers();
    }
  });
});
