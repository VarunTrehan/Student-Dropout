import React from "react";

export function PredictionResult({ result }) {
  if (!result) {
    return (
      <div className="h-full rounded-xl border border-dashed border-slate-700 p-6 text-sm text-slate-400 flex items-center justify-center">
        Predictions will appear here.
      </div>
    );
  }

  const { risk_level, probability, feature_contributions, interventions } = result;

  const riskColors = {
    LOW: "bg-emerald-500/20 text-emerald-300 border-emerald-500/60",
    MEDIUM: "bg-amber-500/20 text-amber-300 border-amber-500/60",
    HIGH: "bg-rose-600/25 text-rose-300 border-rose-500/70"
  };

  return (
    <div className="space-y-4 rounded-xl bg-slate-800/60 p-6 shadow-lg">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-xs uppercase tracking-wide text-slate-400">Predicted risk level</p>
          <p
            className={`mt-1 inline-flex items-center rounded-full border px-3 py-1 text-sm font-semibold ${
              riskColors[risk_level] || ""
            }`}
          >
            {risk_level} ({(probability * 100).toFixed(1)}%)
          </p>
        </div>
      </div>

      <div>
        <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-400">
          Feature contributions
        </p>
        <div className="space-y-2">
          {feature_contributions
            .slice()
            .sort((a, b) => b.contribution - a.contribution)
            .map((fc) => (
              <div key={fc.feature}>
                <div className="flex justify-between text-xs text-slate-300">
                  <span>{fc.feature}</span>
                  <span>{(fc.contribution * 100).toFixed(1)}%</span>
                </div>
                <div className="mt-1 h-1.5 w-full overflow-hidden rounded-full bg-slate-700">
                  <div
                    className="h-full rounded-full bg-emerald-500"
                    style={{ width: `${Math.min(fc.contribution * 100, 100)}%` }}
                  />
                </div>
              </div>
            ))}
        </div>
      </div>

      <div>
        <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-400">
          Suggested interventions
        </p>
        <ul className="space-y-1 text-sm text-slate-200">
          {interventions.suggestions.map((s) => (
            <li key={s} className="flex gap-2">
              <span className="mt-1 h-1 w-1 flex-shrink-0 rounded-full bg-emerald-400" />
              <span>{s}</span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

