import { useEffect, useReducer, useState } from "react";
import { todoReducer, loadTodos } from "./todoReducer.js";
import TodoItem from "./TodoItem.jsx";
import "./App.css";

const PRIORITY_ORDER = { high: 0, medium: 1, low: 2 };

function App() {
  const [todos, dispatch] = useReducer(todoReducer, [], loadTodos);
  const [text, setText] = useState("");
  const [priority, setPriority] = useState("medium");
  const [due, setDue] = useState("");
  const [filter, setFilter] = useState("all");
  const [search, setSearch] = useState("");
  const [error, setError] = useState("");

  // Save to localStorage whenever the list changes
  useEffect(() => {
    localStorage.setItem("todos", JSON.stringify(todos));
  }, [todos]);

  function addTodo(e) {
    e.preventDefault();
    const clean = text.trim();
    if (!clean) return setError("Task cannot be empty");
    if (clean.length > 100) return setError("Task must be under 100 characters");
    if (todos.some((t) => t.text.toLowerCase() === clean.toLowerCase())) return setError("This task already exists");

    dispatch({ type: "add", text: clean, priority, due });
    setText("");
    setDue("");
    setError("");
  }

  const visible = todos
    .filter((t) => (filter === "active" ? !t.done : filter === "completed" ? t.done : true))
    .filter((t) => t.text.toLowerCase().includes(search.toLowerCase()))
    .sort((a, b) => a.done - b.done || PRIORITY_ORDER[a.priority] - PRIORITY_ORDER[b.priority]);

  const remaining = todos.filter((t) => !t.done).length;

  return (
    <div className="app">
      <h1>My Todo List</h1>

      <form onSubmit={addTodo} className="add-form">
        <input value={text} onChange={(e) => { setText(e.target.value); setError(""); }} placeholder="What needs to be done?" />
        <select value={priority} onChange={(e) => setPriority(e.target.value)}>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select>
        <input type="date" value={due} onChange={(e) => setDue(e.target.value)} />
        <button type="submit">Add</button>
      </form>
      {error && <p className="error">{error}</p>}

      <div className="toolbar">
        {["all", "active", "completed"].map((f) => (
          <button key={f} className={filter === f ? "active" : ""} onClick={() => setFilter(f)}>{f}</button>
        ))}
        <input placeholder="Search..." value={search} onChange={(e) => setSearch(e.target.value)} />
      </div>

      <ul className="list">
        {visible.map((todo) => <TodoItem key={todo.id} todo={todo} dispatch={dispatch} />)}
        {visible.length === 0 && <p className="empty">Nothing to show.</p>}
      </ul>

      <div className="footer">
        <span>{remaining} task(s) left of {todos.length}</span>
        <button onClick={() => dispatch({ type: "clearCompleted" })}>Clear completed</button>
      </div>
    </div>
  );
}

export default App;
