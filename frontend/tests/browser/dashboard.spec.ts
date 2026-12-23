import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import type { CompareResponse } from "../../src/api/types";
import { number } from "../../src/presentation";

for (const viewport of [
  { width: 1440, height: 1000 },
  { width: 1366, height: 768 },
  { width: 834, height: 1112 },
  { width: 390, height: 844 },
  { width: 320, height: 740 },
]) {
  test(
    "real API workflow and accessibility at " + viewport.width + "px",
    async ({ page }, info) => {
      await page.setViewportSize(viewport);
      const pageErrors: string[] = [];
      page.on("pageerror", (error) => pageErrors.push(error.message));
      await page.goto("/");
      await expect(page.getByLabel("Synthetic preset")).toBeVisible();
      await expect(
        page.getByLabel("Workload size", { exact: true }),
      ).toHaveValue("300");
      await expect(page.getByRole("button", { name: /JSON/ })).toBeDisabled();
      await page.screenshot({
        path: info.outputPath("initial.png"),
        fullPage: true,
      });
      const initialAudit = await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
        .analyze();
      expect(initialAudit.violations).toEqual([]);
      const seed = page.getByLabel("Random seed", { exact: true });
      const initialSeed = await seed.inputValue();
      await seed.fill("4294967295");
      expect(
        await seed.evaluate((el) => el.scrollWidth <= el.clientWidth),
      ).toBe(true);
      await seed.fill(initialSeed);
      // Keyboard can reach the first form input and the submit action.
      await page.getByLabel("Synthetic preset").focus();
      await page.keyboard.press("ArrowDown");
      await page.getByLabel("Synthetic preset").selectOption("typical");
      await page.getByLabel("Workload size", { exact: true }).fill("50");
      await page.getByRole("checkbox", { name: /Multi-objective/ }).check();
      await page.getByLabel("Water", { exact: true }).fill("4");
      const responsePromise = page.waitForResponse(
        (response) =>
          response.url().endsWith("/api/compare") &&
          response.request().method() === "POST",
      );
      await page.getByRole("button", { name: "Run comparison" }).focus();
      await page.keyboard.press("Enter");
      const response = await responsePromise;
      expect(response.status()).toBe(200);
      const data = (await response.json()) as CompareResponse;
      expect(data.parameters.job_count).toBe(50);
      expect(data.parameters.objective_weights?.water).toBe(4);
      expect(data.algorithms).toEqual([
        "local_first",
        "water_aware",
        "multi_objective",
      ]);
      await expect(page.getByTestId("local_first-water")).toHaveText(
        number(data.baseline.summary.resources.total_water_l) + "L",
      );
      await expect(page.getByTestId("water_aware-water")).toHaveText(
        number(data.water_aware.summary.resources.total_water_l) + "L",
      );
      await expect(page.getByTestId("multi_objective-water")).toHaveText(
        number(data.multi_objective!.summary.resources.total_water_l) + "L",
      );
      await expect(page.getByText(/Settings have changed/)).toHaveCount(0);
      const warning = page.locator(".validity");
      await expect(warning).toBeInViewport();
      expect(
        await warning.evaluate(
          (el) =>
            el.getBoundingClientRect().bottom <=
            document.querySelector(".waters")!.getBoundingClientRect().top,
        ),
      ).toBe(true);
      expect(
        await page
          .locator(".legend .hat")
          .evaluate((el) => getComputedStyle(el).backgroundImage),
      ).toContain("gradient");
      const selector = page.getByRole("combobox", { name: "Trace job" });
      const alternate = data.baseline.decisions[1].job_id;
      await selector.selectOption(alternate);
      await expect(page.locator("#job-detail h4")).toHaveText(alternate);
      await expect(page.locator(".lane")).toHaveCount(data.algorithms.length);
      if (viewport.width <= 390) {
        const menu = page.getByRole("button", { name: "Navigation" });
        await menu.click();
        await expect(menu).toHaveAttribute("aria-expanded", "true");
        await page.keyboard.press("Escape");
        await expect(menu).toBeFocused();
        await menu.click();
        await page.getByRole("link", { name: "Compare", exact: true }).click();
        await expect(menu).toHaveAttribute("aria-expanded", "false");
        await expect(warning).toBeInViewport();
      }
      // Unlabeled allocation rows must remain identifiable without hue.
      const markers = await page
        .locator(".inline-legend .policy-dot")
        .evaluateAll((dots) => {
          const shape = (style: CSSStyleDeclaration) =>
            [style.borderRadius, style.transform].join(" ");
          const rows = document.querySelectorAll(".allocation-bar-row");
          return {
            legend: dots.map((dot) => shape(getComputedStyle(dot))),
            bars: Array.from(rows, (row) => {
              const marker = getComputedStyle(row, "::before");
              return marker.content === "none" ? null : shape(marker);
            }),
          };
        });
      expect(new Set(markers.legend).size).toBe(data.algorithms.length);
      expect(markers.bars).toEqual(
        data.facilities.flatMap(() => markers.legend),
      );
      const metrics = page.getByRole("region", {
        name: "Policy metric comparison",
        exact: true,
      });
      if (viewport.width <= 650) {
        await expect(metrics).toHaveAttribute("aria-describedby", /.+/);
        const hint = metrics.locator("..").locator(".table-scroll-hint");
        await expect(hint).toContainText("swipe or scroll horizontally");
        expect(
          await page
            .locator(".water-card .field-note")
            .first()
            .evaluate((el) => parseFloat(getComputedStyle(el).fontSize)),
        ).toBeGreaterThanOrEqual(13);
        expect(
          await page
            .locator(".run-caption .tag")
            .evaluate((el) => parseFloat(getComputedStyle(el).fontSize)),
        ).toBeGreaterThanOrEqual(12);
        await metrics.focus();
        await page.keyboard.press("ArrowRight");
        await expect
          .poll(() => metrics.evaluate((el) => el.scrollLeft))
          .toBeGreaterThan(0);
      } else if (viewport.width === 1440) {
        await expect(metrics).not.toHaveAttribute("aria-describedby");
      }
      if (!data.comparison.service_parity)
        await expect(
          page
            .getByText("Different jobs completed — compare with care")
            .first(),
        ).toBeVisible();
      const first = data.baseline.outcomes.find(
        (row) => row.status === "accepted",
      )!;
      const job = data.jobs.find((row) => row.id === first.job_id)!;
      const facility = data.facilities.find(
        (row) => row.id === first.facility_id,
      )!;
      // Independent dimensional check of one displayed outcome against the documented Python equations.
      expect(first.resources.direct_water_l).toBeCloseTo(
        job.energy_it_kwh * facility.wue_l_per_kwh_it,
        12,
      );
      expect(first.resources.facility_energy_kwh).toBeCloseTo(
        job.energy_it_kwh * facility.pue,
        12,
      );
      expect(first.resources.indirect_water_l).toBeCloseTo(
        first.resources.facility_energy_kwh *
          facility.grid_water_l_per_kwh_facility,
        12,
      );
      await page
        .getByRole("button", {
          name: new RegExp(data.facilities[0].region_label),
        })
        .click();
      await expect(
        page.getByRole("heading", {
          name: data.facilities[0].region_label,
          exact: true,
        }),
      ).toBeVisible();
      await page
        .getByRole("button", { name: data.jobs[0].id, exact: true })
        .click();
      await expect(
        page.getByText(data.water_aware.decisions[0].explanation, {
          exact: true,
        }),
      ).toBeVisible();
      await expect(selector).toHaveValue(data.jobs[0].id);
      await page.getByText("View water chart data", { exact: true }).click();
      await expect(
        page.getByRole("region", { name: "Water chart data", exact: true }),
      ).toBeVisible();
      await page
        .getByText("View facility allocation data", { exact: true })
        .click();
      const downloadPromise = page.waitForEvent("download");
      await page.getByRole("button", { name: /JSON/ }).click();
      const download = await downloadPromise;
      expect(download.suggestedFilename()).toContain("-seed42-");
      const stream = await download.createReadStream();
      const chunks: Buffer[] = [];
      for await (const chunk of stream!) chunks.push(Buffer.from(chunk));
      expect(JSON.parse(Buffer.concat(chunks).toString())).toEqual(data);
      await expect(page.getByRole("button", { name: /CSV/ })).toBeEnabled();
      const audit = await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
        .analyze();
      expect(audit.violations).toEqual([]);
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= window.innerWidth,
        ),
      ).toBe(true);
      await page.screenshot({
        path: info.outputPath("results.png"),
        fullPage: true,
      });
      expect(pageErrors).toEqual([]);
    },
  );
}

