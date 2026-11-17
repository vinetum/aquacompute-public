import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import Comparison from "../components/Comparison";
import { exportJson } from "../export";
import { example, fixtures } from "./fixtures";

describe("plain-language scientific interpretation", () => {
  it.each([
    [
      "unequal",
      "different job sets",
      "does not establish an equal-workload improvement",
    ],
    [
      "different_ids",
      "different job sets",
      "does not establish an equal-workload improvement",
    ],
    ["negative", "used more modeled water", "a water increase, not a saving"],
    [
      "equal",
      "used the same modeled total water",
      "no modeled water advantage",
    ],
    ["zero", "used the same modeled total water", "no modeled water advantage"],
    ["rejected", "Neither policy completed a job", "not improved efficiency"],
  ])(
    "explains %s without turning reduced service into savings",
    (name, meaning, caveat) => {
      render(<Comparison result={fixtures[name]} />);
      const summaries = [
        ...document.querySelectorAll(".interpretation-summary"),
      ];
      expect(
        summaries.some(
          (node) =>
            node.textContent?.includes(meaning) &&
            node.textContent?.includes(caveat),
        ),
      ).toBe(true);
    },
  );

  it("qualifies a valid equal-workload decrease as synthetic rather than measured savings", () => {
    expect(example.comparison.service_parity).toBe(true);
    expect(example.comparison.water_difference_l).toBeGreaterThan(0);
    render(<Comparison result={example} />);
    expect(
      screen.getByText(
        /used less modeled water while completing the same jobs/,
      ),
    ).toHaveTextContent("not measured real-world savings");
    expect(screen.getByText("20.54% lower modeled water")).toBeVisible();
  });

  it("shows meaningful warning text while keeping exact identifiers collapsed and exports untouched", async () => {
    const result = structuredClone(fixtures.unequal);
    const before = structuredClone(result);
    render(<Comparison result={result} />);
    expect(
      screen.getAllByText(
        /their total water use is not an equal-workload comparison/,
      )[0],
    ).toBeVisible();
    expect(
      screen.getAllByText(
        /This selected subset may not represent the full workload/,
      )[0],
    ).toBeVisible();
    const raw = screen.getAllByText(
      "different_completed_jobs_compare_with_care",
    )[0];
    expect(raw).not.toBeVisible();
    await userEvent
      .setup()
      .click(screen.getAllByText("Technical warning identifiers")[0]);
    expect(raw).toBeVisible();
    expect(JSON.parse(exportJson(result))).toEqual(before);
    expect(result).toEqual(before);
  });

  it("explains undefined zero-baseline percentages without inventing a percentage", () => {
    render(<Comparison result={fixtures.zero} />);
    expect(
      screen.getAllByText(
        "Baseline modeled water is zero, so a percentage change cannot be calculated.",
      )[0],
    ).toBeVisible();
    expect(
      screen.getAllByText("Water change percentage unavailable")[0],
    ).toBeVisible();
    expect(
      screen.getAllByText("baseline_water_zero_percentage_undefined")[0],
    ).not.toBeVisible();
  });

  it("keeps unfamiliar warning identifiers private until technical details are opened", async () => {
    const result = structuredClone(example);
    result.comparison.warnings = ["future_warning_identifier", "constructor"];
    render(<Comparison result={result} />);
    expect(
      screen.getAllByText(/An additional comparison caveat applies/)[0],
    ).toBeVisible();
    expect(screen.getByText("future_warning_identifier")).not.toBeVisible();
    expect(screen.getByText("constructor")).not.toBeVisible();
    await userEvent
      .setup()
      .click(screen.getByText("Technical warning identifiers"));
    expect(screen.getByText("future_warning_identifier")).toBeVisible();
    expect(screen.getByText("constructor")).toBeVisible();
  });
});
