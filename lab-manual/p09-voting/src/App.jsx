import { useEffect, useState } from "react";
import Results from "./Results.jsx";

const START = {
  candidates: [
    { id: 1, name: "Riya Shah", party: "Green Campus", votes: 0 },
    { id: 2, name: "Arjun Patel", party: "Tech Forward", votes: 0 },
    { id: 3, name: "Neha Desai", party: "Students First", votes: 0 },
  ],
  voters: [], // voter IDs that have already voted
};

function load() {
  try {
    return JSON.parse(localStorage.getItem("election")) || START;
  } catch {
    return START;
  }
}

function App() {
  const [election, setElection] = useState(load);
  const [voterId, setVoterId] = useState("");
  const [choice, setChoice] = useState(null);
  const [message, setMessage] = useState({ text: "", ok: true });
  const [tab, setTab] = useState("vote");

  useEffect(() => {
    localStorage.setItem("election", JSON.stringify(election));
  }, [election]);

  function castVote(e) {
    e.preventDefault();
    const id = voterId.trim().toUpperCase();

    // Voter ID format: 3 letters + 7 digits (e.g. ABC1234567)
    if (!/^[A-Z]{3}\d{7}$/.test(id)) return setMessage({ text: "Enter a valid Voter ID (e.g. ABC1234567)", ok: false });
    if (election.voters.includes(id)) return setMessage({ text: "This Voter ID has already voted", ok: false });
    if (!choice) return setMessage({ text: "Please select a candidate", ok: false });

    setElection({
      candidates: election.candidates.map((c) => (c.id === choice ? { ...c, votes: c.votes + 1 } : c)),
      voters: [...election.voters, id],
    });
    const name = election.candidates.find((c) => c.id === choice).name;
    setMessage({ text: `Thank you! Your vote for ${name} has been recorded.`, ok: true });
    setVoterId("");
    setChoice(null);
  }

  function resetElection() {
    if (confirm("Reset all votes?")) {
      setElection(START);
      setMessage({ text: "", ok: true });
    }
  }

  return (
    <div className="app">
      <h1>Student Council Election 2026</h1>
      <div className="tabs">
        <button className={tab === "vote" ? "active" : ""} onClick={() => setTab("vote")}>Vote</button>
        <button className={tab === "results" ? "active" : ""} onClick={() => setTab("results")}>Results</button>
      </div>

      {tab === "vote" ? (
        <form onSubmit={castVote}>
          <input value={voterId} onChange={(e) => setVoterId(e.target.value)} placeholder="Voter ID (e.g. ABC1234567)" />
          <div className="candidates">
            {election.candidates.map((c) => (
              <label key={c.id} className={`candidate ${choice === c.id ? "selected" : ""}`}>
                <input type="radio" name="candidate" checked={choice === c.id} onChange={() => setChoice(c.id)} />
                <div className="avatar">{c.name[0]}</div>
                <b>{c.name}</b>
                <small>{c.party}</small>
              </label>
            ))}
          </div>
          <button type="submit" className="vote-btn">Cast Vote</button>
          {message.text && <p className={message.ok ? "success" : "error"}>{message.text}</p>}
        </form>
      ) : (
        <Results candidates={election.candidates} onReset={resetElection} />
      )}
    </div>
  );
}

export default App;
