import type { components } from './schema';

export type HealthResponse = components['schemas']['HealthResponse'];

export async function getHealth(signal: AbortSignal): Promise<HealthResponse> {
  const response = await fetch('/api/health', { signal, headers: { Accept: 'application/json' } });
  if (!response.ok) throw new Error(`Health check failed (HTTP ${response.status}).`);
  const body: unknown = await response.json();
  if (
    typeof body !== 'object' || body === null ||
    !('status' in body) || body.status !== 'ok' ||
    !('service' in body) || body.service !== 'aquacompute' ||
    !('stage' in body) || body.stage !== 'api' ||
    !('model_version' in body) || body.model_version !== 'v1' ||
    !('simulation_available' in body) || body.simulation_available !== true
  ) throw new Error('The backend returned an unexpected health response.');
  return body as HealthResponse;
}
