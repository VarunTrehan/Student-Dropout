import React, { useState } from "react";

export function AdminUpload({ onUpload, loading }) {
  const [file, setFile] = useState(null);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!file) return;
    onUpload(file);
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="flex flex-col gap-3 rounded-xl bg-slate-800/60 p-4 text-sm shadow-lg"
    >
      <div className="flex items-center justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">
            Adaptive learning
          </p>
          <p className="text-xs text-slate-300">
            Upload a CSV of new student records to continue training the model.
          </p>
        </div>
      </div>
      <input
        type="file"
        accept=".csv"
        onChange={(e) => setFile(e.target.files?.[0] ?? null)}
        className="text-xs text-slate-200 file:mr-3 file:rounded-md file:border-0 file:bg-emerald-500 file:px-3 file:py-1.5 file:text-xs file:font-semibold file:text-slate-900 hover:file:bg-emerald-400"
      />
      <button
        type="submit"
        disabled={loading || !file}
        className="inline-flex w-fit items-center rounded-md bg-slate-700 px-3 py-1.5 text-xs font-semibold text-slate-100 hover:bg-slate-600 disabled:cursor-not-allowed disabled:bg-slate-900"
      >
        {loading ? "Training..." : "Upload & Retrain"}
      </button>
    </form>
  );
}

