import { useEffect, useRef, useState } from "react";
import { compare, getHealth, getMetadata } from "./api/client";
import type { CompareRequest, CompareResponse, Metadata } from "./api/types";
import { defaults, sameConfiguration, validateDraft } from "./configuration";
import type { Draft } from "./configuration";
import { POLICY_LABELS, POLICY_DESCRIPTIONS, integer } from "./presentation";
import Navigation from "./components/Navigation";
import RunOverview from "./components/RunOverview";
import Icon from "./components/Icon";
import Controls from "./components/Controls";
import Comparison from "./components/Comparison";
import Charts from "./components/Charts";
import FacilityDiagram from "./components/FacilityDiagram";
import DecisionInspector from "./components/DecisionInspector";
import Methodology from "./components/Methodology";
import ExportButtons from "./components/ExportButtons";

type Connection =
  | { kind: "loading" }
  | { kind: "ready"; metadata: Metadata }
  | { kind: "error"; message: string };
const message = (error: unknown) =>
  error instanceof Error
    ? error.message
    : "Could not reach the backend. Check your connection and retry.";

export default function App() {
  const [connection, setConnection] = useState<Connection>({ kind: "loading" });
  const [attempt, setAttempt] = useState(0);
  const [draft, setDraft] = useState<Draft>();
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [result, setResult] = useState<CompareResponse>();
  const [selectedJob, setSelectedJob] = useState<string>();
  const results = useRef<HTMLDivElement>(null);
  const [busy, setBusy] = useState(false);
  const [failure, setFailure] = useState("");
  const [announcement, setAnnouncement] = useState("");
  const failedRequest = useRef<CompareRequest | undefined>(undefined);
  const flight = useRef<AbortController | undefined>(undefined);
  const mounted = useRef(false);

  useEffect(() => {
    mounted.current = true;
    return () => {
      mounted.current = false;
      flight.current?.abort();
    };
  }, []);
  useEffect(() => {
    const controller = new AbortController();
    let active = true;
    let timedOut = false;
    const timer = window.setTimeout(() => {
      timedOut = true;
      controller.abort();
    }, 20_000);
    Promise.all([getHealth(controller.signal), getMetadata(controller.signal)])
      .then(([, metadata]) => {
        if (active) {
          setConnection({ kind: "ready", metadata });
          setDraft(defaults(metadata));
        }
      })
      .catch((error: unknown) => {
        if (active)
          setConnection({
            kind: "error",
            message: timedOut
              ? "The backend connection timed out. The service may be waking up; please retry."
              : message(error),
          });
      })
      .finally(() => window.clearTimeout(timer));
    return () => {
      active = false;
      controller.abort();
      window.clearTimeout(timer);
    };
    // oxlint-disable-next-line react/exhaustive-effect-dependencies -- The retry counter deliberately restarts bootstrap.
  }, [attempt]);

  async function run(request: CompareRequest) {
    if (flight.current) return;
    const controller = new AbortController();
    flight.current = controller;
    let timedOut = false;
    const timer = window.setTimeout(() => {
      timedOut = true;
      controller.abort();
    }, 30_000);
    setBusy(true);
    setFailure("");
    setAnnouncement("Running the selected policies on one shared workload.");
    try {
      const response = await compare(request, controller.signal);
      if (mounted.current) {
        setSelectedJob(response.jobs[0]?.id);
        setResult(response);
        failedRequest.current = undefined;
        setAnnouncement(
          "Comparison complete. Results for " +
            integer(response.job_count) +
            " jobs and seed " +
            response.seed +
            " are ready.",
        );
      }
    } catch (error: unknown) {
      if (mounted.current) {
        failedRequest.current = request;
        setFailure(
          timedOut
            ? "The comparison timed out. Try fewer jobs, or wait a moment and retry. The server may still be finishing this request."
            : message(error),
        );
        setAnnouncement(
          "Comparison failed. Any results below are from the previous successful run.",
        );
      }
    } finally {
      window.clearTimeout(timer);
      flight.current = undefined;
      if (mounted.current) setBusy(false);
    }
  }
  // Keep the completed run (or failure) in view after the sidebar submits.
  useEffect(() => {
    if (busy || (!result && !failure)) return;
    const active = document.activeElement;
    if (
      active &&
      active !== document.body &&
      !active.matches(".run-button, .error-box button")
    )
      return;
    document
      .getElementById("experiment")
      ?.scrollTo?.({ top: 0, behavior: "instant" });
    results.current?.scrollIntoView?.({ block: "start", behavior: "instant" });
    results.current?.focus({ preventScroll: true });
  }, [busy, result, failure]);

  function submit() {
    if (!draft || connection.kind !== "ready") return;
    const checked = validateDraft(draft, connection.metadata);
    setErrors(checked.errors);
    if (checked.request) void run(checked.request);
    else
      window.setTimeout(
        () =>
          (
            document.querySelector<HTMLElement>('[aria-invalid="true"]') ??
            document.querySelector<HTMLElement>('[role="alert"]')
          )?.focus(),
        0,
      );
  }
  function reset() {
    if (busy || connection.kind !== "ready") return;
    setDraft(defaults(connection.metadata));
    setErrors({});
    setResult(undefined);
    setFailure("");
    failedRequest.current = undefined;
    setAnnouncement("Settings reset. No simulation has run.");
  }
  const metadata =
    connection.kind === "ready" ? connection.metadata : undefined;
  const checkedDraft =
    draft && metadata ? validateDraft(draft, metadata).request : undefined;
  const dirty =
    !!result &&
    (!checkedDraft || !sameConfiguration(checkedDraft, result.parameters));
  return (
    <>
      <a className="skip-link" href="#experiment">
        Skip to experiment
      </a>
      <Navigation hasRun={!!result} />
      <main id="main" className="workspace">
        {metadata && draft ? (
          <Controls
            metadata={metadata}
            draft={draft}
            busy={busy}
            errors={errors}
            onChange={(value) => {
              setDraft(value);
              setErrors({});
            }}
            onRun={submit}
            onReset={reset}
          />
        ) : (
          <aside className="configuration" id="experiment">
            <h2>Configure scenario</h2>
            <p>
              {connection.kind === "loading"
                ? "Loading supported presets and limits from the backend…"
                : "Connect to load the supported experiment settings."}
            </p>
            {connection.kind === "error" && (
              <div className="error-box" role="alert">
                <p>{connection.message}</p>
                <button
                  className="button primary"
                  onClick={() => {
                    setConnection({ kind: "loading" });
                    setAttempt(attempt + 1);
                  }}
                >
                  Retry connection
                </button>
              </div>
            )}
          </aside>
        )}
        <div className="content">
          <div
            className="results"
            id="results"
            aria-busy={busy}
            ref={results}
            tabIndex={-1}
            role="region"
            aria-label="Simulation comparison"
          >
            <div className="small">
              Synthetic estimates{" "}
              {result && <> &nbsp; / &nbsp; Model {result.model_version}</>}
            </div>
            <div className="line title">
              <h1>Policy comparison</h1>
              <ExportButtons result={result} busy={busy} />
            </div>
            <p className="sr-only" role="status" aria-live="polite">
              {announcement}
            </p>
            {busy && (
              <div className="loading-notice" role="status">
                <span className="spinner" aria-hidden="true" />
                <div>
                  <strong>Running comparison</strong>
                  <p>
                    Generating one workload and evaluating independent policy
                    states. No progress percentage is estimated.
                  </p>
                </div>
              </div>
            )}
            {failure && (
              <div className="error-box" role="alert">
                <strong>Comparison could not be completed</strong>
                <p>{failure}</p>
                {result && (
                  <p>Results below remain from the previous successful run.</p>
                )}
                <button
                  className="button quiet"
                  disabled={busy}
                  onClick={() => {
                    if (failedRequest.current) void run(failedRequest.current);
                  }}
                >
                  Retry comparison
                </button>
              </div>
            )}
            {result ? (
              <>
                <div className="run-caption">
                  <span className="tag">
                    {metadata?.scenarios.find((s) => s.id === result.scenario)
                      ?.label ?? result.scenario}{" "}
                    · {integer(result.job_count)} jobs · Seed{" "}
                    <span className="mono">{result.seed}</span>
                  </span>
                  <span className={failure || busy ? "previous" : "estimate"}>
                    {failure || busy
                      ? "Previous successful run"
                      : "Modeled estimates"}
                  </span>
                  <a href="#experiment" className="mobile edit">
                    <Icon name="edit" /> Edit
                  </a>
                </div>
                {dirty && (
                  <p className="draft-notice">
                    Settings have changed. Results and downloads still describe
                    the run shown above. Run again to apply your settings.
                  </p>
                )}
                <RunOverview
                  result={result}
                  job={selectedJob}
                  onSelect={setSelectedJob}
                />
                <Comparison result={result} />
                <Charts result={result} />
                <FacilityDiagram
                  result={result}
                  key={"facility-" + result.experiment_hash}
                />
                <DecisionInspector
                  selectedJob={selectedJob}
                  onSelect={setSelectedJob}
                  result={result}
                  key={"decisions-" + result.experiment_hash}
                />
                <details className="panel provenance">
                  <summary>Reproducibility and run provenance</summary>
                  <dl>
                    <dt>Input scenario SHA-256</dt>
                    <dd className="mono">{result.scenario_hash}</dd>
                    <dt>Experiment SHA-256</dt>
                    <dd className="mono">{result.experiment_hash}</dd>
                    <dt>Versions</dt>
                    <dd>
                      Schema {result.schema_version} · model{" "}
                      {result.model_version} · {result.scenario_version} ·{" "}
                      {result.policy_version}
                    </dd>
                  </dl>
                  <p className="field-note">
                    JSON contains the exact request parameters, full input/job
                    outcomes, assumptions and sampled decision traces. CSV
                    contains full-precision job/policy rows. Wall-clock timing
                    is excluded from scientific identity. Downloads always use
                    this completed run.
                  </p>
                </details>
              </>
            ) : (
              <section
                className="empty-workspace panel"
                aria-labelledby="empty-title"
              >
                <h2 id="empty-title">Where should each AI workload run?</h2>
                <p>
                  Run the same synthetic workload under different scheduling
                  policies. Compare completed jobs, water, electricity, carbon,
                  cost and latency.
                </p>
                <dl className="preview-policies">
                  {metadata?.algorithms
                    .filter((policy) => policy.required || draft?.multi)
                    .map(({ id }) => (
                      <div key={id} className={id}>
                        <dt className="pol">
                          <span className="policy-dot" />
                          {POLICY_LABELS[id]}
                        </dt>
                        <dd>{POLICY_DESCRIPTIONS[id]}</dd>
                      </div>
                    ))}
                </dl>
                <p className="field-note">
                  No simulation has run. No water estimates or savings have been
                  calculated.
                </p>
                <a href="#methodology">
                  Review model assumptions <Icon name="down" />
                </a>
              </section>
            )}
          </div>
          <aside className="synthetic-notice" aria-label="Model limitations">
            <span className="notice-icon" aria-hidden="true">
              i
            </span>
            <p>
              <strong>Synthetic scenario.</strong> Illustrative facility data.
              Simulated, not measured water consumption. Not measured water
              savings.
            </p>
            <a href="#methodology">
              Understand the model <span aria-hidden="true">→</span>
            </a>
          </aside>
          <div className="experiment-header">
            <p className={"connection-state " + connection.kind} role="status">
              <span className="status-dot" />
              {connection.kind === "ready"
                ? "Backend connected"
                : connection.kind === "loading"
                  ? "Connecting to backend…"
                  : "Backend unavailable"}
            </p>
          </div>

          <Methodology metadata={metadata} result={result} />
          <footer>
            <a className="mobile-link" href="#methodology">
              Methodology
            </a>
            <a href="#experiment">Back to experiment</a>
            <p>
              A reproducible educational simulation. Every result begins with an
              assumption.
            </p>
            <a href="https://github.com/vinetum/aquacompute-public">
              View repository →
            </a>
          </footer>
        </div>
      </main>
    </>
  );
}
