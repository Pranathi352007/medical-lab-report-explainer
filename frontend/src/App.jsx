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
  const [loading, setLoading] = useState(false);
  const [analysis, setAnalysis] = useState(null);
  const [chatMessages, setChatMessages] = useState([]);
  const [chatQuestion, setChatQuestion] = useState("");
  const [chatLoading, setChatLoading] = useState(false);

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

  const sendChatMessage = async (event) => {
    event.preventDefault();
    const question = chatQuestion.trim();
    if (!question || !analysis || chatLoading) return;

    setChatMessages((previous) => [...previous, { role: "user", content: question }]);
    setChatQuestion("");
    setChatLoading(true);

    const reportContext = analysis.results.map((item) => ({
      Parameter: item.Parameter,
      Standard_Name: item.Standard_Name,
      Value: item.Value,
      Unit: item.Unit,
      Lower_Limit: item.Lower_Limit,
      Upper_Limit: item.Upper_Limit,
      Classification: item.Classification,
      Selection_Status: item.Selection_Status,
      Reference_Source: item.Reference_Source
    }));

    try {
      const response = await fetch("http://127.0.0.1:8000/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question,
          report_context: reportContext,
          conversation_history: chatMessages.slice(-12).map(({ role, content }) => ({ role, content }))
        })
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Could not answer that question.");
      setChatMessages((previous) => [...previous, {
        role: "assistant",
        content: data.answer,
        sources: data.sources || []
      }]);
    } catch (error) {
      setChatMessages((previous) => [...previous, {
        role: "assistant",
        content: error.message || "The chat service is unavailable."
      }]);
    } finally {
      setChatLoading(false);
    }
  };

  const submitReport = async (event) => {
    event.preventDefault();
    if (!file) {
      setNotice("Please upload a CBC report PDF first.");
      return;
    }
    if (!patientAge || !sex || sex === "Not specified") {
      setNotice("Please enter patient age and select Male or Female to check applicable reference ranges.");
      return;
    }

    setLoading(true);
    setNotice("");
    setAnalysis(null);

    const formData = new FormData();
    formData.append("file", file);
    formData.append("patient_age", patientAge);
    formData.append("sex", sex);
    formData.append("lab_name", labName);

    try {
      const response = await fetch("http://127.0.0.1:8000/api/analyze", {
        method: "POST",
        body: formData
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || "Report processing failed.");
      }
      setAnalysis(data);
      setChatMessages([]);
      setNotice("Report processed. Review the extracted values and reference assessment below.");
    } catch (error) {
      setNotice(error.message || "Could not connect to the backend. Check that the FastAPI server is running.");
    } finally {
      setLoading(false);
    }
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
              <button className="primary-button" type="submit" disabled={loading}>{loading ? "Processing report..." : "Analyze report"} {!loading && <ArrowRight size={17} />}</button>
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
          {analysis ? (
            <>
              <p className="muted">Processed file: {analysis.filename} · {analysis.total_extracted} parameters extracted</p>
              <div className="results-grid">
                {analysis.results.map((item, index) => (
                  <article className="result-card" key={index}>
                    <div className="result-card-top">
                      <span className="parameter-code">{item.Standard_Name || item.Parameter}</span>
                      <span className="result-status">{item.Classification || item.Final_Status || "Not assessed"}</span>
                    </div>
                    <h3>{item.Parameter}</h3>
                    <div className="result-value">{item.Value ?? "Not reported"}<small>{item.Unit || ""}</small></div>
                    <div className="result-card-bottom">
                      <span>Reference range</span>
                      <span>{item.Lower_Limit != null && item.Upper_Limit != null ? `${item.Lower_Limit} - ${item.Upper_Limit} ${item.Unit || ""}` : "Unavailable"}</span>
                    </div>
                    <small>{item.Selection_Status || item.Unit_Status || "Not assessed"}</small>
                    <div className="explanation-block">
                      <strong>Simple-English explanation</strong>
                      {item.explanation?.status === "generated" ? (
                        <p>{item.explanation.text}</p>
                      ) : (
                        <p className="education-unavailable">{item.explanation?.message || "Explanation is not available."}</p>
                      )}
                    </div>
                    <div className="education-block">
                      <strong>Retrieved knowledge sources</strong>
                      {item.educational_context?.status === "retrieved" ? (
                        item.educational_context.items.map((entry, contextIndex) => (
                          <div className="education-item" key={contextIndex}>
                            <p>{entry.content}</p>
                            <small>Source file: {entry.source}</small>
                          </div>
                        ))
                      ) : (
                        <p className="education-unavailable">{item.educational_context?.message || "Educational information is not available."}</p>
                      )}
                    </div>
                  </article>
                ))}
              </div>
              <section className="chat-panel">
                <div className="chat-heading">
                  <div>
                    <span className="step-label">STEP 03</span>
                    <h2>Ask questions about your report</h2>
                    <p className="muted">Ask about values in this report or the meaning of CBC terms.</p>
                  </div>
                  <span className="chat-badge">RAG ASSISTANT</span>
                </div>
                <div className="chat-suggestions">
                  {["What does my hemoglobin result mean?", "What is the function of platelets?", "What does MCV measure?"].map((question) => (
                    <button type="button" key={question} onClick={() => setChatQuestion(question)}>{question}</button>
                  ))}
                </div>
                <div className="chat-messages" aria-live="polite">
                  {chatMessages.length === 0 ? (
                    <div className="chat-empty">Your report is ready. Ask a question to start the conversation.</div>
                  ) : chatMessages.map((message, index) => (
                    <div className={`chat-message ${message.role}`} key={index}>
                      <strong>{message.role === "user" ? "You" : "LabWise"}</strong>
                      <p>{message.content}</p>
                      {message.sources?.length > 0 && (
                        <div className="chat-sources">
                          <strong>Retrieved sources</strong>
                          {message.sources.map((source, sourceIndex) => (
                            <details key={sourceIndex}>
                              <summary>{source.source}</summary>
                              <p>{source.content}</p>
                            </details>
                          ))}
                        </div>
                      )}
                    </div>
                  ))}
                  {chatLoading && <div className="chat-empty">Searching the knowledge base and preparing an answer...</div>}
                </div>
                <form className="chat-form" onSubmit={sendChatMessage}>
                  <input
                    type="text"
                    value={chatQuestion}
                    onChange={(event) => setChatQuestion(event.target.value)}
                    placeholder="Ask a question about your CBC report..."
                    maxLength={1000}
                    disabled={chatLoading}
                  />
                  <button type="submit" disabled={chatLoading || !chatQuestion.trim()}>
                    {chatLoading ? "Thinking..." : "Send"}
                  </button>
                </form>
                <p className="chat-disclaimer">Educational information only. LabWise does not diagnose or recommend treatment. Discuss personal medical concerns with a qualified healthcare professional.</p>
              </section>
              <div className="empty-state"><Info size={20} /><span>{analysis.notice}</span></div>
            </>
          ) : (
            <>
              <div className="results-grid">
                {sampleResults.map((item) => <article className="result-card" key={item.short}><div className="result-card-top"><span className="parameter-code">{item.short}</span><span className="result-status">{item.status}</span></div><h3>{item.name}</h3><div className="result-value">{item.value}<small>{item.unit}</small></div><div className="result-card-bottom"><span>Reference range</span><span>Not available</span></div></article>)}
              </div>
              <div className="empty-state"><FileText size={20} /><span>Upload a text-based CBC PDF to see extracted results here.</span></div>
            </>
          )}
        </section>
      </main>

      <footer><a className="brand footer-brand" href="#"><span className="brand-mark"><Activity size={17} /></span><span>LabWise<span className="brand-dot">.</span></span></a><span>Medical Lab Report & Reference Explainer</span><span className="footer-disclaimer">Educational use only · Not a diagnostic tool</span></footer>
    </div>
  );
}

export default App;