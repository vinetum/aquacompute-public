import { useState } from "react";
import type { CompareResponse } from "../api/types";
import Icon from "./Icon";
import { download } from "../export";

export default function ExportButtons({
  result,
  busy,
}: {
  result?: CompareResponse;
  busy: boolean;
}) {
  const [error, setError] = useState("");
  function save(format: "json" | "csv") {
    if (!result) return;
    try {
      download(result, format);
      setError("");
    } catch {
      setError(
        "Download failed. Please retry, or check browser download permissions.",
      );
    }
  }
  return (
    <div className="exports" role="group" aria-label="Export displayed run">
      <Icon name="download" />
      <button
        className="export-action"
        disabled={!result || busy}
        onClick={() => save("json")}
        title="Full-precision response, inputs, provenance and decision previews"
      >
        JSON
      </button>
      <button
        className="export-action"
        disabled={!result || busy}
        onClick={() => save("csv")}
        title="One full-precision outcome row per job and policy"
      >
        CSV
      </button>
      {error && (
        <p className="field-error" role="alert">
          {error}
        </p>
      )}
    </div>
  );
}
