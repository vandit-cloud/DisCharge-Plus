const topic = new URLSearchParams(location.search).get("topic");
const form = document.getElementById("quizForm");
document.getElementById("title").textContent = `${topic.toUpperCase()} Quiz`;

let questions = [];

// 1. Fetch the questions for the chosen topic from the backend
fetch(`/api/questions/${topic}`)
  .then((res) => res.json())
  .then((data) => {
    questions = data;
    form.innerHTML =
      data
        .map((q, i) => `
          <div class="question">
            <p><b>Q${i + 1}.</b> ${escapeHtml(q.question)}</p>
            ${q.options
              .map((opt, j) => `<label><input type="radio" name="q${q.id}" value="${j}"> ${escapeHtml(opt)}</label>`)
              .join("")}
          </div>`)
        .join("") + `<button type="submit" class="btn">Submit Answers</button>`;
  });

function escapeHtml(text) {
  return text.replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

// 2. Send the chosen options to the backend, which calculates the score
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const answers = {};
  questions.forEach((q) => {
    const checked = form.querySelector(`input[name="q${q.id}"]:checked`);
    if (checked) answers[q.id] = Number(checked.value);
  });

  if (Object.keys(answers).length < questions.length) {
    document.getElementById("error").textContent = "Please answer all the questions.";
    return;
  }

  const res = await fetch("/api/submit", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ topic, answers }),
  });
  const result = await res.json();

  // 3. Show the score on a separate page
  sessionStorage.setItem("result", JSON.stringify(result));
  location.href = "result.html";
});
