import { useEffect, useRef, useState } from "react";
import { compare, getHealth, getMetadata } from "./api/client";
import type { CompareRequest, CompareResponse, Metadata } from "./api/types";
import { defaults, sameConfiguration, validateDraft } from "./configuration";
import type { Draft } from "./configuration";
import { integer } from "./presentation";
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
      <a className="skip-link" href="#main">
        Skip to experiment
      </a>
      <header className="topbar">
        <a className="brand" href="#main" aria-label="AquaCompute home">
          <svg viewBox="0 0 32 32" fill="none" aria-hidden="true">
            <path
              d="M16 3 6 19a11 11 0 0 0 20 0L16 3Z"
              stroke="currentColor"
              strokeWidth="1.8"
            />
            <path
              d="M8 20h16M11 15h10M12 25h8"
              stroke="currentColor"
              strokeWidth="1.8"
            />
          </svg>
          <span>
            Aqua<span className="brand-light">Compute</span>
          </span>
          <span className="brand-divider" />
          <span className="lab-label">Scheduling lab</span>
        </a>
        <nav aria-label="Main navigation">
          <a href="#methodology">Methodology</a>
          <a href="https://github.com/vinetum/aquacompute-public">Source →</a>
        </nav>
      </header>
      <main id="main">
        <div className="hero">
          <div>
            <p className="eyebrow">
              <span className="tiny-square" />
              Environmental computing / interactive research tool
            </p>
            <h1>
              Where compute runs
              <br />
              <span>changes its footprint.</span>
            </h1>
            <p className="intro">
              Explore water-aware scheduling in a synthetic data-center network.
              <br className="desktop-break" /> Compare placement policies,
              examine service trade-offs, and trace each decision.
            </p>
          </div>
          <div className="hero-note">
            <span className="eyebrow">Research question</span>
            <p>
              Smarter computing,
              <br />
              less water?
              <br />
              <strong>Test the trade-offs.</strong>
            </p>
            <span className="version">MODEL v1 / SYNTHETIC</span>
          </div>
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
          <h2>Experiment workspace</h2>
          <p className={"connection-state " + connection.kind} role="status">
            <span className="status-dot" />
            {connection.kind === "ready"
              ? "Backend connected"
              : connection.kind === "loading"
                ? "Connecting to backend…"
                : "Backend unavailable"}
          </p>
        </div>
        <div className="workspace">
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
            <aside className="panel configuration">
              <span className="step">01</span>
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
          <div className="results" id="results" aria-busy={busy}>
            <div className="results-heading">
              <div className="section-top">
                <span className="step">02</span>
                <h2>Compare policies</h2>
              </div>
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
                  <span>
                    {metadata?.scenarios.find((s) => s.id === result.scenario)
                      ?.label ?? result.scenario}{" "}
                    · {integer(result.job_count)} jobs · Seed{" "}
                    <span className="mono">{result.seed}</span>
                  </span>
                  <span className="tag">
                    {failure || busy
                      ? "Previous successful run"
                      : "Computed result"}
                  </span>
                </div>
                {dirty && (
                  <p className="draft-notice">
                    Settings have changed. Results and downloads still describe
                    the run shown above. Run again to apply your settings.
                  </p>
                )}
                <Comparison result={result} />
                <Charts result={result} />
                <FacilityDiagram
                  result={result}
                  key={"facility-" + result.experiment_hash}
                />
                <DecisionInspector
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
                className="empty-workspace"
                aria-labelledby="empty-title"
              >
                <div className="empty-graphic" aria-hidden="true">
                  <span className="empty-node">A</span>
                  <span className="empty-line" />
                  <span className="empty-node accent">B</span>
                  <span className="empty-line" />
                  <span className="empty-node">C</span>
                </div>
                <p className="eyebrow">Configure → Compare → Investigate</p>
                <h3 id="empty-title">An experiment, not an assumption.</h3>
                <p>
                  Can a different placement policy reduce modeled water
                  consumption while serving the same jobs? Run a comparison to
                  find out.
                </p>
                <div className="empty-guidance">
                  <span>
                    01 <strong>Choose your inputs</strong>
                  </span>
                  <span>
                    02 <strong>Examine the trade-offs</strong>
                  </span>
                  <span>
                    03 <strong>Trace a decision</strong>
                  </span>
                </div>
                <p className="field-note">
                  No simulation has run. No water estimates or savings have been
                  calculated.
                </p>
                <a href="#methodology">How the model works →</a>
              </section>
            )}
          </div>
        </div>
        <Methodology metadata={metadata} result={result} />
        <footer>
          <span className="brand-small">AquaCompute</span>
          <p>
            A reproducible educational simulation. Every result begins with an
            assumption.
          </p>
          <a href="https://github.com/vinetum/aquacompute-public">View repository →</a>
        </footer>
      </main>
    </>
  );
}
