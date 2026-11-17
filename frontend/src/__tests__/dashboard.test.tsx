import {
  act,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import App from "../App";
import Comparison from "../components/Comparison";
import Charts from "../components/Charts";
import FacilityDiagram from "../components/FacilityDiagram";
import DecisionInspector from "../components/DecisionInspector";
import {
  fixtures,
  metadata,
  healthResponse,
  example,
  jsonResponse,
} from "./fixtures";
import type { CompareRequest, CompareResponse } from "../api/types";

function api(
  result: CompareResponse = fixtures.hand,
  handler?: (body: CompareRequest) => Promise<Response>,
) {
  const calls: CompareRequest[] = [];
  const fetcher = vi.fn(async (path: string, options?: RequestInit) => {
    if (path === "/api/health") return jsonResponse(healthResponse);
    if (path === "/api/metadata") return jsonResponse(metadata);
    if (path !== "/api/compare")
      throw new Error("Unexpected endpoint: " + path);
    const request = JSON.parse(options?.body as string) as CompareRequest;
    calls.push(request);
    return handler ? handler(request) : jsonResponse(result);
  });
  vi.stubGlobal("fetch", fetcher);
  return { fetcher, calls };
}
async function ready() {
  const user = userEvent.setup();
  render(<App />);
  await screen.findByLabelText("Synthetic preset");
  return user;
}
async function configure(user: ReturnType<typeof userEvent.setup>) {
  await user.clear(screen.getByLabelText("Workload size"));
  await user.type(screen.getByLabelText("Workload size"), "50");
  await user.clear(screen.getByLabelText("Detailed decision previews"));
  await user.type(screen.getByLabelText("Detailed decision previews"), "2");
  await user.click(screen.getByRole("checkbox", { name: /Multi-objective/ }));
}

describe("dashboard workflow using actual API response fixtures", () => {
  it("loads metadata defaults, required policies, honest empty state and disabled exports without an automatic simulation", async () => {
    const { calls } = api();
    await ready();
    expect(screen.getByLabelText("Workload size")).toHaveValue(300);
    expect(screen.getByLabelText("Random seed")).toHaveValue("42");
    expect(screen.getByLabelText("Synthetic preset")).toHaveValue("typical");
    expect(screen.getByRole("checkbox", { name: /Baseline/ })).toBeChecked();
    expect(screen.getByRole("checkbox", { name: /Baseline/ })).toBeDisabled();
    expect(screen.getByText(/No simulation has run/)).toBeVisible();
    expect(screen.getByRole("button", { name: /JSON/ })).toBeDisabled();
    expect(screen.getByLabelText("Model limitations")).toHaveTextContent(
      "Not measured water savings",
    );
    expect(calls).toHaveLength(0);
  });
  it("traces every control to the request and displays real metrics, with stable result provenance while editing", async () => {
    const { calls } = api();
    const user = await ready();
    await configure(user);
    await user.selectOptions(
      screen.getByLabelText("Synthetic preset"),
      "heatwave",
    );
    await user.clear(screen.getByLabelText("Random seed"));
    await user.type(screen.getByLabelText("Random seed"), "17");
    await user.clear(screen.getByLabelText("Water", { exact: true }));
    await user.type(screen.getByLabelText("Water", { exact: true }), "4");
    await user.click(screen.getByRole("button", { name: /Run comparison/ }));
    await screen.findByTestId("local_first-water");
    expect(calls).toEqual([
      {
        scenario: "heatwave",
        seed: 17,
        job_count: 50,
        decision_limit: 2,
        algorithms: ["local_first", "water_aware", "multi_objective"],
        objective_weights: { water: 4, carbon: 1, cost: 1, latency: 1 },
      },
    ]);
    expect(screen.getByTestId("local_first-water")).toHaveTextContent("1.40");
    expect(
      screen.getByRole("region", { name: "Policy metric comparison" }),
    ).toHaveTextContent("3.00");
    expect(screen.getByRole("button", { name: /JSON/ })).toBeEnabled();
    expect(screen.getByText(/Settings have changed/)).toBeVisible();
    expect(screen.getByText(/Typical · 50 jobs · Seed/)).toBeVisible();
    await user.click(screen.getByRole("button", { name: "Reset to defaults" }));
    expect(screen.queryByTestId("local_first-water")).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: /JSON/ })).toBeDisabled();
    expect(screen.getByLabelText("Workload size")).toHaveValue(300);
  });
  it("does not mark an unedited completed configuration as changed", async () => {
    api();
    const user = await ready();
    await configure(user);
    await user.click(screen.getByRole("button", { name: /Run comparison/ }));
    await screen.findByTestId("local_first-water");
    expect(screen.queryByText(/Settings have changed/)).not.toBeInTheDocument();
  });
  it.each([
    ["Workload size", "49"],
    ["Random seed", "4294967296"],
    ["Random seed", "1.2"],
    ["Detailed decision previews", "51"],
  ])("validates %s=%s before an expensive request", async (label, value) => {
    const { calls } = api();
    const user = await ready();
    await user.clear(screen.getByLabelText(label));
    await user.type(screen.getByLabelText(label), value);
    await user.click(screen.getByRole("button", { name: /Run comparison/ }));
    expect(screen.getByRole("alert")).toHaveTextContent(
      "Check the highlighted settings",
    );
    expect(calls).toHaveLength(0);
    await waitFor(() => expect(screen.getByLabelText(label)).toHaveFocus());
  });
  it("rejects all-zero weights and allows zero on individual objectives", async () => {
    const { calls } = api();
    const user = await ready();
    await configure(user);
    for (const name of ["Water", "Carbon", "Cost", "Latency"]) {
      await user.clear(screen.getByLabelText(name, { exact: true }));
      await user.type(screen.getByLabelText(name, { exact: true }), "0");
    }
    await user.click(screen.getByRole("button", { name: /Run comparison/ }));
    expect(
      screen.getByText(
        "At least one objective weight must be greater than zero.",
      ),
    ).toBeVisible();
    expect(calls).toHaveLength(0);
    await user.type(screen.getByLabelText("Water", { exact: true }), "1");
    await user.click(screen.getByRole("button", { name: /Run comparison/ }));
    await screen.findByTestId("local_first-water");
    expect(calls[0].objective_weights?.water).toBe(1);
  });
  it("disables duplicate submissions during loading and restores usable controls on failure", async () => {
    let reject: (reason: Error) => void = () => {};
    const { calls } = api(
      fixtures.hand,
      () =>
        new Promise((_resolve, fail) => {
          reject = fail;
        }),
    );
    const user = await ready();
    await user.click(screen.getByRole("button", { name: /Run comparison/ }));
    expect(
      screen.getByRole("button", { name: /Running comparison/ }),
    ).toBeDisabled();
    expect(screen.getByLabelText("Workload size")).toBeDisabled();
    expect(
      screen.getByText("Running comparison", { exact: true }),
    ).toBeVisible();
    await user.click(
      screen.getByRole("button", { name: /Running comparison/ }),
    );
    expect(calls).toHaveLength(1);
    await act(async () => reject(new Error("Connection lost")));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Connection lost",
    );
    expect(
      screen.getByRole("button", { name: /Run comparison/ }),
    ).toBeEnabled();
  });
  it.each([422, 429, 500, 503])(
    "shows useful HTTP %s failure and retries the exact failed request",
    async (status) => {
      let attempt = 0;
      const { calls } = api(fixtures.hand, async () =>
        ++attempt === 1
          ? jsonResponse({ error: { message: "Safe service message" } }, status)
          : jsonResponse(fixtures.hand),
      );
      const user = await ready();
      await configure(user);
      await user.click(screen.getByRole("button", { name: /Run comparison/ }));
      expect(await screen.findByRole("alert")).toHaveTextContent(
        "HTTP " + status,
      );
      await user.clear(screen.getByLabelText("Random seed"));
      await user.type(screen.getByLabelText("Random seed"), "99");
      await user.click(
        screen.getByRole("button", { name: "Retry comparison" }),
      );
      await screen.findByTestId("local_first-water");
      expect(calls[0]).toEqual(calls[1]);
    },
  );
  it("recovers an unavailable backend without showing invented controls or numbers", async () => {
    let broken = true;
    vi.stubGlobal(
      "fetch",
      vi.fn(async (path: string) =>
        broken
          ? jsonResponse({ error: { message: "Unavailable" } }, 503)
          : jsonResponse(path.endsWith("health") ? healthResponse : metadata),
      ),
    );
    const user = userEvent.setup();
    render(<App />);
    expect(await screen.findByRole("alert")).toHaveTextContent("Unavailable");
    expect(screen.queryByLabelText("Workload size")).not.toBeInTheDocument();
    broken = false;
    await user.click(screen.getByRole("button", { name: "Retry connection" }));
    await screen.findByLabelText("Workload size");
  });
  it("fails closed on malformed or inconsistent scientific responses", async () => {
    const invalid = structuredClone(fixtures.hand);
    invalid.water_aware.outcomes.pop();
    api(invalid);
    const user = await ready();
    await user.click(screen.getByRole("button", { name: /Run comparison/ }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "incomplete or inconsistent",
    );
    expect(screen.queryByTestId("local_first-water")).not.toBeInTheDocument();
  });
});

