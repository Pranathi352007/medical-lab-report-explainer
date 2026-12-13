import { useRef, useState } from "react";
import {
  Activity, ArrowRight, CheckCircle2, ChevronDown, FileText,
  FlaskConical, HeartPulse, Info, ShieldCheck, UploadCloud,
  UserRound, X
} from "lucide-react";
import "./App.css";

const sampleResults = [
  { name: "Hemoglobin", short: "Hb", value: "—", unit: "g/dL", status: "Awaiting report" },
  { name: "Red blood cell count", short: "RBC", value: "—", unit: "10⁶/µL", status: "Awaiting report" },
  { name: "White blood cell count", short: "WBC", value: "—", unit: "/µL", status: "Awaiting report" },
  { name: "Platelet count", short: "PLT", value: "—", unit: "/µL", status: "Awaiting report" }
];

function App() {
  const fileInput = useRef(null);
  const [file, setFile] = useState(null);
  const [patientAge, setPatientAge] = useState("");
  const [sex, setSex] = useState("");
  const [labName, setLabName] = useState("");
  const [notice, setNotice] = useState("");

  const chooseFile = (selected) => {
    if (!selected) return;
    if (selected.type !== "application/pdf") {
      setNotice("Please choose a PDF report.");
      setFile(null);
      return;
    }
    setFile(selected);
    setNotice("");
  };

  const submitReport = (event) => {
    event.preventDefault();
    if (!file) {
      setNotice("Please upload a CBC report PDF first.");
      return;
    }
    setNotice("Frontend is ready. Backend API integration is the next step; this demo does not process or upload the report yet.");
  };

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="#">
          <span className="brand-mark"><Activity size={21} /></span>
          <span>LabWise<span className="brand-dot">.</span></span>
        </a>
        <nav className="top-nav">
          <a href="#how-it-works">How it works</a>
          <a href="#results">CBC parameters</a>
          <span className="privacy-pill"><ShieldCheck size={14} /> Privacy-minded demo</span>
        </nav>
      </header>

      <main>
        <section className="hero">
          <div className="hero-copy">
            <div className="eyebrow"><span /> CBC REPORT EXPLAINER</div>
            <h1>Understand your lab report, <em>one result at a time.</em></h1>
            <p className="hero-description">
              Organize CBC results, compare them with an applicable reference range,
              and explore clear explanations of common blood test terms.
            </p>
            <div className="hero-points">
              <span><CheckCircle2 size={16} /> Reference-aware</span>
              <span><CheckCircle2 size={16} /> Plain-language learning</span>
              <span><CheckCircle2 size={16} /> No diagnosis</span>
            </div>
          </div>
          <div className="hero-art" aria-hidden="true">
            <div className="art-orbit orbit-one" />
            <div className="art-orbit orbit-two" />
            <div className="art-card">
              <div className="art-card-head"><span className="art-icon"><HeartPulse size={20} /></span><span className="art-menu">•••</span></div>
              <div className="art-label">COMPLETE BLOOD COUNT</div>
              <div className="art-big-number">CBC <span>+</span></div>
              <div className="art-bars"><i /><i /><i /><i /><i /><i /><i /><i /></div>
              <div className="art-card-foot"><span>Report overview</span><span className="art-status">Ready to explore</span></div>
            </div>
            <div className="floating-chip chip-top"><FlaskConical size={16} /> Lab results</div>
            <div className="floating-chip chip-bottom"><ShieldCheck size={16} /> Context matters</div>
          </div>
        </section>

        <section className="workspace-grid" id="how-it-works">
          <div className="upload-panel panel">
            <div className="section-heading">
              <div><span className="step-label">STEP 01</span><h2>Upload your CBC report</h2></div>
              <span className="heading-icon"><UploadCloud size={19} /></span>
            </div>
            <p className="muted">Choose a text-based PDF report to get started.</p>
            <form onSubmit={submitReport}>
              <button type="button" className={`dropzone ${file ? "has-file" : ""}`} onClick={() => fileInput.current?.click()} onDragOver={(e) => e.preventDefault()} onDrop={(e) => { e.preventDefault(); chooseFile(e.dataTransfer.files?.[0]); }}>
                {file ? <><span className="upload-icon success"><FileText size={23} /></span><strong>{file.name}</strong><small>{(file.size / 1024).toFixed(0)} KB · PDF selected</small></> : <><span className="upload-icon"><UploadCloud size={24} /></span><strong>Drop your report here</strong><small>or <span className="browse-link">browse files</span> · PDF only</small></>}
              </button>
              <input ref={fileInput} type="file" accept="application/pdf,.pdf" hidden onChange={(e) => chooseFile(e.target.files?.[0])} />
              {file && <button type="button" className="remove-file" onClick={() => { setFile(null); setNotice(""); }}><X size={14} /> Remove file</button>}

              <div className="form-divider"><span>REPORT DETAILS</span></div>
              <div className="form-row">
                <label>Patient age <span>(years)</span><div className="input-wrap"><UserRound size={16} /><input type="number" min="0" max="120" placeholder="e.g. 28" value={patientAge} onChange={(e) => setPatientAge(e.target.value)} /></div></label>
                <label>Sex<select value={sex} onChange={(e) => setSex(e.target.value)}><option value="">Select</option><option value="Female">Female</option><option value="Male">Male</option><option value="Not specified">Not specified</option></select></label>
              </div>
              <label className="full-label">Laboratory name <span>(optional)</span><input type="text" placeholder="Enter the lab name printed on report" value={labName} onChange={(e) => setLabName(e.target.value)} /></label>
              <button className="primary-button" type="submit">Continue to report <ArrowRight size={17} /></button>
              {notice && <p className="notice" role="status"><Info size={16} />{notice}</p>}
            </form>
            <div className="privacy-note"><ShieldCheck size={16} /><span>Demo interface only. Avoid uploading identifiable medical records until secure processing and privacy controls are implemented.</span></div>
          </div>

          <aside className="side-column">
            <div className="panel info-panel">
              <div className="info-icon"><Info size={19} /></div>
              <h3>What happens next?</h3>
              <ol className="process-list">
                <li><span>1</span><div><strong>Read the report</strong><small>Extract CBC values and units from the PDF.</small></div></li>
                <li><span>2</span><div><strong>Match parameters</strong><small>Standardize names and check unit compatibility.</small></div></li>
                <li><span>3</span><div><strong>Check reference ranges</strong><small>Use a range only when its applicability is supported.</small></div></li>
                <li><span>4</span><div><strong>Explain the terms</strong><small>Retrieve educational context for plain-language explanations.</small></div></li>
              </ol>
            </div>
            <div className="disclaimer-card"><ShieldCheck size={20} /><div><strong>Important to know</strong><p>This tool is educational and does not diagnose conditions or replace advice from a qualified healthcare professional.</p></div></div>
          </aside>
        </section>

        <section className="results-section" id="results">
          <div className="results-heading"><div><span className="step-label">STEP 02</span><h2>Your CBC overview</h2><p className="muted">A preview of the parameters this project is designed to organize.</p></div><span className="preview-tag">PREVIEW</span></div>
          <div className="results-grid">
            {sampleResults.map((item) => <article className="result-card" key={item.short}><div className="result-card-top"><span className="parameter-code">{item.short}</span><span className="result-status">{item.status}</span></div><h3>{item.name}</h3><div className="result-value">{item.value}<small>{item.unit}</small></div><div className="result-card-bottom"><span>Reference range</span><span>Not available</span></div></article>)}
          </div>
          <div className="empty-state"><FileText size={20} /><span>Upload processing and live result display will be enabled after backend API integration.</span></div>
        </section>
      </main>

      <footer><a className="brand footer-brand" href="#"><span className="brand-mark"><Activity size={17} /></span><span>LabWise<span className="brand-dot">.</span></span></a><span>Medical Lab Report & Reference Explainer</span><span className="footer-disclaimer">Educational use only · Not a diagnostic tool</span></footer>
    </div>
  );
}

export default App;