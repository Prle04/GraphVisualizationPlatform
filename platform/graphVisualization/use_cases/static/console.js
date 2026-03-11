document.addEventListener("DOMContentLoaded", () => {

    const toggleBtn = document.getElementById("toggleConsole");
    const consoleBox = document.getElementById("console");
    const cliInput = document.getElementById("cliInput");
    const cliSubmit = document.getElementById("cliSubmit");
    const consoleContent = document.getElementById("consoleContent");

    let commandHistory = [];
    let historyIndex = -1;

    const savedHistory = sessionStorage.getItem("cli_history");
    if (savedHistory && consoleContent) {
        consoleContent.innerHTML = savedHistory;
    }

    if (toggleBtn && consoleBox) {
        toggleBtn.addEventListener("click", () => {
            consoleBox.classList.toggle("collapsed");
            toggleBtn.textContent = consoleBox.classList.contains("collapsed") ? "▲" : "▼";
        });
    }

    function appendOutput(command, output) {

        const html = `<span class="prompt-echo">$ ${command}</span><br>
                      <span class="prompt-output">${output.replace(/\n/g, '<br>')}</span><br>`;

        const line = document.createElement("div");
        line.innerHTML = html;

        consoleContent.appendChild(line);
        consoleContent.scrollTop = consoleContent.scrollHeight;

        const history = sessionStorage.getItem("cli_history") || "";
        sessionStorage.setItem("cli_history", history + html);
    }

    function submitCommand() {

        const command = cliInput.value.trim();
        if (!command) return;

        commandHistory.push(command);
        historyIndex = commandHistory.length;

        fetch(window.CLI_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/x-www-form-urlencoded",
                "X-CSRFToken": window.CSRF_TOKEN
            },
            body: `command=${encodeURIComponent(command)}`
        })
        .then(res => res.json())
        .then(data => {

            if (data.clear_console) {
                consoleContent.innerHTML = "";
                sessionStorage.removeItem("cli_history");
                cliInput.value = "";
                return;
            }

            appendOutput(command, data.output);

            if (data.reload) {
                location.reload();
                return;
            }

            cliInput.value = "";

        })
        .catch(err => appendOutput(command, "Error: " + err));
    }

    if (cliSubmit) {
        cliSubmit.addEventListener("click", submitCommand);
    }

    if (cliInput) {

        cliInput.addEventListener("keydown", (e) => {

            if (e.key === "Enter") {
                submitCommand();
            }

            if (e.key === "ArrowUp") {

                if (historyIndex > 0) {
                    historyIndex--;
                    cliInput.value = commandHistory[historyIndex];
                }

                e.preventDefault();
            }

            if (e.key === "ArrowDown") {

                if (historyIndex < commandHistory.length - 1) {
                    historyIndex++;
                    cliInput.value = commandHistory[historyIndex];
                } else {
                    cliInput.value = "";
                }

                e.preventDefault();
            }

        });

    }

    /* Wikipedia loading */

    const wikiForm = document.getElementById("wikiForm");
    const wikiLoading = document.getElementById("wikiLoading");

    if (wikiForm && wikiLoading) {
        wikiForm.addEventListener("submit", () => {
            wikiLoading.style.display = "inline";
        });
    }

});