import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import './styles.css';

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000';

function App() {
  const [file, setFile] = useState(null);
  const [job, setJob] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function uploadFile(event) {
    event.preventDefault();
    if (!file) return;
    setError('');
    setLoading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch(`${API_BASE}/api/jobs`, { method: 'POST', body: formData });
      if (!response.ok) throw new Error(await response.text());
      const data = await response.json();
      setJob(data);
      subscribeToJob(data.id);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function subscribeToJob(jobId) {
    const wsBase = API_BASE.replace('http://', 'ws://').replace('https://', 'wss://');
    const socket = new WebSocket(`${wsBase}/ws/jobs/${jobId}`);
    socket.onmessage = (event) => setJob(JSON.parse(event.data));
    socket.onerror = () => setError('WebSocket connection failed. Poll the API manually if needed.');
  }

  const outputUrl = job?.output_url ? `${API_BASE}${job.output_url}` : null;
  const isVideo = outputUrl?.endsWith('.mp4');

  return (
    <main className="page">
      <section className="hero">
        <div>
          <p className="eyebrow">AI Engineer demo</p>
          <h1>Computer Vision + LLM Video Intelligence</h1>
          <p>
            Upload an image or video. The backend queues a YOLO detection job,
            annotates the media with OpenCV/FFmpeg, and returns structured detections with an AI-style report.
          </p>
        </div>
      </section>

      <section className="grid">
        <form className="card" onSubmit={uploadFile}>
          <h2>Run detection</h2>
          <input
            type="file"
            accept="image/*,video/*"
            onChange={(event) => setFile(event.target.files?.[0] || null)}
          />
          <button disabled={!file || loading}>{loading ? 'Uploading...' : 'Upload and analyze'}</button>
          {error && <pre className="error">{error}</pre>}
        </form>

        <section className="card">
          <h2>Job status</h2>
          {!job ? <p>No job started yet.</p> : (
            <>
              <div className="statusRow"><span>Status</span><strong>{job.status}</strong></div>
              <div className="statusRow"><span>Progress</span><strong>{job.progress}%</strong></div>
              <progress value={job.progress} max="100" />
              <p className="muted">{job.metadata?.progress_message}</p>
            </>
          )}
        </section>
      </section>

      {job && (
        <section className="grid two">
          <section className="card">
            <h2>Annotated output</h2>
            {!outputUrl && <p>Output will appear when processing completes.</p>}
            {outputUrl && isVideo && <video src={outputUrl} controls />}
            {outputUrl && !isVideo && <img src={outputUrl} alt="Annotated detection output" />}
          </section>

          <section className="card">
            <h2>Structured report</h2>
            {job.report ? (
              <>
                <h3>{job.report.headline}</h3>
                <p>{job.report.summary}</p>
                <h4>Detected objects</h4>
                <pre>{JSON.stringify(job.report.detected_objects, null, 2)}</pre>
                <h4>Next steps</h4>
                <ul>{job.report.suggested_next_steps.map((item) => <li key={item}>{item}</li>)}</ul>
              </>
            ) : <p>Report is generated after detection finishes.</p>}
          </section>
        </section>
      )}
    </main>
  );
}

createRoot(document.getElementById('root')).render(<App />);
