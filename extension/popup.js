/**
 * VerivHire — Popup Script
 * ==========================
 * Reads the last check result from chrome.storage.local (written by
 * background.js when the user right-clicks selected text) and renders it.
 *
 * STATUS: Functional. Renders three states: checking / done / error.
 * Not yet built: a history view of past checks (would need a small
 * local list instead of a single "last result" — left as a TODO since
 * it's a nice-to-have, not part of the TRL 3 core deliverable).
 */

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

function render(result) {
  const content = document.getElementById("content");

  if (!result) {
    content.innerHTML = `<p class="empty-state">Select text on any page (WhatsApp Web, Gmail, a webpage), right-click, and choose "Check with VerivHire".</p>`;
    return;
  }

  if (result.status === "checking") {
    content.innerHTML = `<p class="empty-state">Checking selected text...</p>
      <div class="selected-text">${escapeHtml(result.text)}</div>`;
    return;
  }

  if (result.status === "error") {
    content.innerHTML = `<p class="error-state">${escapeHtml(result.error)}</p>
      <div class="selected-text">${escapeHtml(result.text)}</div>`;
    return;
  }

  // status === "done"
  const flagsHtml = (result.flags || [])
    .map(f => `<li>${escapeHtml(f.flag)} <span style="color:#999">(${escapeHtml(f.category)})</span></li>`)
    .join("");

  content.innerHTML = `
    <span class="verdict-badge verdict-${result.verdict}">${result.verdict.replace("_", " ")}</span>
    <div class="score-line">Risk score: ${result.riskScore} / 100</div>
    ${flagsHtml ? `<ul class="flags-list">${flagsHtml}</ul>` : `<p class="score-line">No red flags matched.</p>`}
    <div class="selected-text">${escapeHtml(result.text)}</div>
  `;
}

// Load whatever was last stored, and re-render live if it changes while
// the popup is open (e.g., user right-clicks a new selection).
chrome.storage.local.get("verivhireLastResult", (data) => {
  render(data.verivhireLastResult);
});

chrome.storage.onChanged.addListener((changes, area) => {
  if (area === "local" && changes.verivhireLastResult) {
    render(changes.verivhireLastResult.newValue);
  }
});
