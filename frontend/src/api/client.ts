export interface HealthResponse {
  status: 'ok';
  service: 'aquacompute';
  model_version: 'not_implemented';
  stage: 'foundation';
  simulation_available: false;
}

export async function getHealth(signal: AbortSignal): Promise<HealthResponse> {
  const response = await fetch('/api/health', { signal, headers: { Accept: 'application/json' } });
  if (!response.ok) throw new Error(`Health check failed (HTTP ${response.status}).`);
  const body: unknown = await response.json();
  if (
    typeof body !== 'object' || body === null ||
    !('status' in body) || body.status !== 'ok' ||
    !('service' in body) || body.service !== 'aquacompute' ||
    !('stage' in body) || body.stage !== 'foundation' ||
    !('model_version' in body) || body.model_version !== 'not_implemented' ||
    !('simulation_available' in body) || body.simulation_available !== false
  ) throw new Error('The backend returned an unexpected health response.');
  return body as HealthResponse;
}
