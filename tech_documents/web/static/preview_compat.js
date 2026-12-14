/* Missing local dependencies must not stop document editing or trigger a CDN
 * fallback. Never render unsanitized HTML when DOMPurify is absent. */
(function () {
  "use strict";
  const escapeHtml = value => String(value ?? "")
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  const missing = !window.marked || !window.DOMPurify || !window.mermaid ||
    !window.renderMathInElement || !window.jspdf?.jsPDF;
  if (!window.marked || !window.DOMPurify) {
    // If either parser or sanitizer is unavailable, render only escaped text.
    window.marked = { setOptions() {}, parse: value => `<pre>${escapeHtml(value)}</pre>` };
    if (!window.DOMPurify) {
      // All callers, including raw notebook HTML/SVG output, must escape input.
      window.marked.parse = value => String(value ?? "");
      window.DOMPurify = { sanitize: value => `<pre>${escapeHtml(value)}</pre>` };
    }
  }
  if (!window.mermaid) {
    window.mermaid = {
      initialize() {},
      async render() { throw new Error("Mermaid preview requires the local browser assets."); },
    };
  }
  const notice = document.getElementById("previewAssetNotice");
  if (notice) notice.hidden = !missing;
}());
