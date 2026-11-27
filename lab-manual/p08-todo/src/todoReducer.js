// All changes to the todo list go through this one reducer function,
// so every action is easy to find and test.
export function todoReducer(todos, action) {
  switch (action.type) {
    case "add":
      return [...todos, { id: Date.now(), text: action.text, priority: action.priority, due: action.due, done: false }];
    case "toggle":
      return todos.map((t) => (t.id === action.id ? { ...t, done: !t.done } : t));
    case "edit":
      return todos.map((t) => (t.id === action.id ? { ...t, text: action.text } : t));
    case "delete":
      return todos.filter((t) => t.id !== action.id);
    case "clearCompleted":
      return todos.filter((t) => !t.done);
    default:
      throw new Error(`Unknown action: ${action.type}`);
  }
}

// Load saved todos; fall back to an empty list if storage is empty or corrupted
export function loadTodos() {
  try {
    const saved = JSON.parse(localStorage.getItem("todos"));
    return Array.isArray(saved) ? saved : [];
  } catch {
    return [];
  }
}
