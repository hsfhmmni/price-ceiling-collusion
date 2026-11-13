// Page navigation (F1-F5, number keys 1-5, links) and the light/dark theme toggle.
// Pages are sections shown one at a time; the address bar keeps the page name
// (for example #live), so a link opens the right page and Back works.
(function () {
  "use strict";

  var PAGES = ["story", "live", "replay", "results", "info"];
  var DEFAULT_PAGE = "story";
  var KEYS = { F1: "story", F2: "live", F3: "replay", F4: "results", F5: "info",
               "1": "story", "2": "live", "3": "replay", "4": "results", "5": "info" };

  // ------------------------------------------------------------ pages
  function pageFromHash() {
    var name = (location.hash || "").replace("#", "");
    return PAGES.indexOf(name) >= 0 ? name : DEFAULT_PAGE;
  }

  function showPage(name, moveFocus) {
    PAGES.forEach(function (p) {
      var section = document.getElementById("page-" + p);
      if (section) section.hidden = p !== name;
    });
    document.querySelectorAll(".fkeys a").forEach(function (a) {
      if (a.dataset.page === name) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
    var section = document.getElementById("page-" + name);
    document.title = (section ? section.dataset.title + " · " : "") + "Price Ceiling Simulator";
    if (moveFocus) document.getElementById("main").focus({ preventScroll: true });
    window.scrollTo(0, 0);
  }

  function goTo(name) {
    if (location.hash !== "#" + name) location.hash = name;   // triggers hashchange
    else showPage(name, true);
  }

  window.addEventListener("hashchange", function () { showPage(pageFromHash(), true); });

  document.addEventListener("keydown", function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    var t = e.target;
    var typing = t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA" || t.tagName === "SELECT" || t.isContentEditable);
    if (typing) return;
    var page = KEYS[e.key];
    if (!page) return;
    e.preventDefault();   // stops the browser's own F1 (help) and F5 (reload)
    goTo(page);
  });

  // ------------------------------------------------------------ theme
  var toggle = document.querySelector(".theme-toggle");

  function applyTheme(theme) {
    document.documentElement.dataset.theme = theme;
    var other = theme === "dark" ? "light" : "dark";
    toggle.textContent = other.toUpperCase();
    toggle.setAttribute("aria-label", "Switch to " + other + " theme");
  }

  toggle.addEventListener("click", function () {
    var next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    applyTheme(next);
    try { localStorage.setItem("pcs-theme", next); } catch (e) { /* private mode: theme just isn't remembered */ }
  });

  applyTheme(document.documentElement.dataset.theme === "light" ? "light" : "dark");
  showPage(pageFromHash(), false);
})();
