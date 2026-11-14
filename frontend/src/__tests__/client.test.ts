import { describe, expect, it, vi } from "vitest";
import { compare, getHealth, getMetadata } from "../api/client";
import { assertConsistent, validComparison } from "../api/validate";
import { defaults, sameConfiguration, validateDraft } from "../configuration";
import { number } from "../presentation";
import { fixtures, healthResponse, jsonResponse, metadata } from "./fixtures";

const signal = () => new AbortController().signal;
describe("generated-contract client and validation", () => {
  it("rejects a parity flag based only on equal counts and inconsistent shared IDs", () => {
    const result = structuredClone(fixtures.different_ids);
    result.comparison.service_parity = true;
    expect(() => assertConsistent(result)).toThrow("completed-job comparison");
    result.comparison.service_parity = false;
    result.comparison.shared_job_ids = ["unrelated-job"];
    expect(() => assertConsistent(result)).toThrow("completed-job comparison");
  });
  it("validates the health/metadata and all captured scientific response shapes against OpenAPI", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async (path: string) =>
        jsonResponse(path.endsWith("health") ? healthResponse : metadata),
      ),
    );
    expect(await getHealth(signal())).toEqual(healthResponse);
    expect(await getMetadata(signal())).toEqual(metadata);
    Object.values(fixtures).forEach((value) => {
      expect(validComparison(value)).toBe(true);
      expect(() => assertConsistent(value)).not.toThrow();
    });
  });
  it.each([
    null,
    {},
    { synthetic: false },
    { ...fixtures.hand, baseline: { summary: {} } },
  ])("rejects malformed payloads", async (data) => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => jsonResponse(data)),
    );
    await expect(compare(fixtures.hand.parameters, signal())).rejects.toThrow(
      "API contract",
    );
  });
  it("rejects false parity even when the two counts can be equal and refuses nonparity headline values", () => {
    const bad = structuredClone(fixtures.unequal);
    bad.comparison.service_parity = true;
    expect(() => assertConsistent(bad)).toThrow("completed-job comparison");
    bad.comparison.service_parity = false;
    bad.comparison.headline_total_water_change_pct = 50;
    expect(() => assertConsistent(bad)).toThrow("completed-job comparison");
  });
  it("does not display HTML errors or malformed success text", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(
        async () =>
          new Response("<html>private proxy output</html>", { status: 502 }),
      ),
    );
    await expect(getHealth(signal())).rejects.toThrow("HTTP 502");
    vi.stubGlobal(
      "fetch",
      vi.fn(
        async () =>
          new Response("oops", { headers: { "Content-Type": "text/html" } }),
      ),
    );
    await expect(getMetadata(signal())).rejects.toThrow(
      "unexpected response format",
    );
    vi.stubGlobal(
      "fetch",
      vi.fn(
        async () =>
          new Response("{", {
            headers: { "Content-Type": "application/json" },
          }),
      ),
    );
    await expect(getMetadata(signal())).rejects.toThrow("unreadable JSON");
  });
  it("aborts the request using the supplied signal instead of automatically retrying", async () => {
    const controller = new AbortController();
    controller.abort();
    const fetcher = vi.fn(async (_path: string, options?: RequestInit) => {
      if (options?.signal?.aborted)
        throw new DOMException("Aborted", "AbortError");
      return jsonResponse(healthResponse);
    });
    vi.stubGlobal("fetch", fetcher);
    await expect(getHealth(controller.signal)).rejects.toThrow("Aborted");
    expect(fetcher).toHaveBeenCalledOnce();
  });
  it("reads lowered limits from metadata, validates finite weights and compares configuration independent of key order", () => {
    const lower = structuredClone(metadata);
    lower.defaults.job_count = 50;
    lower.limits.job_count_max = 50;
    const draft = defaults(lower);
    expect(validateDraft(draft, lower).request?.job_count).toBe(50);
    expect(
      validateDraft({ ...draft, jobs: "51" }, lower).errors.jobs,
    ).toBeTruthy();
    expect(
      validateDraft(
        {
          ...draft,
          multi: true,
          weights: { water: "Infinity", carbon: "0", cost: "0", latency: "0" },
        },
        lower,
      ).errors.water,
    ).toBeTruthy();
    const a = fixtures.hand.parameters;
    const b = {
      ...a,
      objective_weights: a.objective_weights
        ? {
            latency: a.objective_weights.latency,
            cost: a.objective_weights.cost,
            carbon: a.objective_weights.carbon,
            water: a.objective_weights.water,
          }
        : null,
    };
    expect(sameConfiguration(a, b)).toBe(true);
  });
  it("does not round a small nonzero result to zero or show undefined values as zero", () => {
    expect(number(0)).toBe("0.00");
    expect(number(0.0001)).toBe("<0.01");
    expect(number(null)).toBe("N/A");
    expect(number(-99)).toBe("-99.00");
  });
});
