// app.js
// Web page for the task API. Text from the API is always inserted with
// textContent, so it cannot be executed as HTML.

const tasksElement = document.querySelector("#tasks");
const weeksElement = document.querySelector("#weeks");
const messageElement = document.querySelector("#message");
const form = document.querySelector("#task-form");
let selectedWeek = null;

function element(tag, text = "", className = "") {
  const node = document.createElement(tag);
  node.textContent = text;
  node.className = className;
  return node;
}

function showMessage(text, isError = false) {
  messageElement.textContent = text;
  messageElement.className = isError ? "error" : "";
}

async function api(method, path, body) {
  const options = { method };
  if (body !== undefined) {
    options.headers = { "Content-Type": "application/json" };
    options.body = JSON.stringify(body);
  }
  const response = await fetch(path, options);
  if (response.status === 204) return null;
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = Array.isArray(data.detail)
      ? data.detail.map((item) => item.msg).join(", ")
      : data.detail;
    throw new Error(detail || `HTTP ${response.status}`);
  }
  return data;
}

// Create a button that shows errors and cannot be clicked twice
function actionButton(text, action, className = "") {
  const button = element("button", text, className);
  button.type = "button";
  button.addEventListener("click", async () => {
    button.disabled = true;
    try {
      await action(button);
    } catch (error) {
      showMessage(`Error: ${error.message}`, true);
    } finally {
      button.disabled = false;
    }
  });
  return button;
}

function checkbox(text, checked) {
  const label = element("label");
  const input = element("input");
  input.type = "checkbox";
  input.checked = checked;
  label.append(input, element("span", text));
  return { label, input };
}

async function loadProgress() {
  const weeks = await api("GET", "/progress");
  const total = weeks.reduce((sum, week) => sum + week.total, 0);
  const completed = weeks.reduce((sum, week) => sum + week.completed, 0);
  document.querySelector("#summary").textContent =
    `${completed} of ${total} tasks completed`;

  weeksElement.replaceChildren(...weeks.map((week) => {
    const button = actionButton("", async () => {
      selectedWeek = selectedWeek === week.week ? null : week.week;
      await refresh();
    });
    button.title = week.topic;
    button.setAttribute("aria-pressed", String(selectedWeek === week.week));
    button.append(
      element("strong", `Week ${week.week}`),
      element("span", `${week.completed} / ${week.total} done`),
    );
    return button;
  }));
}

function renderSteps(container, task, steps) {
  container.replaceChildren(...steps.map((step) => {
    const source = step.source === "ai" ? " (AI suggestion, accepted)" : "";
    const { label, input } = checkbox(step.text + source, step.done);
    input.addEventListener("change", async () => {
      try {
        await api("PUT", `/tasks/${task.id}/steps/${step.id}`, {
          done: input.checked,
        });
      } catch (error) {
        input.checked = !input.checked;
        showMessage(`Error: ${error.message}`, true);
      }
    });
    return label;
  }));
}

// Suggestions are only shown. They are saved after a person selects them.
function renderSuggestions(container, stepsElement, task, result) {
  const choices = result.steps.map((text) => checkbox(text, false));
  const save = actionButton("Add selected steps", async () => {
    const steps = result.steps
      .filter((_, index) => choices[index].input.checked)
      .map((text) => ({ text, source: "ai" }));
    if (steps.length === 0) {
      showMessage("Select at least one step first.", true);
      return;
    }
    const saved = await api("POST", `/tasks/${task.id}/steps`, steps);
    renderSteps(stepsElement, task, saved);
    container.replaceChildren();
    showMessage("The selected steps were added.");
  }, "primary");
  const discard = actionButton("Discard", async () => {
    container.replaceChildren();
  });

  const box = element("div", "", "suggestions steps");
  const actions = element("div", "", "actions");
  actions.append(save, discard);
  box.append(
    element("p", `Suggestions from ${result.model}. Select what is useful.`),
    ...choices.map((choice) => choice.label),
    actions,
  );
  container.replaceChildren(box);
}

function taskActions(task, suggestionsElement, stepsElement) {
  const path = `/tasks/${task.id}`;
  const actions = element("div", "", "actions");

  if (!task.done) {
    if (task.ai_model && !task.reviewed) {
      actions.append(actionButton("Mark as reviewed", async () => {
        await api("POST", `${path}/review`);
        showMessage("The review was recorded.");
        await refresh();
      }));
    }
    actions.append(
      actionButton("Complete", async () => {
        await api("POST", `${path}/complete`);
        showMessage("The task was completed.");
        await refresh();
      }, "primary"),
      actionButton("Suggest steps", async (button) => {
        button.textContent = "Waiting for the AI model...";
        try {
          const result = await api("POST", `${path}/suggestions`);
          renderSuggestions(suggestionsElement, stepsElement, task, result);
          showMessage("");
        } finally {
          button.textContent = "Suggest steps";
        }
      }),
    );
  }

  // The second click confirms the deletion
  let confirmed = false;
  actions.append(actionButton("Delete", async (button) => {
    if (!confirmed) {
      confirmed = true;
      button.textContent = "Confirm deletion";
      return;
    }
    await api("DELETE", path);
    showMessage("The task was deleted.");
    await refresh();
  }, "danger"));
  return actions;
}

async function renderTask(task) {
  const item = element("li", "", task.done ? "done" : "");
  const stepsElement = element("div", "", "steps");
  const suggestionsElement = element("div");
  item.append(
    element("h3", task.title),
    element("p", `Week ${task.week}, ${task.type}`, "details"),
  );
  if (task.ai_model) {
    const text = task.reviewed ? "reviewed by a person" : "review required";
    const className = task.reviewed ? "badge" : "badge waiting";
    item.append(element("span", `${task.ai_model}: ${text}`, className));
  }
  item.append(
    stepsElement,
    suggestionsElement,
    taskActions(task, suggestionsElement, stepsElement),
  );
  renderSteps(stepsElement, task, await api("GET", `/tasks/${task.id}/steps`));
  return item;
}

async function refresh() {
  const query = selectedWeek ? `&week=${selectedWeek}` : "";
  const [tasks] = await Promise.all([
    api("GET", `/tasks?limit=100${query}`),
    loadProgress(),
  ]);
  const items = await Promise.all(tasks.map(renderTask));
  tasksElement.replaceChildren(...items);
  if (items.length === 0) {
    tasksElement.append(element("li", "No tasks yet."));
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const values = Object.fromEntries(new FormData(form));
  values.week = Number(values.week);
  values.ai_model = values.ai_model || null;
  try {
    const task = await api("POST", "/tasks", values);
    form.elements.title.value = "";
    showMessage(`"${task.title}" was added.`);
    await refresh();
  } catch (error) {
    showMessage(`Error: ${error.message}`, true);
  }
});

for (let week = 1; week <= 8; week += 1) {
  form.elements.week.append(new Option(`Week ${week}`, week));
}
refresh().catch((error) => showMessage(`Error: ${error.message}`, true));
