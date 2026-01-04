import { useState } from "react";
import "./App.css";

function App() {
  const [input, setInput] = useState("");
  const [mode, setMode] = useState("forward");
  const [results, setResults] = useState([]);

  const diagnose = async () => {
    const symptomsList = input.split(",").map(s => s.trim());

    const response = await fetch("http://127.0.0.1:8000/diagnose", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        symptoms: symptomsList,
        mode: mode
      })
    });

    const data = await response.json();
    setResults(data.results);
  };

  return (
    <div className="container">
      <h1>Medical Diagnosis Chatbot</h1>
        <div className="main">
        <div className="card">
          <h2>Enter Symptoms</h2>

          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
          />

          <select value={mode} onChange={(e) => setMode(e.target.value)}>
            <option value="forward">Forward Chaining</option>
            <option value="backward">Backward Chaining</option>
          </select>

          <button onClick={diagnose}>Diagnose</button>
        </div>

        <div className="card">
          <h2>Possible Diagnoses</h2>

          {results.length === 0 && <p>No diagnosis yet</p>}

          {results.map((r, i) => (
            <div key={i} className="result">
              <h3>{r.disease} (Score: {r.score})</h3>
              <ul>
                {r.explanation.map((e, j) => (
                  <li key={j}>{e}</li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
export default App;
