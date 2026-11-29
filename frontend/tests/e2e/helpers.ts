import assert from "node:assert/strict";
import { expect, type Page } from "@playwright/test";
import type { CompareResponse, Policy } from "../../src/api/types";
import { integer, number, policies, rate } from "../../src/presentation";

export function scientific(result: CompareResponse) {
  const { timing: _timing, ...values } = result;
  return values;
}
export async function run(page: Page): Promise<CompareResponse> {
  const response = page.waitForResponse(
    (r) => r.url().endsWith("/api/compare") && r.request().method() === "POST",
  );
  await page
    .getByRole("button", { name: "Run comparison", exact: true })
    .click();
  const raw = await response;
  expect(raw.status()).toBe(200);
  const result = (await raw.json()) as CompareResponse;
  await expect(
    page.getByRole("button", { name: "Run comparison", exact: true }),
  ).toBeEnabled();
  for (const policy of policies(result))
    await expect(page.getByTestId(policy.algorithm + "-water")).toHaveText(
      number(policy.summary.resources.total_water_l) + "L",
    );
  return result;
}
export async function downloaded(
  page: Page,
  format: "JSON" | "CSV",
): Promise<string> {
  const event = page.waitForEvent("download");
  await page.getByRole("button", { name: new RegExp(format) }).click();
  const file = await event;
  expect(file.suggestedFilename()).toContain("aquacompute-");
  const stream = await file.createReadStream();
  const chunks: Buffer[] = [];
  for await (const chunk of stream!) chunks.push(Buffer.from(chunk));
  return Buffer.concat(chunks).toString("utf8");
}
// Node assertions keep exhaustive row checks out of Playwright's per-assertion
// trace recording. Browser interactions still use Playwright's auto-waiting expect.
function close(actual: number, expected: number, digits: number) {
  assert(
    Math.abs(actual - expected) < 0.5 * 10 ** -digits,
    `${actual} differs from ${expected} at ${digits} decimal places`,
  );
}
// Independent RFC 4180 reader, including escaped quotes and embedded newlines.
export function csvRecords(text: string): Record<string, string>[] {
  const rows: string[][] = [];
  let row: string[] = [];
  let cell = "";
  let quoted = false;
  for (let i = 0; i < text.length; i++) {
    const char = text[i];
    if (char === '"') {
      if (quoted && text[i + 1] === '"') {
        cell += '"';
        i++;
      } else quoted = !quoted;
    } else if (char === "," && !quoted) {
      row.push(cell);
      cell = "";
    } else if (char === "\r" && text[i + 1] === "\n" && !quoted) {
      row.push(cell);
      rows.push(row);
      row = [];
      cell = "";
      i++;
    } else cell += char;
  }
  assert.equal(quoted, false);
  assert(rows.length > 1);
  const [headers, ...records] = rows;
  return records.map((values) => {
    assert.equal(values.length, headers.length);
    return Object.fromEntries(
      headers.map((key, index) => [key, values[index]]),
    );
  });
}
const resourceFields = [
  "it_energy_kwh",
  "facility_energy_kwh",
  "direct_water_l",
  "indirect_water_l",
  "total_water_l",
  "carbon_kg_co2e",
  "electricity_cost_usd",
] as const;
export function reconcileCsv(text: string, result: CompareResponse) {
  const rows = csvRecords(text);
  assert.equal(rows.length, result.job_count * result.algorithms.length);
  const jobs = new Map(result.jobs.map((job) => [job.id, job]));
  for (const policy of policies(result)) {
    const records = rows.filter((row) => row.policy === policy.algorithm);
    const outcomes = new Map(policy.outcomes.map((row) => [row.job_id, row]));
    assert.equal(
      new Set(records.map((row) => row.job_id)).size,
      result.job_count,
    );
    for (const row of records) {
      const outcome = outcomes.get(row.job_id)!;
      const job = jobs.get(row.job_id)!;
      assert.equal(row.scenario_hash, result.scenario_hash);
      assert.equal(row.experiment_hash, result.experiment_hash);
      assert.equal(row.model_version, result.model_version);
      assert.equal(row.data_provenance, "synthetic_illustrative");
      assert.deepEqual(JSON.parse(row.run_parameters_json), result.parameters);
      assert.equal(row.status, outcome.status);
      assert.equal(row.facility_id, outcome.facility_id ?? "");
      assert.equal(Number(row.arrival_min), job.arrival_min);
      assert.equal(
        row.latency_ms,
        outcome.latency_ms === null ? "" : String(outcome.latency_ms),
      );
      for (const key of resourceFields)
        assert.equal(Number(row[key]), outcome.resources[key]);
    }
    for (const key of resourceFields)
      close(
        records.reduce((sum, row) => sum + Number(row[key]), 0),
        policy.summary.resources[key],
        9,
      );
    const pair =
      policy.algorithm === "water_aware"
        ? result.comparison
        : policy.algorithm === "multi_objective"
          ? result.multi_objective_comparison
          : null;
    if (pair) {
      assert(
        records.every(
          (row) =>
            row.service_parity_vs_baseline === String(pair.service_parity),
        ),
      );
      assert(
        records.every(
          (row) =>
            row.headline_total_water_change_pct ===
            (pair.headline_total_water_change_pct === null
              ? ""
              : String(pair.headline_total_water_change_pct)),
        ),
      );
      const shared = records.filter(
        (row) => row.shared_completed_job === "true",
      );
      assert.deepEqual(
        shared.map((row) => row.job_id).sort(),
        [...pair.shared_job_ids].sort(),
      );
      const sharedIds = new Set(pair.shared_job_ids);
      const baseline = rows.filter(
        (row) => row.policy === "local_first" && sharedIds.has(row.job_id),
      );
      for (const key of resourceFields) {
        close(
          shared.reduce((sum, row) => sum + Number(row[key]), 0),
          pair.matched_job_totals.candidate[key],
          9,
        );
        close(
          baseline.reduce((sum, row) => sum + Number(row[key]), 0),
          pair.matched_job_totals.baseline[key],
          9,
        );
      }
    }
  }
  return rows;
}
export function checkAccounting(result: CompareResponse) {
  const jobs = new Map(result.jobs.map((job) => [job.id, job]));
  const sites = new Map(result.facilities.map((site) => [site.id, site]));
  for (const policy of policies(result)) {
    for (const row of policy.outcomes) {
      if (row.status === "rejected") {
        assert(Object.values(row.resources).every((value) => value === 0));
        continue;
      }
      const job = jobs.get(row.job_id)!;
      const site = sites.get(row.facility_id!)!;
      close(
        row.resources.direct_water_l,
        job.energy_it_kwh * site.wue_l_per_kwh_it,
        11,
      );
      close(
        row.resources.facility_energy_kwh,
        job.energy_it_kwh * site.pue,
        11,
      );
      close(
        row.resources.indirect_water_l,
        row.resources.facility_energy_kwh * site.grid_water_l_per_kwh_facility,
        11,
      );
      close(
        row.resources.carbon_kg_co2e,
        row.resources.facility_energy_kwh * site.carbon_kg_per_kwh_facility,
        11,
      );
      close(
        row.resources.electricity_cost_usd,
        row.resources.facility_energy_kwh * site.usd_per_kwh_facility,
        11,
      );
      assert(row.completion_min! >= job.arrival_min);
      assert(row.completion_min! <= job.deadline_min);
      assert(row.latency_ms! <= job.max_network_latency_ms);
    }
  }
}
export async function displayedMetrics(page: Page, result: CompareResponse) {
  const values: [string, (p: Policy) => string][] = [
    [
      "Completed / generated jobs",
      (p) =>
        integer(p.summary.jobs_completed) + " / " + integer(result.job_count),
    ],
    [
      "Accepted / rejected jobs",
      (p) =>
        integer(p.summary.jobs_accepted) +
        " / " +
        integer(p.summary.jobs_rejected),
    ],
    ["Acceptance rate", (p) => rate(p.summary.acceptance_rate)],
    [
      "IT energy served (kWh)",
      (p) => number(p.summary.resources.it_energy_kwh),
    ],
    [
      "Facility electricity (kWh)",
      (p) => number(p.summary.resources.facility_energy_kwh),
    ],
    [
      "Operational carbon (kg CO₂e)",
      (p) => number(p.summary.resources.carbon_kg_co2e),
    ],
    [
      "Electricity cost (USD)",
      (p) => "$" + number(p.summary.resources.electricity_cost_usd),
    ],
    ["Mean network latency (ms)", (p) => number(p.summary.mean_latency_ms)],
    ["p95 network latency (ms)", (p) => number(p.summary.p95_latency_ms)],
    ["Max network latency (ms)", (p) => number(p.summary.max_latency_ms)],
    [
      "Water intensity (L / IT kWh served)",
      (p) => number(p.summary.water_per_it_kwh),
    ],
    [
      "Deadline-compliant / missed jobs",
      (p) =>
        integer(p.summary.deadline_compliant_jobs) +
        " / " +
        integer(p.summary.deadline_missed_jobs),
    ],
    [
      "On-time share of completed jobs",
      (p) => rate(p.summary.deadline_compliance_rate),
    ],
    [
      "On-time share of generated jobs",
      (p) => rate(p.summary.deadline_service_rate),
    ],
  ];
  const table = page.getByRole("region", {
    name: "Policy metric comparison",
    exact: true,
  });
  for (const [label, format] of values) {
    const row = table.getByRole("row").filter({
      has: page.getByRole("rowheader", { name: label, exact: true }),
    });
    const cells = await row.getByRole("cell").allTextContents();
    expect(cells).toEqual(policies(result).map(format));
  }
}
