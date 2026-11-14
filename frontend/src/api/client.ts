import type { ValidateFunction } from "ajv";
import type {
  CompareRequest,
  CompareResponse,
  Health,
  Metadata,
} from "./types";
import {
  assertConsistent,
  validComparison,
  validHealth,
  validMetadata,
} from "./validate";

export class ApiError extends Error {
  constructor(
    message: string,
    public readonly status?: number,
  ) {
    super(message);
  }
}

async function request<T>(
  path: string,
  validate: ValidateFunction<T>,
  signal: AbortSignal,
  body?: CompareRequest,
): Promise<T> {
  const response = await fetch("/api/" + path, {
    signal,
    method: body ? "POST" : "GET",
    headers: {
      Accept: "application/json",
      ...(body ? { "Content-Type": "application/json" } : {}),
    },
    ...(body ? { body: JSON.stringify(body) } : {}),
  });
  if (!response.ok) {
    let message = "The request could not be completed.";
    try {
      const data = (await response.json()) as { error?: { message?: unknown } };
      if (typeof data.error?.message === "string")
        message = data.error.message.slice(0, 300);
    } catch {
      /* A proxy can return HTML; never expose that body. */
    }
    const guidance =
      response.status === 429
        ? " Another comparison is active. Wait a moment, then retry."
        : response.status === 503
          ? " Try fewer jobs or fewer decision previews."
          : "";
    throw new ApiError(
      message + guidance + " (HTTP " + response.status + ")",
      response.status,
    );
  }
  if (!response.headers.get("content-type")?.includes("application/json")) {
    throw new ApiError(
      "The backend returned an unexpected response format. Please retry.",
    );
  }
  let data: unknown;
  try {
    data = await response.json();
  } catch {
    throw new ApiError("The backend returned unreadable JSON. Please retry.");
  }
  if (!validate(data))
    throw new ApiError(
      "The backend response does not match the API contract. Please retry.",
    );
  return data;
}

export const getHealth = (signal: AbortSignal): Promise<Health> =>
  request("health", validHealth, signal);
export const getMetadata = (signal: AbortSignal): Promise<Metadata> =>
  request("metadata", validMetadata, signal);
export async function compare(
  body: CompareRequest,
  signal: AbortSignal,
): Promise<CompareResponse> {
  const result = await request("compare", validComparison, signal, body);
  assertConsistent(result);
  return result;
}
