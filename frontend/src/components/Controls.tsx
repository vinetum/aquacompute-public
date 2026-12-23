import Icon from "./Icon";
import type { FormEvent } from "react";
import type { Metadata } from "../api/types";
import type { Draft } from "../configuration";
import { WEIGHT_KEYS } from "../configuration";
import { POLICY_LABELS } from "../presentation";

type Props = {
  metadata: Metadata;
  draft: Draft;
  busy: boolean;
  errors: Record<string, string>;
  onChange: (draft: Draft) => void;
  onRun: () => void;
  onReset: () => void;
};
export default function Controls({
  metadata,
  draft,
  busy,
  errors,
  onChange,
  onRun,
  onReset,
}: Props) {
  const limits = metadata.limits;
  const change = (key: keyof Draft, value: string | boolean) =>
    onChange({ ...draft, [key]: value });
  function submit(event: FormEvent) {
    event.preventDefault();
    onRun();
  }
  const issue = (key: string) =>
    errors[key] ? (
      <p className="field-error" id={key + "-error"}>
        {errors[key]}
      </p>
    ) : null;
  return (
    <aside
      id="experiment"
      className="configuration"
      aria-labelledby="configuration-title"
    >
      <form onSubmit={submit} noValidate>
        <p className="mobile mission">
          Simulate AI workload scheduling across synthetic data centers.
        </p>
        <div className="line">
          <h2 id="configuration-title">Experiment</h2>
          <button
            type="button"
            className="icon-button"
            aria-label="Reset to defaults"
            title="Reset to defaults"
            disabled={busy}
            onClick={onReset}
          >
            <Icon name="reset" />
          </button>
        </div>
        <fieldset disabled={busy} className="form-fields">
          <legend className="sr-only">Scenario parameters</legend>
          <label htmlFor="scenario">Synthetic preset</label>
          <select
            id="scenario"
            value={draft.scenario}
            onChange={(e) => change("scenario", e.target.value)}
            aria-describedby="scenario-note"
          >
            {metadata.scenarios.map((s) => (
              <option key={s.id} value={s.id}>
                {s.label}
              </option>
            ))}
          </select>
          <p id="scenario-note" className="field-note">
            {
              metadata.scenarios.find((s) => s.id === draft.scenario)
                ?.assumption
            }
          </p>
          {issue("scenario")}
          <div className="basic-grid">
            <div>
              <label htmlFor="jobs">Workload size</label>
              <input
                id="jobs"
                type="number"
                min={limits.job_count_min}
                max={limits.job_count_max}
                step="1"
                value={draft.jobs}
                onChange={(e) => change("jobs", e.target.value)}
                aria-invalid={!!errors.jobs}
                aria-describedby={
                  errors.jobs ? "jobs-error" : "jobs-range-note"
                }
              />
              <input
                type="range"
                aria-label="Workload size slider"
                min={limits.job_count_min}
                max={limits.job_count_max}
                step="1"
                value={Math.min(
                  limits.job_count_max,
                  Math.max(
                    limits.job_count_min,
                    Number(draft.jobs) || limits.job_count_min,
                  ),
                )}
                onChange={(e) => change("jobs", e.target.value)}
              />
              <div id="jobs-range-note" className="range-labels">
                <span>{limits.job_count_min} jobs</span>
                <span>{limits.job_count_max.toLocaleString("en-US")} jobs</span>
              </div>
              {issue("jobs")}
            </div>
            <div>
              <label htmlFor="seed">Random seed</label>
              <input
                id="seed"
                type="text"
                inputMode="numeric"
                value={draft.seed}
                onChange={(e) => change("seed", e.target.value)}
                aria-invalid={!!errors.seed}
                aria-describedby={errors.seed ? "seed-error" : "seed-note"}
              />
              <p className="sr-only" id="seed-note">
                Same seed and settings reproduce the same experiment.
              </p>
              {issue("seed")}
            </div>
          </div>
          <fieldset className="policy-options">
            <legend>Scheduling policies</legend>
            {metadata.algorithms.map((algorithm) => (
              <label
                className={"policy-option " + algorithm.id}
                key={algorithm.id}
                title={algorithm.objective}
              >
                <input
                  type="checkbox"
                  checked={algorithm.required || draft.multi}
                  disabled={algorithm.required}
                  onChange={(e) => change("multi", e.target.checked)}
                />
                <span>
                  <span className="sr-only">Scheduling policy: </span>
                  <strong>{POLICY_LABELS[algorithm.id]}</strong>
                  <small className="sr-only">
                    {algorithm.required
                      ? "Required comparison"
                      : "Include weighted heuristic"}
                  </small>
                </span>
                <span className="policy-dot" aria-hidden="true" />
              </label>
            ))}
          </fieldset>
          {draft.multi && (
            <fieldset className="weights" aria-describedby="weight-note">
              <legend>Objective weights</legend>
              <p className="sr-only" id="weight-note">
                Relative preferences, normalized by the server. These are
                subjective, dimensionless weights.
              </p>
              <div className="weight-grid">
                {WEIGHT_KEYS.map((key) => (
                  <div key={key}>
                    <label htmlFor={"weight-" + key}>
                      {key[0].toUpperCase() + key.slice(1)}
                    </label>
                    <input
                      id={"weight-" + key}
                      type="number"
                      min="0"
                      step="any"
                      value={draft.weights[key]}
                      aria-invalid={!!errors[key]}
                      aria-describedby={
                        errors[key] ? key + "-error" : undefined
                      }
                      onChange={(e) =>
                        onChange({
                          ...draft,
                          weights: { ...draft.weights, [key]: e.target.value },
                        })
                      }
                    />
                    {issue(key)}
                  </div>
                ))}
              </div>
              {issue("weights")}
            </fieldset>
          )}
          <label htmlFor="decisionLimit">Detailed decision previews</label>
          <input
            id="decisionLimit"
            type="number"
            min={limits.decision_limit_min}
            max={limits.decision_limit_max}
            step="1"
            value={draft.decisionLimit}
            onChange={(e) => change("decisionLimit", e.target.value)}
            aria-invalid={!!errors.decisionLimit}
            aria-describedby={
              errors.decisionLimit ? "decisionLimit-error" : "preview-note"
            }
          />
          <p className="sr-only" id="preview-note">
            First N jobs, up to {limits.decision_limit_max} per policy. All
            outcomes are retained.
          </p>
          {issue("decisionLimit")}
          <div className="submit-area">
            {Object.keys(errors).length > 0 && (
              <p tabIndex={-1} role="alert" className="field-error">
                Check the highlighted settings before running.
              </p>
            )}
            <button className="button primary run-button" type="submit">
              {busy ? "Running comparison…" : "Run comparison"}
              <Icon name="arrow" size={20} />
            </button>
          </div>
        </fieldset>
      </form>
      <p className="config-foot">
        Each policy starts with the same jobs and its own facility capacity.
      </p>
      <details className="config-help">
        <summary>Settings and assumptions</summary>
        <p>
          Same seed and settings reproduce the same experiment. Objective
          weights express relative preferences and are normalized by the server.
        </p>
        <p>
          Decision previews cover the first arrivals, up to{" "}
          {limits.decision_limit_max} per policy. All outcomes are retained.
        </p>
        Online greedy heuristics · no queue
        <br />
        No global optimality or guaranteed reduction.
      </details>
    </aside>
  );
}
