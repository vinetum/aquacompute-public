import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import type { CompareResponse } from "../../src/api/types";
import {
  checkAccounting,
  downloaded,
  displayedMetrics,
  reconcileCsv,
  run,
  scientific,
} from "./helpers";

for (const viewport of [
  { width: 1440, height: 1000 },
  { width: 834, height: 1112 },
  { width: 390, height: 844 },
]) {
  test(
    "complete reproducible user journey at " + viewport.width + "px",
    async ({ page }, info) => {
      await page.setViewportSize(viewport);
      const errors: string[] = [];
      page.on("pageerror", (error) => errors.push(error.message));
      await page.goto("/experiment/replay"); // real SPA fallback, then same-origin API
      await expect(page.getByLabel("Synthetic preset")).toBeVisible();
      await expect(page.getByRole("button", { name: /JSON/ })).toBeDisabled();
      const initial = await run(page);
      expect(initial.parameters).toMatchObject({
        seed: 42,
        job_count: 300,
        scenario: "typical",
      });
      checkAccounting(initial);
      await displayedMetrics(page, initial);
      if (!initial.comparison.service_parity)
        await expect(
          page.getByText("Different jobs completed — compare with care"),
        ).toBeVisible();
      await page
        .getByRole("button", {
          name: new RegExp(initial.facilities[0].region_label),
        })
        .click();
      await expect(
        page.getByRole("heading", {
          name: initial.facilities[0].region_label,
          exact: true,
        }),
      ).toBeVisible();
      await page.getByLabel("Find job ID").fill(initial.jobs[0].id);
      await page
        .getByRole("button", { name: initial.jobs[0].id, exact: true })
        .click();
      await expect(
        page.getByText(initial.water_aware.decisions[0].explanation, {
          exact: true,
        }),
      ).toBeVisible();
      await page
        .getByRole("link", { name: "Methodology", exact: true })
        .click();
      await page
        .getByText("Accounting equations and units", { exact: true })
        .click();
      await expect(
        page.getByText("Facility energy [kWh] = IT energy [kWh] × PUE", {
          exact: true,
        }),
      ).toBeVisible();
      await page
        .getByText("Assumptions, boundaries and limitations", { exact: true })
        .click();
      await expect(
        page.getByText(/No queues, retries or preemption/),
      ).toBeVisible();
      expect(JSON.parse(await downloaded(page, "JSON"))).toEqual(initial);
      reconcileCsv(await downloaded(page, "CSV"), initial);
      // Draft edits must never silently change an earlier result or its downloads.
      await page.getByLabel("Random seed").fill("43");
      await expect(page.getByText(/Settings have changed/)).toBeVisible();
      expect(JSON.parse(await downloaded(page, "JSON"))).toEqual(initial);
      const changed = await run(page);
      expect(changed.scenario_hash).not.toBe(initial.scenario_hash);
      expect(changed.jobs).not.toEqual(initial.jobs);
      await page.getByLabel("Random seed").fill("42");
      await page.getByRole("checkbox", { name: /Multi-objective/ }).check();
      await page.getByLabel("Water", { exact: true }).fill("2");
      await page.getByLabel("Carbon", { exact: true }).fill("1");
      await page.getByLabel("Cost", { exact: true }).fill("0");
      await page.getByLabel("Latency", { exact: true }).fill("3");
      await page.getByLabel("Detailed decision previews").fill("3");
      const weighted = await run(page);
      expect(weighted.scenario_hash).toBe(initial.scenario_hash);
      expect(weighted.jobs).toEqual(initial.jobs);
      expect(weighted.baseline.outcomes).toEqual(initial.baseline.outcomes);
      expect(weighted.water_aware.outcomes).toEqual(
        initial.water_aware.outcomes,
      );
      expect(weighted.algorithms).toEqual([
        "local_first",
        "water_aware",
        "multi_objective",
      ]);
      expect(weighted.multi_objective!.decisions).toHaveLength(3);
      const replay = await run(page);
      expect(scientific(replay)).toEqual(scientific(weighted));
      expect(JSON.parse(await downloaded(page, "JSON"))).toEqual(replay);
      reconcileCsv(await downloaded(page, "CSV"), replay);
      await page.getByLabel("Synthetic preset").selectOption("heatwave");
      const heatwave = await run(page);
      expect(heatwave.jobs).toEqual(weighted.jobs);
      expect(heatwave.scenario_hash).not.toBe(weighted.scenario_hash);
      heatwave.facilities.forEach((site, index) => {
        expect(site.pue).toBeCloseTo(weighted.facilities[index].pue + 0.15, 12);
        expect(site.wue_l_per_kwh_it).toBeCloseTo(
          weighted.facilities[index].wue_l_per_kwh_it * 1.25,
          12,
        );
      });
      checkAccounting(heatwave);
      await displayedMetrics(page, heatwave);
      expect(JSON.parse(await downloaded(page, "JSON"))).toEqual(heatwave);
      reconcileCsv(await downloaded(page, "CSV"), heatwave);
      await page.getByText("View water chart data", { exact: true }).click();
      await expect(
        page.getByRole("region", { name: "Water chart data", exact: true }),
      ).toBeVisible();
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBe(true);
      const audit = await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
        .analyze();
      expect(audit.violations).toEqual([]);
      await page.screenshot({
        path: info.outputPath("completed-journey.png"),
        fullPage: true,
      });
      expect(errors).toEqual([]);
      await page
        .getByRole("button", { name: "Reset to defaults", exact: true })
        .click();
      await expect(
        page.getByText(
          "No simulation has run. No water estimates or savings have been calculated.",
          { exact: true },
        ),
      ).toBeVisible();
      await expect(page.getByRole("button", { name: /CSV/ })).toBeDisabled();
    },
  );
}

