const conversation = document.querySelector("#conversation");
const form = document.querySelector("#query-form");
const input = document.querySelector("#question");
const submitButton = document.querySelector("#submit-button");
const history = [];

function addMessage(role, content, className = "") {
  const message = document.createElement("div");
  message.className = `message ${role} ${className}`.trim();
  if (role === "assistant") {
    const label = document.createElement("span");
    label.className = "message-label";
    label.textContent = "QUERYCRAFT";
    message.append(label);
  }
  const body = document.createElement("div");
  body.textContent = content;
  message.append(body);
  conversation.append(message);
  conversation.scrollTop = conversation.scrollHeight;
  return message;
}

function addQueryResult(message, result) {
  const explanation = document.createElement("p");
  explanation.textContent = result.explanation || "Query completed.";
  message.append(explanation);

  const sql = document.createElement("pre");
  sql.className = "sql-block";
  sql.textContent = result.sql;
  message.append(sql);

  const summary = document.createElement("p");
  summary.className = "result-summary";
  summary.textContent = `${result.row_count} row${result.row_count === 1 ? "" : "s"} returned.`;
  message.append(summary);

  if (result.columns.length === 0) return;
  const wrapper = document.createElement("div");
  wrapper.className = "result-table-wrap";
  const table = document.createElement("table");
  table.className = "result-table";
  const head = document.createElement("tr");
  for (const column of result.columns) {
    const cell = document.createElement("th");
    cell.textContent = column;
    head.append(cell);
  }
  table.append(head);
  for (const row of result.rows) {
    const tr = document.createElement("tr");
    for (const column of result.columns) {
      const cell = document.createElement("td");
      const value = row[column];
      cell.textContent = value === null ? "NULL" : String(value);
      tr.append(cell);
    }
    table.append(tr);
  }
  wrapper.append(table);
  message.append(wrapper);
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = input.value.trim();
  if (!question) return;

  addMessage("user", question);
  submitButton.disabled = true;
  submitButton.textContent = "Thinking…";
  const historyBeforeQuestion = history.slice();
  history.push({ role: "user", content: question });

  try {
    const response = await fetch("/api/query", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, conversation_history: historyBeforeQuestion }),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.detail || "The request failed.");

    if (result.status === "clarification") {
      addMessage("assistant", result.clarification_question, "clarification");
      history.push({ role: "assistant", content: result.clarification_question });
    } else {
      const assistantMessage = addMessage("assistant", "");
      addQueryResult(assistantMessage, result);
      history.push({ role: "assistant", content: result.explanation || "Query completed." });
    }
    input.value = "";
  } catch (error) {
    addMessage("assistant", error.message, "error");
    history.pop();
  } finally {
    submitButton.disabled = false;
    submitButton.innerHTML = 'Ask <span aria-hidden="true">→</span>';
    input.focus();
  }
});

document.querySelector("#schema-button").addEventListener("click", async () => {
  const button = document.querySelector("#schema-button");
  button.disabled = true;
  try {
    const response = await fetch("/api/schema");
    const result = await response.json();
    if (!response.ok) throw new Error(result.detail || "Could not load the schema.");
    const summary = result.tables.map((table) => {
      const columns = table.columns.map((column) => column.name).join(", ");
      return `${table.schema_name}.${table.table_name}: ${columns}`;
    }).join("\n");
    addMessage("assistant", summary || "No tables were found in the allowed schemas.");
  } catch (error) {
    addMessage("assistant", error.message, "error");
  } finally {
    button.disabled = false;
  }
});

document.querySelector("#reset-button").addEventListener("click", () => {
  history.length = 0;
  conversation.replaceChildren();
  const welcome = document.createElement("div");
  welcome.className = "welcome-message";
  const sparkle = document.createElement("span");
  sparkle.className = "sparkle";
  sparkle.textContent = "✳";
  const text = document.createElement("p");
  text.append("Try asking something like ");
  const example = document.createElement("button");
  example.className = "example";
  example.type = "button";
  example.textContent = "“Which customers placed the most orders last month?”";
  text.append(example);
  welcome.append(sparkle, text);
  conversation.append(welcome);
});

conversation.addEventListener("click", (event) => {
  if (event.target.matches(".example")) {
    input.value = "Which customers placed the most orders last month?";
    input.focus();
  }
});
