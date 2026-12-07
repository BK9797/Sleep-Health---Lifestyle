import React, { useState } from 'react'
import { createRoot } from 'react-dom/client'
import './styles.css'

const samples = [
  { id: 0, filename: 'class-0-no-flag.csv', label: 'No flag' },
  { id: 1, filename: 'class-1-flagged.csv', label: 'Flagged' },
]

const percent = new Intl.NumberFormat(undefined, {
  style: 'percent',
  maximumFractionDigits: 1,
})
const score = new Intl.NumberFormat(undefined, { maximumFractionDigits: 2 })

function App() {
  const [file, setFile] = useState(null)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [pending, setPending] = useState(null)

  function selectFile(selected) {
    setFile(selected)
    setResult(null)
    setError('')
  }

  async function loadSample(sample) {
    selectFile(null)
    setPending('sample')
    try {
      const response = await fetch('/api/samples/' + sample.id)
      if (!response.ok) throw new Error('Could not load the sample CSV.')
      setFile(new File([await response.blob()], sample.filename, { type: 'text/csv' }))
    } catch (failure) {
      setError(failure.message)
    } finally {
      setPending(null)
    }
  }

  async function runPrediction(event) {
    event.preventDefault()
    if (!file || pending) return

    setPending('prediction')
    setResult(null)
    setError('')
    try {
      const body = new FormData()
      body.append('file', file)
      const response = await fetch('/api/predict', { method: 'POST', body })
      const data = await response.json().catch(() => null)
      if (!response.ok || !data) {
        const message = typeof data?.detail === 'string' ? data.detail : 'Prediction failed. Please try again.'
        throw new Error(message)
      }
      setResult(data)
    } catch (failure) {
      setError(failure.message)
    } finally {
      setPending(null)
    }
  }

  return (
    <main className="page">
      <header className="page-header">
        <h1>Sleep Health &amp; Lifestyle</h1>
        <p>Upload one sleep and lifestyle profile to run both XGBoost models.</p>
      </header>

      <div className="workspace">
        <section className="panel" aria-labelledby="profile-heading">
          <h2 id="profile-heading">Input profile</h2>
          <form onSubmit={runPrediction}>
            <label className="file-picker">
              <input
                type="file"
                accept=".csv,text/csv"
                disabled={Boolean(pending)}
                onChange={(event) => {
                  if (event.target.files[0]) selectFile(event.target.files[0])
                  event.target.value = ''
                }}
              />
              <strong>Choose CSV</strong>
              <span>{file ? file.name : 'One data row, up to 64 KB'}</span>
            </label>
            <button className="primary" disabled={!file || Boolean(pending)}>
              {pending === 'prediction' ? 'Running predictions…' : 'Run both models'}
            </button>
            {error && <p className="error" role="alert">{error}</p>}
          </form>

          <div className="samples">
            <h3>Sample CSVs</h3>
            <ul>
              {samples.map((sample) => (
                <li key={sample.id}>
                  <div>
                    <strong>{sample.label}</strong>
                    <span>Class {sample.id}</span>
                  </div>
                  <button type="button" disabled={Boolean(pending)} onClick={() => loadSample(sample)}>
                    Use sample
                  </button>
                  <a href={'/api/samples/' + sample.id} download={sample.filename} aria-label={'Download class ' + sample.id + ' CSV'}>
                    Download
                  </a>
                </li>
              ))}
            </ul>
          </div>
        </section>

        <section className="panel results" aria-labelledby="results-heading" aria-busy={pending === 'prediction'}>
          <h2 id="results-heading">Predictions</h2>
          <div className="metrics" aria-live="polite">
            <article className="metric">
              <p className="model-type">Classification</p>
              <h3>Sleep disorder flag</h3>
              {result ? (
                <>
                  <p className="value">{result.sleep_disorder_label} <span>Class {result.sleep_disorder_class}</span></p>
                  <p className="detail">Model probability of a flag {percent.format(result.flagged_probability)}</p>
                </>
              ) : <p className="placeholder">Awaiting prediction</p>}
            </article>
            <article className="metric">
              <p className="model-type">Regression</p>
              <h3>Daytime fatigue score</h3>
              {result ? (
                <p className="value">{score.format(result.daytime_fatigue_score)} <span>/ 100</span></p>
              ) : <p className="placeholder">Awaiting prediction</p>}
            </article>
          </div>
          <p className="model-note">Educational demo trained on synthetic data.</p>
        </section>
      </div>
    </main>
  )
}

createRoot(document.getElementById('root')).render(<App />)
