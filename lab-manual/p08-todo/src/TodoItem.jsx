import { useState } from "react";

function TodoItem({ todo, dispatch }) {
  const [editing, setEditing] = useState(false);
  const [text, setText] = useState(todo.text);

  const today = new Date().toISOString().slice(0, 10);
  const overdue = !todo.done && todo.due && todo.due < today;

  function save() {
    if (text.trim()) dispatch({ type: "edit", id: todo.id, text: text.trim() });
    else setText(todo.text); // do not allow an empty task
    setEditing(false);
  }

  return (
    <li className={`todo ${todo.done ? "done" : ""} ${overdue ? "overdue" : ""}`}>
      <input type="checkbox" checked={todo.done} onChange={() => dispatch({ type: "toggle", id: todo.id })} />

      {editing ? (
        <input
          className="edit"
          value={text}
          autoFocus
          onChange={(e) => setText(e.target.value)}
          onBlur={save}
          onKeyDown={(e) => e.key === "Enter" && save()}
        />
      ) : (
        <span className="text" onDoubleClick={() => setEditing(true)}>{todo.text}</span>
      )}

      <span className={`badge ${todo.priority}`}>{todo.priority}</span>
      {todo.due && <span className="due">{overdue ? "Overdue: " : "Due: "}{todo.due}</span>}
      <button onClick={() => setEditing(true)}>Edit</button>
      <button className="delete" onClick={() => dispatch({ type: "delete", id: todo.id })}>Delete</button>
    </li>
  );
}

export default TodoItem;
