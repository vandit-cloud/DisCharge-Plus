import express from "express";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const app = express();
app.use(express.json());
app.use(express.static(path.join(__dirname, "public")));

// Question bank. The correct answer (index into options) never leaves the server.
const questionBank = {
  javascript: [
    { id: 1, question: "Which keyword declares a block-scoped variable?", options: ["var", "let", "function", "static"], answer: 1 },
    { id: 2, question: "What does typeof null return?", options: ["null", "undefined", "object", "number"], answer: 2 },
    { id: 3, question: "Which method adds an item to the end of an array?", options: ["push()", "pop()", "shift()", "slice()"], answer: 0 },
    { id: 4, question: "Which operator checks both value and type?", options: ["==", "=", "===", "!="], answer: 2 },
  ],
  nodejs: [
    { id: 1, question: "Which module is used to create a web server in Node.js?", options: ["fs", "http", "path", "os"], answer: 1 },
    { id: 2, question: "Which file stores project dependencies?", options: ["index.js", "node.json", "package.json", "deps.txt"], answer: 2 },
    { id: 3, question: "Node.js runs JavaScript using which engine?", options: ["SpiderMonkey", "Chakra", "V8", "JavaScriptCore"], answer: 2 },
    { id: 4, question: "Which command installs a package?", options: ["npm get", "npm install", "node add", "npm push"], answer: 1 },
  ],
  html: [
    { id: 1, question: "Which tag creates a hyperlink?", options: ["<link>", "<a>", "<href>", "<nav>"], answer: 1 },
    { id: 2, question: "Which tag is used for the largest heading?", options: ["<h6>", "<head>", "<h1>", "<header>"], answer: 2 },
    { id: 3, question: "Which attribute gives alternate text for an image?", options: ["title", "src", "alt", "name"], answer: 2 },
    { id: 4, question: "Which input type hides typed characters?", options: ["text", "hidden", "secret", "password"], answer: 3 },
  ],
};

// GET /api/topics -> list of topic names
app.get("/api/topics", (req, res) => {
  res.json(Object.keys(questionBank));
});

// GET /api/questions/:topic -> questions WITHOUT the answers
app.get("/api/questions/:topic", (req, res) => {
  const questions = questionBank[req.params.topic];
  if (!questions) return res.status(404).json({ error: "Topic not found" });
  res.json(questions.map(({ id, question, options }) => ({ id, question, options })));
});

// POST /api/submit  { topic, answers: { questionId: chosenIndex } } -> score
app.post("/api/submit", (req, res) => {
  const { topic, answers = {} } = req.body;
  const questions = questionBank[topic];
  if (!questions) return res.status(400).json({ error: "Invalid topic" });

  let score = 0;
  const review = questions.map((q) => {
    const chosen = answers[q.id];
    const correct = chosen === q.answer;
    if (correct) score++;
    return {
      question: q.question,
      yourAnswer: chosen === undefined ? "Not answered" : q.options[chosen],
      correctAnswer: q.options[q.answer],
      correct,
    };
  });

  res.json({ topic, score, total: questions.length, review });
});

const PORT = process.env.PORT || 3001;
app.listen(PORT, () => console.log(`Quiz server running at http://localhost:${PORT}`));
