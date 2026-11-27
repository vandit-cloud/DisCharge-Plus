function Results({ candidates, onReset }) {
  const total = candidates.reduce((sum, c) => sum + c.votes, 0);
  const highest = Math.max(...candidates.map((c) => c.votes));
  const leaders = candidates.filter((c) => c.votes === highest);
  const sorted = [...candidates].sort((a, b) => b.votes - a.votes);

  let headline = "No votes yet";
  if (total > 0) headline = leaders.length > 1 ? `Tie between ${leaders.map((c) => c.name).join(" and ")}` : `Leading: ${leaders[0].name}`;

  return (
    <div className="results">
      <h2>{headline}</h2>
      <p>Total votes: {total}</p>
      {sorted.map((c) => {
        const percent = total ? Math.round((c.votes / total) * 100) : 0;
        return (
          <div key={c.id} className="result-row">
            <span className="name">{c.name}</span>
            <div className="bar"><div style={{ width: `${percent}%` }} /></div>
            <span>{c.votes} ({percent}%)</span>
          </div>
        );
      })}
      <button className="reset" onClick={onReset}>Reset Election</button>
    </div>
  );
}

export default Results;
