/* PortableWeb site: the header's theme switch. Cycles System -> Light -> Dark,
   remembered in this browser (localStorage "pweb-theme"). The early inline
   script in each page's <head> applies a saved choice before the page draws. */
(function () {
  var KEY = "pweb-theme", MODES = ["system", "light", "dark"];
  var ICON = {
    system: '<svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><rect x="1.5" y="2.5" width="13" height="9" rx="1.5" stroke="currentColor" stroke-width="1.3"/><path d="M5.5 14h5M8 11.5V14" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/></svg>',
    light: '<svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><circle cx="8" cy="8" r="3" stroke="currentColor" stroke-width="1.3"/><path d="M8 1v1.6M8 13.4V15M1 8h1.6M13.4 8H15M3 3l1.1 1.1M11.9 11.9L13 13M3 13l1.1-1.1M11.9 4.1L13 3" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/></svg>',
    dark: '<svg viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M13.5 9.6A5.6 5.6 0 016.4 2.5 5.6 5.6 0 1013.5 9.6z" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"/></svg>'
  };
  var LABEL = { system: "System", light: "Light", dark: "Dark" };
  function current() { try { var t = localStorage.getItem(KEY); return t === "light" || t === "dark" ? t : "system"; } catch (e) { return "system"; } }
  function apply(mode) {
    var root = document.documentElement;
    if (mode === "system") root.removeAttribute("data-theme"); else root.setAttribute("data-theme", mode);
    try { if (mode === "system") localStorage.removeItem(KEY); else localStorage.setItem(KEY, mode); } catch (e) {}
    var dark = mode === "dark" || (mode === "system" && window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches);
    document.querySelectorAll('meta[name="theme-color"]').forEach(function (m) { m.setAttribute("content", dark ? "#111112" : "#f7f7f8"); m.removeAttribute("media"); });
    document.querySelectorAll("[data-theme-toggle]").forEach(function (b) {
      b.innerHTML = ICON[mode] + "<span>" + LABEL[mode] + "</span>";
      b.setAttribute("aria-label", "Theme: " + LABEL[mode] + ". Click to change.");
      b.title = "Theme: " + LABEL[mode];
    });
  }
  function init() {
    apply(current());
    document.querySelectorAll("[data-theme-toggle]").forEach(function (b) {
      b.addEventListener("click", function () { apply(MODES[(MODES.indexOf(current()) + 1) % MODES.length]); });
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