test("failure recovery, reduced motion and complete CSV download", async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await expect(page.getByLabel("Synthetic preset")).toBeVisible();
  await page.getByLabel("Workload size", { exact: true }).fill("50");
  await page.route("**/api/compare", (route) =>
    route.fulfill({
      status: 503,
      contentType: "application/json",
      body: JSON.stringify({
        error: {
          code: "compute_budget_exceeded",
          message: "Comparison exceeded its compute budget",
        },
      }),
    }),
  );
  await page.getByRole("button", { name: "Run comparison" }).click();
  await expect(page.getByRole("alert")).toContainText("Try fewer jobs");
  await page.unroute("**/api/compare");
  const responsePromise = page.waitForResponse((response) =>
    response.url().endsWith("/api/compare"),
  );
  await page.getByRole("button", { name: "Retry comparison" }).click();
  const data = (await (await responsePromise).json()) as CompareResponse;
  const downloadPromise = page.waitForEvent("download");
  await page.getByRole("button", { name: /CSV/ }).click();
  const stream = await (await downloadPromise).createReadStream();
  const chunks: Buffer[] = [];
  for await (const chunk of stream!) chunks.push(Buffer.from(chunk));
  const csv = Buffer.concat(chunks).toString();
  // No fields in the generated default fixture contain embedded newlines.
  expect(csv.trimEnd().split("\r\n")).toHaveLength(
    1 + data.job_count * data.algorithms.length,
  );
  expect(csv).toContain(data.scenario_hash);
  expect(csv).toContain("synthetic_illustrative");
});

