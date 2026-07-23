"use strict";

const SEARCH_TERM_MIN_LENGTH = 1;
const SEARCH_TERM_MAX_LENGTH = 100;

// Positive allowlist: Unicode letters/marks/numbers plus punctuation useful in searches.
const ALLOWED_SEARCH_CHARACTERS = /^[\p{L}\p{M}\p{N} .,'_+#&()/-]+$/u;
const FORBIDDEN_CONTROL_CHARACTERS = /[\p{Cc}\p{Cf}]/u;

/**
 * Normalizes and validates an untrusted search term.
 * Client-side validation is for early feedback; a backend must repeat these checks.
 *
 * @param {unknown} value untrusted input value
 * @returns {{valid: true, value: string} | {valid: false, error: string}}
 */
function validateSearchTerm(value) {
  if (typeof value !== "string") {
    return { valid: false, error: "The search term must be text." };
  }

  const canonicalValue = value.normalize("NFKC");

  if (FORBIDDEN_CONTROL_CHARACTERS.test(canonicalValue)) {
    return {
      valid: false,
      error: "Use only letters, numbers, spaces, and common search punctuation."
    };
  }

  const normalizedValue = canonicalValue.trim().replace(/ +/gu, " ");

  if (normalizedValue.length < SEARCH_TERM_MIN_LENGTH) {
    return { valid: false, error: "Enter a search term." };
  }

  if (normalizedValue.length > SEARCH_TERM_MAX_LENGTH) {
    return {
      valid: false,
      error: `Use no more than ${SEARCH_TERM_MAX_LENGTH} characters.`
    };
  }

  if (
    !ALLOWED_SEARCH_CHARACTERS.test(normalizedValue)
  ) {
    return {
      valid: false,
      error: "Use only letters, numbers, spaces, and common search punctuation."
    };
  }

  return { valid: true, value: normalizedValue };
}

function showStatus(message, type) {
  const status = document.querySelector("#search-status");
  status.className = `status ${type}`;
  status.textContent = message;
}

async function handleSearchSubmit(event) {
  event.preventDefault();

  const searchInput = document.querySelector("#search-term");
  const result = validateSearchTerm(searchInput.value);

  if (!result.valid) {
    searchInput.setAttribute("aria-invalid", "true");
    showStatus(result.error, "error");
    searchInput.focus();
    return;
  }

  try {
    const response = await fetch("/api/search", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ term: result.value })
    });
    const payload = await response.json();

    if (!response.ok) {
      searchInput.setAttribute("aria-invalid", "true");
      showStatus(payload.error || "The server rejected the search term.", "error");
      return;
    }

    searchInput.value = payload.term;
    searchInput.setAttribute("aria-invalid", "false");

    // textContent safely treats the server-validated value as text, not executable HTML.
    showStatus(`Search term accepted: ${payload.term}`, "success");
  } catch {
    showStatus("The search service is temporarily unavailable.", "error");
  }
}

document.querySelector(".search-form").addEventListener("submit", handleSearchSubmit);
