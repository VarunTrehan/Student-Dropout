## Adaptive Deep Learning Framework for Student Dropout Prediction

This project is a full-stack, production-ready system for predicting student dropout risk using a deep learning model, with continuous learning and intervention planning.

### High-level architecture

- **Model layer (`model/`)**: Synthetic data generation, preprocessing, training, continuous learning, and model artifact saving.
- **Backend (`backend/`)**: FastAPI service exposing prediction, training, and health endpoints, and integrating with MongoDB for persistence.
- **Frontend (`frontend/`)**: React + Tailwind CSS dashboard for data input, prediction visualization, and risk distribution charts.
- **Data (`data/`)**: Sample synthetic dataset used to bootstrap the model.

### Core features

- **Deep learning model (TensorFlow MLP)** using:
  - Attendance percentage
  - Academic performance (grade score)
  - Assignment submission rate
  - Behavioral engagement score
  - Socio-economic index (synthetic)
- **Outputs**:
  - Risk class: `LOW`, `MEDIUM`, or `HIGH`
  - Risk probability (0–1)
  - Simple per-feature contribution scores for explainability
- **Continuous learning**:
  - Admin can upload a CSV of new student records via the frontend.
  - Backend `/train` endpoint ingests the CSV and continues training the existing model.
- **Database (MongoDB)**:
  - Stores student records, prediction history, and training logs.
- **Modern UI**:
  - React + Tailwind CSS
  - Recharts-based visualizations for risk distribution and prediction history

---

### Prerequisites

- **Python** 3.10+
- **Node.js** 18+
- **npm** or **yarn**
- **Docker** (optional but recommended for local production-like setup)
- **MongoDB**:
  - Local MongoDB instance **or**
  - MongoDB Atlas cluster URI

---

### Backend setup (FastAPI + ML)

1. Create and activate a virtual environment.

   ```bash
   cd "d:\Class Project"
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. Install Python dependencies.

   ```bash
   pip install -r requirements.txt
   ```

3. Configure environment variables.

   Create a `.env` file in `backend/`:

   ```bash
   MONGODB_URI=mongodb://localhost:27017/dropout_prediction
   MODEL_DIR=../model/artifacts
   ```

4. Generate synthetic data and train the initial model.

   ```bash
   cd "d:\Class Project"
   python -m model.data_generation
   python -m model.train_model
   ```

   This will:

   - Create `data/students_sample.csv`
   - Train the model on the synthetic dataset
   - Save model artifacts (model, scaler, label encoder, and metadata) into `model/artifacts/`

5. Start the FastAPI backend.

   ```bash
   cd "d:\Class Project\backend"
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

6. Test the API.

   - Open the interactive docs at `http://localhost:8000/docs`.
   - Use:
     - `GET /health` to verify health
     - `POST /predict` to send a student record and receive a risk score
     - `POST /train` to upload a CSV for continuous learning

---

### Frontend setup (React + Tailwind)

1. Install frontend dependencies.

   ```bash
   cd "d:\Class Project\frontend"
   npm install
   ```

2. Run the development server.

   ```bash
   npm run dev
   ```

3. Access the UI.

   - Open `http://localhost:5173` (or the port printed in the terminal).
   - You can:
     - Input student data and click **Predict**.
     - View risk level, probability, feature contributions, and suggested interventions.
     - Browse a dashboard with risk distribution charts and history.
     - Upload a CSV from the admin section to retrain the model.

---

### MongoDB collections

- `students`: Basic student profile and static features.
- `predictions`: Each prediction event with inputs, outputs, and explanation.
- `training_logs`: Continuous learning sessions with timestamps, dataset metadata, and metrics.

---

### Docker usage (optional)

1. Make sure Docker is running.
2. From the project root:

   ```bash
   cd "d:\Class Project"
   docker-compose up --build
   ```

3. This will:

   - Build and run the backend container
   - Build and run the frontend container
   - Start a MongoDB service

---

### Notes

- The dataset is synthetic and safe to share.
- The model is intentionally lightweight for local experimentation; you can increase depth, width, and training epochs for more realistic performance.
- The feature importance returned per prediction is a simple, first-layer–based approximation designed for interpretability without the overhead of SHAP.