test("real unequal-workload caveats stay readable and raw identifiers remain in technical details", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await expect(page.getByLabel("Synthetic preset")).toBeVisible();
  const responsePromise = page.waitForResponse((response) =>
    response.url().endsWith("/api/compare"),
  );
  await page
    .getByRole("button", { name: "Run comparison", exact: true })
    .click();
  const data = (await (await responsePromise).json()) as CompareResponse;
  expect(data.comparison.service_parity).toBe(false);
  const panel = page.locator(".interpretation").first();
  await expect(panel.locator(".interpretation-summary")).toContainText(
    "different job sets",
  );
  await expect(panel.locator(".interpretation-summary")).toContainText(
    String(data.comparison.baseline_jobs_completed),
  );
  await expect(panel.locator(".interpretation-summary")).toContainText(
    String(data.comparison.candidate_jobs_completed),
  );
  await expect(
    panel.getByText(
      /their total water use is not an equal-workload comparison/,
    ),
  ).toBeVisible();
  for (const warning of data.comparison.warnings)
    await expect(panel.getByText(warning, { exact: true })).not.toBeVisible();
  await panel
    .getByText("Technical warning identifiers", { exact: true })
    .click();
  for (const warning of data.comparison.warnings)
    await expect(panel.getByText(warning, { exact: true })).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  const audit = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
    .analyze();
  expect(audit.violations).toEqual([]);
  await panel
    .getByText("Technical warning identifiers", { exact: true })
    .click();
});
