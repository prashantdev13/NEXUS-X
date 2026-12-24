"use strict";

async function api(path, method = "GET", data = null) {
    const options = {method, headers: {}};

    if (data !== null) {
        options.headers["Content-Type"] = "application/json";
        options.body = JSON.stringify(data);
    }

    const response = await fetch(path, options);
    const result = await response.json();

    if (!response.ok) {
        throw new Error(result.status || "REQUEST_FAILED");
    }

    return result;
}

function show(id, value) {
    const element = document.getElementById(id);
    element.textContent = typeof value === "string"
        ? value
        : JSON.stringify(value, null, 2);
}

async function runAction(outputId, action) {
    try {
        show(outputId, await action());
    } catch (error) {
        show(outputId, "ERROR: " + error.message);
    }
}

function refreshAll() {
    return runAction("health", () => api("/api/health"));
}

function loadAI() {
    return runAction("ai", () => api("/api/ai/status"));
}

function runSelfTest() {
    return runAction("test", () => api("/api/self-test"));
}

function saveMemory() {
    const content = document.getElementById("memory").value.trim();
    const category = document.getElementById("category").value.trim();
    const tags = document.getElementById("tags").value
        .split(",").map(x => x.trim()).filter(Boolean);

    if (!content) {
        show("memoryResult", "Enter memory content first.");
        return;
    }

    return runAction("memoryResult", () =>
        api("/api/memory", "POST", {content, category, tags})
    );
}

function recallMemory() {
    const query = document.getElementById("query").value.trim();

    return runAction("memoryResult", () =>
        api("/api/memory/recall", "POST", {query})
    );
}

function createWorkflow() {
    const title = document.getElementById("title").value.trim();
    const description = document.getElementById("description").value.trim();

    if (!title || !description) {
        show("workflow", "Enter both title and description.");
        return;
    }

    return runAction("workflow", () =>
        api("/api/workflow", "POST", {title, description})
    );
}

function inspectSecurity() {
    const content = document.getElementById("securityContent").value;

    if (!content.trim()) {
        show("securityResult", "Enter content to inspect.");
        return;
    }

    return runAction("securityResult", () =>
        api("/api/security/inspect", "POST", {content})
    );
}

function prepareResearch() {
    const query = document.getElementById("researchQuery").value.trim();

    if (!query) {
        show("researchResult", "Enter a research topic.");
        return;
    }

    return runAction("researchResult", () =>
        api("/api/research/prepare", "POST", {query})
    );
}

refreshAll();
loadAI();
