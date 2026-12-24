async function api(path, method = "GET", data = null) {
  const options = { method, headers: {} };
  if (data !== null) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(data);
  }
  const response = await fetch(path, options);
  const result = await response.json();
  if (!response.ok) throw new Error(result.reason || result.status);
  return result;
}

function show(id, value) {
  document.getElementById(id).textContent =
    typeof value === "string" ? value : JSON.stringify(value, null, 2);
}

async function refresh() {
  try {
    const h = await api("/api/health");
    show("status", h.status);
    show("version", h.version);
    show("memory", h.memory.status);
    show("execution", "DISABLED");
    show("ai", h.orchestrator.agents.DEVELOPER);
    show("agents", h.orchestrator.agents);
  } catch (error) {
    show("status", "OFFLINE");
    show("agents", error.message);
  }
}

document.getElementById("refresh").onclick = refresh;

document.getElementById("taskForm").onsubmit = async event => {
  event.preventDefault();
  try {
    const result = await api("/api/tasks", "POST", {
      title: document.getElementById("taskTitle").value,
      description: document.getElementById("taskDescription").value,
      priority: document.getElementById("priority").value
    });
    show("taskResult", result);
  } catch (error) {
    show("taskResult", error.message);
  }
};

document.getElementById("saveMemory").onclick = async () => {
  try {
    show("memoryResult", await api("/api/memory", "POST", {
      content: document.getElementById("memoryInput").value
    }));
  } catch (error) {
    show("memoryResult", error.message);
  }
};

document.getElementById("recallMemory").onclick = async () => {
  try {
    show("memoryResult", await api("/api/memory/recall", "POST", {
      query: document.getElementById("recallInput").value
    }));
  } catch (error) {
    show("memoryResult", error.message);
  }
};

document.getElementById("runTest").onclick = async () => {
  try {
    show("testResult", await api("/api/self-test"));
  } catch (error) {
    show("testResult", error.message);
  }
};

document.getElementById("loadTasks").onclick = async () => {
  try {
    show("tasks", await api("/api/tasks"));
  } catch (error) {
    show("tasks", error.message);
  }
};

refresh();
