async function api(path, method="GET", data=null) {
    const options = {method, headers:{}};
    if (data !== null) {
        options.headers["Content-Type"] = "application/json";
        options.body = JSON.stringify(data);
    }
    const response = await fetch(path, options);
    const result = await response.json();
    if (!response.ok) throw new Error(result.status || "REQUEST_FAILED");
    return result;
}

function show(id, value) {
    document.getElementById(id).textContent =
        typeof value === "string" ? value : JSON.stringify(value, null, 2);
}

async function refresh() {
    try { show("health", await api("/api/health")); }
    catch (error) { show("health", error.message); }
}

async function saveMemory() {
    try {
        show("memoryResult", await api("/api/memory", "POST", {
            content: document.getElementById("memory").value
        }));
    } catch (error) { show("memoryResult", error.message); }
}

async function recallMemory() {
    try {
        show("memoryResult", await api("/api/memory/recall", "POST", {
            query: document.getElementById("query").value
        }));
    } catch (error) { show("memoryResult", error.message); }
}

async function createWorkflow() {
    try {
        show("workflow", await api("/api/workflow", "POST", {
            title: document.getElementById("title").value,
            description: document.getElementById("description").value
        }));
    } catch (error) { show("workflow", error.message); }
}

async function selfTest() {
    try { show("test", await api("/api/self-test")); }
    catch (error) { show("test", error.message); }
}

refresh();
