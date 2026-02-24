import React, { useState } from "react";
import axios from "axios";
import { StudentForm } from "./components/StudentForm";
import { PredictionResult } from "./components/PredictionResult";
import { Dashboard } from "./components/Dashboard";
import { AdminUpload } from "./components/AdminUpload";

const API_BASE = "http://localhost:8000";

export default function App() {
  const [prediction, setPrediction] = useState(null);
  const [history, setHistory] = useState([]);
  const [predicting, setPredicting] = useState(false);
  const [training, setTraining] = useState(false);
  const [toast, setToast] = useState(null);

  const showToast = (message, type = "info") => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 3000);
  };

  const handlePredict = async (payload) => {
    setPredicting(true);
    try {
      const { data } = await axios.post(`${API_BASE}/predict`, payload);
      setPrediction(data);
      setHistory((prev) => [...prev, { risk_level: data.risk_level, probability: data.probability }]);
    } catch (err) {
      console.error(err);
      showToast("Prediction failed. Check backend logs.", "error");
    } finally {
      setPredicting(false);
    }
  };

  const handleUpload = async (file) => {
    setTraining(true);
    try {
      const formData = new FormData();
      formData.append("file", file);
      await axios.post(`${API_BASE}/train`, formData, {
        headers: { "Content-Type": "multipart/form-data" }
      });
      showToast("Model retrained successfully with uploaded data.", "success");
    } catch (err) {
      console.error(err);
      showToast("Training failed. Check backend logs.", "error");
    } finally {
      setTraining(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-950 via-slate-900 to-slate-950">
      <div className="mx-auto flex max-w-6xl flex-col gap-6 px-4 py-6 md:py-8">
        <header className="flex flex-col gap-2 md:flex-row md:items-center md:justify-between">
          <div>
            <h1 className="text-xl font-semibold tracking-tight text-slate-50 md:text-2xl">
              Adaptive Student Dropout Prediction
            </h1>
            <p className="max-w-xl text-xs text-slate-400">
              Deep learning–powered early warning system with continuous learning and
              intervention planning for at-risk students.
            </p>
          </div>
          <div className="flex items-center gap-3 text-xs text-slate-400">
            <span className="inline-flex items-center gap-1 rounded-full bg-emerald-500/10 px-3 py-1 text-emerald-300">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
              Model online
            </span>
          </div>
        </header>

        <main className="grid gap-6 lg:grid-cols-[minmax(0,1.1fr)_minmax(0,1.2fr)]">
          <section className="space-y-4">
            <StudentForm onPredict={handlePredict} loading={predicting} />
            <AdminUpload onUpload={handleUpload} loading={training} />
          </section>

          <section className="space-y-4">
            <PredictionResult result={prediction} />
            <Dashboard history={history} />
          </section>
        </main>

        {toast && (
          <div className="fixed bottom-4 right-4 rounded-lg bg-slate-900/95 px-4 py-2 text-xs shadow-lg border border-slate-700">
            <span className="text-slate-100">{toast.message}</span>
          </div>
        )}
      </div>
    </div>
  );
}