test("four presets change actual assumptions and retain the same workload for a fixed seed", async ({
  page,
}) => {
  await page.goto("/");
  await expect(page.getByLabel("Synthetic preset")).toBeVisible();
  await page.getByLabel("Workload size", { exact: true }).fill("50");
  const typical = await run(page);
  for (const preset of ["heatwave", "scarcity", "capacity"]) {
    await page.getByLabel("Synthetic preset").selectOption(preset);
    const result = await run(page);
    expect(result.jobs).toEqual(typical.jobs);
    expect(result.scenario_hash).not.toBe(typical.scenario_hash);
    expect(result.facilities).not.toEqual(typical.facilities);
    checkAccounting(result);
  }
});

test("maximum workload retains all policy rows while rendering only a bounded job page", async ({
  page,
}, info) => {
  await page.goto("/");
  await expect(page.getByLabel("Synthetic preset")).toBeVisible();
  await page.getByLabel("Workload size", { exact: true }).fill("2000");
  await page.getByLabel("Synthetic preset").selectOption("capacity");
  await page.getByRole("checkbox", { name: /Multi-objective/ }).check();
  await page.getByLabel("Detailed decision previews").fill("50");
  const started = performance.now();
  const result = await run(page);
  const readyMs = performance.now() - started;
  expect(result.job_count).toBe(2000);
  expect(result.multi_objective!.outcomes).toHaveLength(2000);
  await expect(
    page
      .getByRole("region", { name: "Job placements", exact: true })
      .locator("tbody tr"),
  ).toHaveCount(10);
  const json = await downloaded(page, "JSON");
  expect(JSON.parse(json)).toEqual(result);
  const csv = await downloaded(page, "CSV");
  reconcileCsv(csv, result);
  const cdp = await page.context().newCDPSession(page);
  const heap = await cdp.send("Runtime.getHeapUsage");
  await info.attach("local-browser-observation", {
    contentType: "application/json",
    body: JSON.stringify(
      {
        note: "One local browser observation, not a production benchmark. UI-ready time includes automation; JS heap is a snapshot after downloads, not browser RSS or peak memory.",
        jobs: 2000,
        policies: 3,
        decisionLimit: 50,
        uiActionToReadyMs: readyMs,
        jsonExportBytes: Buffer.byteLength(json),
        csvExportBytes: Buffer.byteLength(csv),
        jsHeapUsedBytes: heap.usedSize,
        jsHeapAllocatedBytes: heap.totalSize,
      },
      null,
      2,
    ),
  });
});