describe("scientific presentation and inspection", () => {
  it("treats equal completion counts with different job IDs as nonparity", () => {
    const result = fixtures.different_ids;
    expect(result.baseline.summary.jobs_completed).toBe(
      result.water_aware.summary.jobs_completed,
    );
    expect(result.comparison.service_parity).toBe(false);
    render(<Comparison result={result} />);
    expect(
      screen.getAllByText("Different jobs completed — compare with care")
        .length,
    ).toBeGreaterThan(0);
    expect(screen.queryByText(/% lower modeled water/)).not.toBeInTheDocument();
  });
  it("retains negative changes and zero changes honestly", () => {
    const { unmount } = render(<Comparison result={fixtures.negative} />);
    expect(
      screen.getAllByText("97.06% higher modeled water").length,
    ).toBeGreaterThan(0);
    expect(
      screen
        .getAllByText("97.06% higher modeled water")[0]
        .closest(".interpretation"),
    ).toHaveClass("neutral");
    unmount();
    render(<Comparison result={fixtures.equal} />);
    expect(
      screen.getAllByText("No modeled water difference").length,
    ).toBeGreaterThan(0);
    expect(
      screen
        .getAllByText("No modeled water difference")[0]
        .closest(".interpretation"),
    ).toHaveClass("neutral");
  });
  it("suppresses overall changes for unequal completed IDs and qualifies the matched subset", () => {
    render(<Comparison result={fixtures.unequal} />);
    expect(
      screen.getAllByText("Different jobs completed — compare with care")
        .length,
    ).toBeGreaterThan(0);
    expect(
      screen.queryByText(/50.00% lower modeled water/),
    ).not.toBeInTheDocument();
    expect(
      screen.getAllByText(/Shared completed jobs only · 1 jobs/).length,
    ).toBeGreaterThan(0);
    expect(
      screen.getAllByText(/not an unbiased estimate/).length,
    ).toBeGreaterThan(0);
  });
  it("handles zero denominators and all-rejected empty service", () => {
    const { unmount } = render(<Comparison result={fixtures.zero} />);
    expect(
      screen.getAllByText("Water change percentage unavailable").length,
    ).toBeGreaterThan(0);
    unmount();
    render(<Comparison result={fixtures.rejected} />);
    expect(screen.getByRole("status")).toHaveTextContent("No jobs completed");
    expect(screen.getByRole("status")).toHaveTextContent(
      "not evidence of improved efficiency",
    );
  });
  it("exposes text alternatives to all charts from API totals", async () => {
    render(<Charts result={example} />);
    const user = userEvent.setup();
    await user.click(screen.getByText("View water chart data"));
    expect(
      screen.getByRole("region", { name: "Water chart data" }),
    ).toBeVisible();
    expect(
      within(
        screen.getByRole("region", { name: "Water chart data" }),
      ).getByText(/Total L/),
    ).toBeVisible();
    await user.click(screen.getByText("View workload chart data"));
    await user.click(screen.getByText("View facility allocation data"));
    expect(
      screen.getByRole("region", { name: "Facility allocation data" }),
    ).toBeVisible();
  });
  it("selects an actual region and uses its API capacity/intensity/allocation data", async () => {
    render(<FacilityDiagram result={example} />);
    const user = userEvent.setup();
    const site = example.facilities[3];
    await user.click(
      screen.getByRole("button", { name: new RegExp(site.region_label) }),
    );
    expect(
      screen.getByRole("heading", { name: site.region_label }),
    ).toBeVisible();
    expect(
      screen.getByText("Provenance: synthetic_illustrative.", { exact: false }),
    ).toBeVisible();
    expect(screen.getAllByRole("button", { pressed: true })).toHaveLength(1);
  });
  it("inspects actual candidate data, filters rejections and handles missing previews and empty search", async () => {
    render(<DecisionInspector result={fixtures.hand} />);
    const user = userEvent.setup();
    expect(
      screen.getByRole("region", { name: "Candidate feasibility and scores" }),
    ).toHaveTextContent("1.40");
    expect(
      screen.getByText(fixtures.hand.water_aware.decisions[0].explanation),
    ).toBeVisible();
    await user.selectOptions(
      screen.getByLabelText("Outcome filter"),
      "rejected",
    );
    const rejected = fixtures.hand.jobs.find(
      (job) =>
        job.id.startsWith("rejected") &&
        !fixtures.hand.water_aware.decisions.some(
          (trace) => trace.job_id === job.id,
        ),
    )!;
    await user.click(screen.getByRole("button", { name: rejected.id }));
    expect(screen.getByText(/Detailed trace not included/)).toBeVisible();
    fireEvent.change(screen.getByLabelText("Find job ID"), {
      target: { value: "nonexistent" },
    });
    expect(screen.getByRole("status")).toHaveTextContent("No jobs match");
  });
});

