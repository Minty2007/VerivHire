/**
 * VerivHire — Background Service Worker
 * ========================================
 * Registers the right-click "Check with VerivHire" context menu item on
 * selected text, sends the selection to the backend API, and stores the
 * latest result so popup.js can display it.
 *
 * STATUS: Functional against a LOCAL backend (http://localhost:5000).
 * Before real use, API_BASE_URL below needs to point at the deployed
 * backend from Member 1's work (Weeks 14-20 in the roadmap) instead of
 * localhost. Left as a single constant specifically so that's a one-line
 * change, not a rewrite.
 */

const API_BASE_URL = "http://localhost:5000"; // TODO: replace with deployed backend URL

chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: "verivhire-check-selection",
    title: 'Check with VerivHire',
    contexts: ["selection"],
  });
});

chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId !== "verivhire-check-selection") return;

  const selectedText = info.selectionText || "";
  if (!selectedText.trim()) return;

  // Store a "checking..." placeholder immediately so the popup can show
  // a loading state if the user opens it right after clicking.
  await chrome.storage.local.set({
    verivhireLastResult: { status: "checking", text: selectedText },
  });

  try {
    const response = await fetch(`${API_BASE_URL}/check-message`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: selectedText, channel: "browser_selection" }),
    });

    if (!response.ok) {
      throw new Error(`Backend returned status ${response.status}`);
    }

    const data = await response.json();

    await chrome.storage.local.set({
      verivhireLastResult: {
        status: "done",
        text: selectedText,
        verdict: data.combined_verdict,
        riskScore: data.rule_engine.risk_score,
        flags: data.rule_engine.matched_flags,
      },
    });

    // Badge on the extension icon gives an at-a-glance signal without
    // requiring the user to open the popup.
    const badgeColor = data.combined_verdict === "LIKELY_SCAM" ? "#c0392b"
      : data.combined_verdict === "SUSPICIOUS" ? "#e0a800"
      : "#2e7d32";
    const badgeText = data.combined_verdict === "LIKELY_SCAM" ? "!"
      : data.combined_verdict === "SUSPICIOUS" ? "?"
      : "OK";
    chrome.action.setBadgeBackgroundColor({ color: badgeColor });
    chrome.action.setBadgeText({ text: badgeText });

  } catch (err) {
    // Most likely cause during development: the local Flask server isn't
    // running, or API_BASE_URL still points at localhost after deployment.
    await chrome.storage.local.set({
      verivhireLastResult: {
        status: "error",
        text: selectedText,
        error: "Could not reach the VerivHire backend. Is it running at " + API_BASE_URL + "?",
      },
    });
    chrome.action.setBadgeBackgroundColor({ color: "#888888" });
    chrome.action.setBadgeText({ text: "×" });
  }
});
