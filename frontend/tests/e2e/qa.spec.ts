import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { downloaded, reconcileCsv, run, scientific } from "./helpers";

for (const width of [1440, 390]) {
  test(
    "QA keyboard, filtering, paging and all policy details at " + width,
    async ({ page }) => {
      await page.setViewportSize({ width, height: 1000 });
      await page.goto("/");
      await expect(page.getByLabel("Synthetic preset")).toBeVisible();
      await page.keyboard.press("Tab");
      await expect(
        page.getByRole("link", { name: "Skip to experiment" }),
      ).toBeFocused();
      await page.keyboard.press("Enter");
      await page.getByRole("checkbox", { name: /Multi-objective/ }).check();
      const result = await run(page);
      const placement = page.getByRole("region", {
        name: "Job placements",
        exact: true,
      });
      const initial = await placement
        .locator("tbody tr button")
        .allTextContents();
      await page.getByRole("button", { name: "Next", exact: true }).focus();
      await page.keyboard.press("Enter");
      expect(
        await placement.locator("tbody tr button").allTextContents(),
      ).not.toEqual(initial);
      await page.getByRole("button", { name: "Previous", exact: true }).focus();
      await page.keyboard.press("Enter");
      expect(
        await placement.locator("tbody tr button").allTextContents(),
      ).toEqual(initial);
      for (const value of ["rejected", "different"]) {
        await page.getByLabel("Outcome filter").selectOption(value);
        const ids = await placement
          .locator("tbody tr button")
          .allTextContents();
        expect(ids.length).toBeGreaterThan(0);
        for (const id of ids) {
          const rows = [
            result.baseline,
            result.water_aware,
            result.multi_objective!,
          ].map((r) => r.outcomes.find((o) => o.job_id === id)!);
          expect(
            value === "rejected"
              ? rows.some((r) => r.status === "rejected")
              : new Set(rows.map((r) => r.facility_id)).size > 1,
          ).toBe(true);
        }
      }
      await page.getByLabel("Find job ID").fill("INVENTED_NO_MATCH");
      await expect(
        page.getByText(
          "No jobs match these filters. Clear the search or choose All jobs.",
        ),
      ).toBeVisible();
      await page.getByLabel("Find job ID").fill("");
      await page.getByLabel("Outcome filter").selectOption("all");
      await page
        .getByRole("button", { name: result.jobs[0].id, exact: true })
        .focus();
      await page.keyboard.press("Enter");
      for (const [name, policy] of [
        ["Baseline", result.baseline],
        ["Water-aware", result.water_aware],
        ["Multi-objective", result.multi_objective!],
      ] as const) {
        const button = page
          .locator(".policy-switch")
          .getByRole("button", { name, exact: true });
        await button.focus();
        await page.keyboard.press("Enter");
        await expect(button).toHaveAttribute("aria-pressed", "true");
        await expect(
          page.getByText(policy.decisions[0].explanation, { exact: true }),
        ).toBeVisible();
      }
      for (const summary of await page.locator("summary").all()) {
        await summary.focus();
        const details = summary.locator("..");
        if (!(await details.evaluate((e) => e.hasAttribute("open"))))
          await page.keyboard.press("Enter");
        await expect(details).toHaveAttribute("open", "");
      }
      const audit = await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
        .analyze();
      expect(audit.violations).toEqual([]);
      expect(JSON.parse(await downloaded(page, "JSON"))).toEqual(result);
      reconcileCsv(await downloaded(page, "CSV"), result);
    },
  );
}

test("QA contradictory typed response preserves the genuine previous run and retries", async ({
  page,
}) => {
  await page.goto("/");
  await expect(page.getByLabel("Synthetic preset")).toBeVisible();
  await page.getByLabel("Workload size", { exact: true }).fill("50");
  const first = await run(page);
  await page.route("**/api/compare", async (route) => {
    const actual = await route.fetch();
    const data = await actual.json();
    data.parameters.seed = data.seed + 1; // deliberate test-only corruption, valid wire types
    await route.fulfill({ response: actual, json: data });
  });
  await page
    .getByRole("button", { name: "Run comparison", exact: true })
    .click();
  await expect(page.getByRole("alert")).toContainText("inconsistent");
  expect(JSON.parse(await downloaded(page, "JSON"))).toEqual(first);
  await page.unroute("**/api/compare");
  const received = page.waitForResponse((r) =>
    r.url().endsWith("/api/compare"),
  );
  await page.getByRole("button", { name: "Retry comparison" }).click();
  const again = await (await received).json();
  expect(scientific(again)).toEqual(scientific(first));
  await expect(
    page.getByRole("button", { name: "Run comparison", exact: true }),
  ).toBeEnabled();
});