describe("bounded network state and preservation", () => {
  it("keeps the last successful run explicitly labeled after a later failure", async () => {
    let count = 0;
    api(fixtures.hand, async () =>
      ++count === 1
        ? jsonResponse(fixtures.hand)
        : jsonResponse({ error: { message: "Internal failure" } }, 500),
    );
    const user = await ready();
    await configure(user);
    await user.click(screen.getByRole("button", { name: /Run comparison/ }));
    await screen.findByTestId("local_first-water");
    await user.click(screen.getByRole("button", { name: /Run comparison/ }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "previous successful run",
    );
    expect(screen.getByText("Previous successful run")).toBeVisible();
    expect(screen.getByTestId("local_first-water")).toHaveTextContent("1.40");
  });
  it("times out backend bootstrap and offers a manual retry", async () => {
    vi.useFakeTimers();
    vi.stubGlobal(
      "fetch",
      vi.fn(
        (_path: string, options: RequestInit) =>
          new Promise((_resolve, reject) => {
            options.signal?.addEventListener("abort", () =>
              reject(new DOMException("Aborted", "AbortError")),
            );
          }),
      ),
    );
    try {
      render(<App />);
      await act(async () => {
        await vi.advanceTimersByTimeAsync(20_001);
      });
      expect(screen.getByRole("alert")).toHaveTextContent(
        "connection timed out",
      );
      expect(
        screen.getByRole("button", { name: "Retry connection" }),
      ).toBeEnabled();
    } finally {
      vi.useRealTimers();
    }
  });
  it("times out a comparison and re-enables the controls with no automatic retry", async () => {
    const { fetcher, calls } = api();
    const user = await ready();
    fetcher.mockImplementation(async (path: string, options?: RequestInit) => {
      if (path !== "/api/compare") return jsonResponse(metadata);
      calls.push(JSON.parse(options?.body as string) as CompareRequest);
      return new Promise((_resolve, reject) =>
        options?.signal?.addEventListener("abort", () =>
          reject(new DOMException("Aborted", "AbortError")),
        ),
      );
    });
    vi.useFakeTimers();
    try {
      fireEvent.click(screen.getByRole("button", { name: /Run comparison/ }));
      await act(async () => {
        await vi.advanceTimersByTimeAsync(30_001);
      });
      expect(screen.getByRole("alert")).toHaveTextContent(
        "comparison timed out",
      );
      expect(
        screen.getByRole("button", { name: /Run comparison/ }),
      ).toBeEnabled();
      expect(calls).toHaveLength(1);
    } finally {
      vi.useRealTimers();
    }
    void user;
  });
});
