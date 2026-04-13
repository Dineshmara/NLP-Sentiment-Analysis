import { useEffect, useState } from "react";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

const initialTrainForm = {
  sample_size: 2000,
  test_size: 0.2,
  use_lemmatization: true,
  feature_method: "tfidf",
  max_features: 5000,
  model_type: "logistic_regression",
};

function App() {
  const [health, setHealth] = useState(null);
  const [modelInfo, setModelInfo] = useState(null);
  const [loadingStatus, setLoadingStatus] = useState(false);

  const [predictText, setPredictText] = useState("");
  const [predictResult, setPredictResult] = useState(null);
  const [predictError, setPredictError] = useState("");
  const [predicting, setPredicting] = useState(false);

  const [batchText, setBatchText] = useState("");
  const [batchResult, setBatchResult] = useState([]);
  const [batchError, setBatchError] = useState("");
  const [batchLoading, setBatchLoading] = useState(false);

  const [trainForm, setTrainForm] = useState(initialTrainForm);
  const [trainResult, setTrainResult] = useState(null);
  const [trainError, setTrainError] = useState("");
  const [training, setTraining] = useState(false);

  async function parseResponse(response) {
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "Request failed");
    }
    return data;
  }

  async function loadStatus() {
    setLoadingStatus(true);
    try {
      const [healthResponse, infoResponse] = await Promise.all([
        fetch(`${API_BASE_URL}/health`),
        fetch(`${API_BASE_URL}/model-info`),
      ]);
      const [healthData, infoData] = await Promise.all([
        parseResponse(healthResponse),
        parseResponse(infoResponse),
      ]);
      setHealth(healthData);
      setModelInfo(infoData);
    } catch (error) {
      setHealth({ status: "error", detail: error.message });
      setModelInfo(null);
    } finally {
      setLoadingStatus(false);
    }
  }

  useEffect(() => {
    loadStatus();
  }, []);

  async function handlePredict(event) {
    event.preventDefault();
    setPredicting(true);
    setPredictError("");
    setPredictResult(null);

    try {
      const response = await fetch(`${API_BASE_URL}/predict`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: predictText }),
      });
      const data = await parseResponse(response);
      setPredictResult(data);
    } catch (error) {
      setPredictError(error.message);
    } finally {
      setPredicting(false);
    }
  }

  async function handleBatchPredict(event) {
    event.preventDefault();
    setBatchLoading(true);
    setBatchError("");
    setBatchResult([]);

    const texts = batchText
      .split("\n")
      .map((line) => line.trim())
      .filter(Boolean);

    try {
      const response = await fetch(`${API_BASE_URL}/predict/batch`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ texts }),
      });
      const data = await parseResponse(response);
      setBatchResult(data.predictions);
    } catch (error) {
      setBatchError(error.message);
    } finally {
      setBatchLoading(false);
    }
  }

  async function handleTrain(event) {
    event.preventDefault();
    setTraining(true);
    setTrainError("");
    setTrainResult(null);

    try {
      const response = await fetch(`${API_BASE_URL}/train`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(trainForm),
      });
      const data = await parseResponse(response);
      setTrainResult(data);
      loadStatus();
    } catch (error) {
      setTrainError(error.message);
    } finally {
      setTraining(false);
    }
  }

  function updateTrainField(name, value) {
    setTrainForm((current) => ({
      ...current,
      [name]: value,
    }));
  }

  return (
    <div className="app-shell">
      <header className="hero">
        <div>
          <p className="eyebrow">React + FastAPI</p>
          <h1>Movie Review Sentiment Analyzer</h1>
          <p className="hero-copy">
            Train the model, inspect backend status, and run single or batch
            sentiment predictions from one simple frontend.
          </p>
        </div>
        <button className="secondary-button" onClick={loadStatus} disabled={loadingStatus}>
          {loadingStatus ? "Refreshing..." : "Refresh Status"}
        </button>
      </header>

      <section className="panel status-grid">
        <div className="status-card">
          <p className="label">API Status</p>
          <h2>{health?.status || "Loading..."}</h2>
          <span className={`pill ${health?.model_loaded ? "ready" : "idle"}`}>
            {health?.model_loaded ? "Model Loaded" : "Model Not Loaded"}
          </span>
        </div>
        <div className="status-card">
          <p className="label">Current Model</p>
          <h2>{modelInfo?.model_type || "Not available"}</h2>
          <p className="muted">
            {modelInfo?.feature_method
              ? `${modelInfo.feature_method.toUpperCase()} • ${modelInfo.max_features} features`
              : "Train or load a model to see details"}
          </p>
        </div>
      </section>

      <main className="content-grid">
        <section className="panel">
          <div className="section-head">
            <p className="label">Single Prediction</p>
            <h3>Analyze one review</h3>
          </div>
          <form onSubmit={handlePredict} className="stack">
            <textarea
              value={predictText}
              onChange={(event) => setPredictText(event.target.value)}
              placeholder="Type a movie review here..."
              rows={7}
            />
            <button className="primary-button" type="submit" disabled={predicting}>
              {predicting ? "Analyzing..." : "Predict Sentiment"}
            </button>
          </form>
          {predictError ? <p className="error-text">{predictError}</p> : null}
          {predictResult ? (
            <div className="result-card">
              <p className="label">Result</p>
              <h4>{predictResult.sentiment}</h4>
              <p>Label: {predictResult.label}</p>
              <p>
                Confidence:{" "}
                {predictResult.confidence !== null
                  ? predictResult.confidence.toFixed(4)
                  : "Not available"}
              </p>
            </div>
          ) : null}
        </section>

        <section className="panel">
          <div className="section-head">
            <p className="label">Batch Prediction</p>
            <h3>Analyze multiple reviews</h3>
          </div>
          <form onSubmit={handleBatchPredict} className="stack">
            <textarea
              value={batchText}
              onChange={(event) => setBatchText(event.target.value)}
              placeholder="Enter one review per line..."
              rows={7}
            />
            <button className="primary-button" type="submit" disabled={batchLoading}>
              {batchLoading ? "Running..." : "Run Batch Prediction"}
            </button>
          </form>
          {batchError ? <p className="error-text">{batchError}</p> : null}
          {batchResult.length > 0 ? (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Review</th>
                    <th>Sentiment</th>
                    <th>Confidence</th>
                  </tr>
                </thead>
                <tbody>
                  {batchResult.map((item, index) => (
                    <tr key={`${item.label}-${index}`}>
                      <td>{item.text}</td>
                      <td>{item.sentiment}</td>
                      <td>
                        {item.confidence !== null
                          ? item.confidence.toFixed(4)
                          : "N/A"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : null}
        </section>

        <section className="panel full-width">
          <div className="section-head">
            <p className="label">Training</p>
            <h3>Train or retrain the model</h3>
          </div>
          <form onSubmit={handleTrain} className="train-grid">
            <label>
              Sample Size
              <input
                type="number"
                value={trainForm.sample_size}
                onChange={(event) => updateTrainField("sample_size", Number(event.target.value))}
              />
            </label>
            <label>
              Test Size
              <input
                type="number"
                step="0.1"
                value={trainForm.test_size}
                onChange={(event) => updateTrainField("test_size", Number(event.target.value))}
              />
            </label>
            <label>
              Max Features
              <input
                type="number"
                value={trainForm.max_features}
                onChange={(event) => updateTrainField("max_features", Number(event.target.value))}
              />
            </label>
            <label>
              Feature Method
              <select
                value={trainForm.feature_method}
                onChange={(event) => updateTrainField("feature_method", event.target.value)}
              >
                <option value="tfidf">TF-IDF</option>
                <option value="bow">Bag of Words</option>
              </select>
            </label>
            <label>
              Model Type
              <select
                value={trainForm.model_type}
                onChange={(event) => updateTrainField("model_type", event.target.value)}
              >
                <option value="logistic_regression">Logistic Regression</option>
                <option value="naive_bayes">Naive Bayes</option>
                <option value="svm">SVM</option>
                <option value="random_forest">Random Forest</option>
              </select>
            </label>
            <label className="checkbox-row">
              <input
                type="checkbox"
                checked={trainForm.use_lemmatization}
                onChange={(event) => updateTrainField("use_lemmatization", event.target.checked)}
              />
              Use Lemmatization
            </label>
            <button className="primary-button" type="submit" disabled={training}>
              {training ? "Training..." : "Train Model"}
            </button>
          </form>
          {trainError ? <p className="error-text">{trainError}</p> : null}
          {trainResult ? (
            <div className="metrics-grid">
              <div className="result-card">
                <p className="label">Message</p>
                <h4>{trainResult.message}</h4>
                <p>{trainResult.model_path}</p>
              </div>
              {Object.entries(trainResult.metrics).map(([key, value]) => (
                <div key={key} className="result-card">
                  <p className="label">{key}</p>
                  <h4>{Number(value).toFixed(4)}</h4>
                </div>
              ))}
            </div>
          ) : null}
        </section>
      </main>
    </div>
  );
}

export default App;