test("invalid controls make no POST; invalid HTTP bodies return safe 4xx", async ({
  page,
}) => {
  await page.goto("/");
  await expect(page.getByLabel("Synthetic preset")).toBeVisible();
  let posted = 0;
  page.on("request", (r) => {
    if (r.url().endsWith("/api/compare") && r.method() === "POST") posted++;
  });
  for (const [label, value] of [
    ["Workload size", "49"],
    ["Random seed", "-1"],
    ["Detailed decision previews", "51"],
  ]) {
    await page.getByLabel(label, { exact: true }).fill(value);
    await page
      .getByRole("button", { name: "Run comparison", exact: true })
      .click();
    await expect(page.getByRole("alert")).toContainText(
      "Check the highlighted settings",
    );
    await page
      .getByRole("button", { name: "Reset to defaults", exact: true })
      .click();
  }
  expect(posted).toBe(0);
  for (const body of [
    { job_count: 2001 },
    { seed: -1 },
    { scenario: "unknown" },
    { algorithms: ["local_first"] },
    {
      algorithms: ["local_first", "water_aware", "multi_objective"],
      objective_weights: { water: 0, carbon: 0, cost: 0, latency: 0 },
    },
  ]) {
    const response = await page.request.post("/api/compare", { data: body });
    expect(response.status()).toBe(422);
    expect((await response.json()).error.message).toBeTruthy();
  }
  const oversized = await page.request.post("/api/compare", {
    data: " ".repeat(16385),
    headers: { "Content-Type": "application/json" },
  });
  expect(oversized.status()).toBe(413);
  const nan = await page.request.post("/api/compare", {
    data: '{"seed":NaN}',
    headers: { "Content-Type": "application/json" },
  });
  expect(nan.status()).toBe(422);
});

test("backend network unavailability and recovery preserve the last successful run", async ({
  page,
  context,
}) => {
  await page.route("**/api/health", (route) =>
    route.abort("connectionrefused"),
  );
  await page.goto("/");
  await expect(
    page.getByRole("button", { name: "Retry connection" }),
  ).toBeVisible();
  await page.unroute("**/api/health");
  await page.getByRole("button", { name: "Retry connection" }).click();
  await expect(page.getByLabel("Synthetic preset")).toBeVisible();
  await page.getByLabel("Workload size", { exact: true }).fill("50");
  const first = await run(page);
  await context.setOffline(true);
  await page
    .getByRole("button", { name: "Run comparison", exact: true })
    .click();
  await expect(page.getByRole("alert")).toContainText(
    "previous successful run",
  );
  expect(JSON.parse(await downloaded(page, "JSON"))).toEqual(first);
  await context.setOffline(false);
  const response = page.waitForResponse((r) =>
    r.url().endsWith("/api/compare"),
  );
  await page.getByRole("button", { name: "Retry comparison" }).click();
  const again = (await (await response).json()) as CompareResponse;
  await expect(
    page.getByRole("button", { name: "Run comparison", exact: true }),
  ).toBeEnabled();
  expect(scientific(again)).toEqual(scientific(first));
});

