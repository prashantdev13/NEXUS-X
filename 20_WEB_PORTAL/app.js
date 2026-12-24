const connection = document.getElementById("connection");
const runtimeStatus = document.getElementById("runtimeStatus");
const memoryStatus = document.getElementById("memoryStatus");
const securityStatus = document.getElementById("securityStatus");
const executionStatus = document.getElementById("executionStatus");
const testResults = document.getElementById("testResults");

async function request(path) {
    const response = await fetch(path, {
        method: "GET",
        cache: "no-store",
        headers: { "Accept": "application/json" }
    });

    if (!response.ok) {
        throw new Error("HTTP " + response.status);
    }

    return await response.json();
}

async function refreshSystem() {
    connection.textContent = "Checking...";
    connection.style.color = "#91a4bd";

    try {
        const data = await request("/api/health");

        connection.textContent = "CONNECTED";
        connection.style.color = "#54e5ae";

        runtimeStatus.textContent = data.runtime_version || "Unknown";
        memoryStatus.textContent = data.memory_version || "Unknown";
        securityStatus.textContent = data.security_version || "Unknown";

        executionStatus.textContent =
            data.execution_allowed === false ? "DISABLED" : "CHECK";

    } catch (error) {
        connection.textContent = "OFFLINE";
        connection.style.color = "#ff7777";

        runtimeStatus.textContent = "Offline";
        memoryStatus.textContent = "Offline";
        securityStatus.textContent = "Offline";
        executionStatus.textContent = "Protected";
    }
}

async function runTests() {
    testResults.textContent = "Running system tests...";

    try {
        const report = await request("/api/self-test");

        testResults.textContent = JSON.stringify({
            status: report.status,
            version: report.version,
            base_runtime: report.base_runtime,
            memory_integration: report.memory_integration,
            execution_allowed: report.execution_allowed
        }, null, 2);

    } catch (error) {
        testResults.textContent = "Test request failed: " + error.message;
    }
}

document.getElementById("refreshBtn")
    .addEventListener("click", refreshSystem);

document.getElementById("testBtn")
    .addEventListener("click", runTests);

refreshSystem();
