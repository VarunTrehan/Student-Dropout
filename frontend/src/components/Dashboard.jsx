import React from "react";
import {
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
  Tooltip,
  Legend,
  BarChart,
  XAxis,
  YAxis,
  CartesianGrid,
  Bar
} from "recharts";

const COLORS = ["#22c55e", "#facc15", "#fb7185"];

export function Dashboard({ history }) {
  if (!history || history.length === 0) {
    return (
      <div className="rounded-xl border border-dashed border-slate-700 p-6 text-sm text-slate-400">
        Risk distribution and recent predictions will appear here as you use the model.
      </div>
    );
  }

  const counts = history.reduce(
    (acc, h) => {
      acc[h.risk_level] = (acc[h.risk_level] || 0) + 1;
      return acc;
    },
    { LOW: 0, MEDIUM: 0, HIGH: 0 }
  );

  const pieData = [
    { name: "LOW", value: counts.LOW },
    { name: "MEDIUM", value: counts.MEDIUM },
    { name: "HIGH", value: counts.HIGH }
  ];

  const recent = history.slice(-10).map((h, idx) => ({
    index: history.length - history.slice(-10).length + idx + 1,
    risk_level: h.risk_level,
    probability: Math.round(h.probability * 100)
  }));

  return (
    <div className="grid gap-6 md:grid-cols-2">
      <div className="rounded-xl bg-slate-800/60 p-4">
        <h3 className="mb-3 text-sm font-semibold text-slate-200">Risk distribution</h3>
        <div className="h-64">
          <ResponsiveContainer>
            <PieChart>
              <Pie
                data={pieData}
                dataKey="value"
                nameKey="name"
                cx="50%"
                cy="50%"
                outerRadius={80}
                label
              >
                {pieData.map((entry, index) => (
                  <Cell key={entry.name} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{
                  backgroundColor: "#020617",
                  borderColor: "#1f2937",
                  borderRadius: "0.5rem"
                }}
              />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="rounded-xl bg-slate-800/60 p-4">
        <h3 className="mb-3 text-sm font-semibold text-slate-200">Recent predictions</h3>
        <div className="h-64">
          <ResponsiveContainer>
            <BarChart data={recent}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
              <XAxis dataKey="index" stroke="#9ca3af" />
              <YAxis stroke="#9ca3af" />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#020617",
                  borderColor: "#1f2937",
                  borderRadius: "0.5rem"
                }}
              />
              <Bar dataKey="probability" fill="#22c55e" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}

