import { useEffect, useState } from 'react';
import { getHealth } from './api/client';

type HealthState = { kind: 'loading' } | { kind: 'ready' } | { kind: 'error'; message: string };

export default function App() {
  const [health, setHealth] = useState<HealthState>({ kind: 'loading' });
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    let active = true;
    let timedOut = false;
    const timer = window.setTimeout(() => { timedOut = true; controller.abort(); }, 10_000);
    setHealth({ kind: 'loading' });
    getHealth(controller.signal)
      .then(() => { if (active) setHealth({ kind: 'ready' }); })
      .catch((error: unknown) => {
        if (active) setHealth({
          kind: 'error',
          message: timedOut ? 'The health check timed out. Please retry.' :
            error instanceof Error ? error.message : 'Could not reach the backend.',
        });
      })
      .finally(() => window.clearTimeout(timer));
    return () => { active = false; window.clearTimeout(timer); controller.abort(); };
  }, [attempt]);

  return (
    <main>
      <header>
        <p className="eyebrow">Water-aware computing · Foundation</p>
        <h1>AquaCompute</h1>
        <p className="intro">Explore the trade-offs behind water-aware workload placement.</p>
      </header>
      <aside className="notice" aria-label="Model limitations">
        Illustrative synthetic data only. Simulated, not measured water consumption.
      </aside>
      <section className="panel" aria-labelledby="simulation-title">
        <span className="badge">Under development</span>
        <h2 id="simulation-title">Not yet simulated</h2>
        <p>The web foundation is in place. Workload generation, scheduling comparisons and result exports will arrive in later stages.</p>
        <p>No water estimates or savings have been calculated.</p>
      </section>
      <section className="panel connection" aria-labelledby="connection-title">
        <div>
          <h2 id="connection-title">Backend connection</h2>
          <p role="status" aria-live="polite">
            {health.kind === 'loading' && 'Checking the backend…'}
            {health.kind === 'ready' && 'Backend healthy · Simulation not implemented'}
            {health.kind === 'error' && health.message}
          </p>
        </div>
        <button disabled={health.kind === 'loading'} onClick={() => setAttempt((value) => value + 1)}>
          {health.kind === 'loading' ? 'Checking…' : 'Check connection'}
        </button>
      </section>
      <footer>
        An educational simulation in development. <a href="https://github.com/vinetum/aquacompute">View source on GitHub</a>
      </footer>
    </main>
  );
}
