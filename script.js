const shortenBtn = document.getElementById("shortenBtn");
const longUrlInput = document.getElementById("longUrl");
const customCodeInput = document.getElementById("customCode");
const resultBox = document.getElementById("result");
const shortLinkEl = document.getElementById("shortLink");
const statsLine = document.getElementById("statsLine");
const errorBox = document.getElementById("errorBox");
const copyBtn = document.getElementById("copyBtn");
const historyBody = document.getElementById("historyBody");

async function shortenUrl() {
  const url = longUrlInput.value.trim();
  const customCode = customCodeInput.value.trim();

  errorBox.classList.add("hidden");
  resultBox.classList.add("hidden");

  if (!url) {
    showError("Please enter a URL first.");
    return;
  }

  shortenBtn.disabled = true;
  shortenBtn.textContent = "Shortening...";

  try {
    const response = await fetch("/api/shorten", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url, custom_code: customCode }),
    });

    const data = await response.json();

    if (!response.ok) {
      showError(data.error || "Something went wrong.");
      return;
    }

    shortLinkEl.href = data.short_url;
    shortLinkEl.textContent = data.short_url;
    statsLine.textContent = data.note ? data.note : "Ready to share.";
    resultBox.classList.remove("hidden");

    longUrlInput.value = "";
    customCodeInput.value = "";

    loadHistory();
  } catch (err) {
    showError("Could not reach the server. Is it running?");
  } finally {
    shortenBtn.disabled = false;
    shortenBtn.textContent = "Shorten it";
  }
}

function showError(message) {
  errorBox.textContent = message;
  errorBox.classList.remove("hidden");
}

copyBtn.addEventListener("click", () => {
  navigator.clipboard.writeText(shortLinkEl.href).then(() => {
    copyBtn.textContent = "Copied!";
    setTimeout(() => (copyBtn.textContent = "Copy"), 1500);
  });
});

async function loadHistory() {
  try {
    const response = await fetch("/api/urls");
    const urls = await response.json();

    historyBody.innerHTML = "";

    urls.slice(0, 10).forEach((item) => {
      const row = document.createElement("tr");
      row.innerHTML = `
        <td>${item.short_code}</td>
        <td>${item.original_url}</td>
        <td>${item.clicks}</td>
      `;
      historyBody.appendChild(row);
    });
  } catch (err) {
    console.error("Failed to load history", err);
  }
}

shortenBtn.addEventListener("click", shortenUrl);
longUrlInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") shortenUrl();
});

loadHistory();