for (const [seed, meaning] of [
  [1001, "higher modeled water"],
  [1002, "No modeled water difference"],
  [1003, "Different jobs completed"],
  [1004, "Different jobs completed"],
  [1005, "Water change percentage unavailable"],
  [1006, "No jobs completed"],
] as const) {
  test(
    "test-only scientific counterexample " +
      seed +
      " flows through the real API and downloads",
    async ({ page }) => {
      await page.goto("http://127.0.0.1:10009/");
      await expect(page.getByLabel("Synthetic preset")).toBeVisible();
      await page.getByLabel("Workload size", { exact: true }).fill("50");
      await page.getByLabel("Random seed").fill(String(seed));
      const result = await run(page);
      checkAccounting(result);
      await displayedMetrics(page, result);
      await expect(page.getByText(new RegExp(meaning)).first()).toBeVisible();
      if (seed === 1004) {
        expect(result.comparison.baseline_jobs_completed).toBe(
          result.comparison.candidate_jobs_completed,
        );
        expect(result.comparison.service_parity).toBe(false);
      }
      if (seed === 1006) {
        expect(result.baseline.summary.jobs_completed).toBe(0);
        expect(result.baseline.outcomes).toHaveLength(50);
      }
      expect(JSON.parse(await downloaded(page, "JSON"))).toEqual(result);
      reconcileCsv(await downloaded(page, "CSV"), result);
    },
  );
}

test("a test-only internal engine failure produces a safe real HTTP 500 and retry recovers", async ({
  page,
}) => {
  await page.goto("http://127.0.0.1:10009/");
  await expect(page.getByLabel("Synthetic preset")).toBeVisible();
  await page.getByLabel("Workload size", { exact: true }).fill("50");
  await page.getByLabel("Random seed").fill("1099");
  const failed = page.waitForResponse((r) => r.url().endsWith("/api/compare"));
  await page
    .getByRole("button", { name: "Run comparison", exact: true })
    .click();
  expect((await failed).status()).toBe(500);
  await expect(page.getByRole("alert")).toContainText(
    "Unexpected server error",
  );
  await expect(page.getByRole("alert")).not.toContainText("sentinel");
  const retry = page.waitForResponse((r) => r.url().endsWith("/api/compare"));
  await page.getByRole("button", { name: "Retry comparison" }).click();
  expect((await retry).status()).toBe(200);
  await expect(page.getByTestId("local_first-water")).toBeVisible();
});

test("a pending real comparison disables duplicate submission and clears cleanly", async ({
  page,
}) => {
  await page.goto("/");
  await expect(page.getByLabel("Synthetic preset")).toBeVisible();
  await page.getByLabel("Workload size", { exact: true }).fill("50");
  let release!: () => void;
  let fetched!: () => void;
  const gate = new Promise<void>((resolve) => {
    release = resolve;
  });
  const received = new Promise<void>((resolve) => {
    fetched = resolve;
  });
  let posts = 0;
  await page.route("**/api/compare", async (route) => {
    posts++;
    const real = await route.fetch();
    fetched();
    await gate; // delay delivery of the genuine response; do not fabricate data
    await route.fulfill({ response: real });
  });
  const response = page.waitForResponse((r) =>
    r.url().endsWith("/api/compare"),
  );
  await page
    .getByRole("button", { name: "Run comparison", exact: true })
    .click();
  try {
    await received;
    await expect(
      page.getByRole("button", { name: "Running comparison…", exact: true }),
    ).toBeDisabled();
    await expect(page.getByLabel("Synthetic preset")).toBeDisabled();
    await expect(page.getByRole("button", { name: /JSON/ })).toBeDisabled();
    await expect(page.locator("#results")).toHaveAttribute("aria-busy", "true");
    expect(posts).toBe(1);
  } finally {
    release();
  }
  const result = (await (await response).json()) as CompareResponse;
  await expect(page.locator("#results")).toHaveAttribute("aria-busy", "false");
  await expect(
    page.getByRole("button", { name: "Run comparison", exact: true }),
  ).toBeEnabled();
  expect(JSON.parse(await downloaded(page, "JSON"))).toEqual(result);
});
