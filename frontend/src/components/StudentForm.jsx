import React, { useState } from "react";

const initialState = {
  student_id: "",
  attendance: 0.85,
  grades: 0.8,
  assignment_submission_rate: 0.85,
  engagement: 0.8,
  socio_econ: 0.6
};

export function StudentForm({ onPredict, loading }) {
  const [form, setForm] = useState(initialState);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((prev) => ({
      ...prev,
      [name]: name === "student_id" ? value : parseFloat(value)
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onPredict(form);
  };

  const sliderProps = (name, min = 0, max = 1, step = 0.01) => ({
    name,
    min,
    max,
    step,
    value: form[name],
    onChange: handleChange
  });

  return (
    <form onSubmit={handleSubmit} className="space-y-4 bg-slate-800/60 p-6 rounded-xl shadow-lg">
      <div className="flex items-center justify-between gap-4">
        <label className="text-sm font-medium text-slate-200 w-32">Student ID</label>
        <input
          type="text"
          name="student_id"
          value={form.student_id}
          onChange={handleChange}
          placeholder="Optional identifier"
          className="flex-1 rounded-md border border-slate-600 bg-slate-900 px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
        />
      </div>

      {[
        ["attendance", "Attendance"],
        ["grades", "Grades"],
        ["assignment_submission_rate", "Assignment Submission"],
        ["engagement", "Engagement"],
        ["socio_econ", "Socio-economic Index"]
      ].map(([key, label]) => (
        <div key={key} className="space-y-1">
          <div className="flex items-center justify-between text-xs text-slate-300">
            <span>{label}</span>
            <span className="font-semibold text-emerald-300">{(form[key] * 100).toFixed(0)}%</span>
          </div>
          <input
            type="range"
            className="w-full accent-emerald-500"
            {...sliderProps(key)}
          />
        </div>
      ))}

      <button
        type="submit"
        disabled={loading}
        className="w-full rounded-md bg-emerald-500 py-2 text-sm font-semibold text-slate-900 shadow-md hover:bg-emerald-400 disabled:cursor-not-allowed disabled:bg-emerald-700"
      >
        {loading ? "Predicting..." : "Predict Dropout Risk"}
      </button>
    </form>
  );
}

