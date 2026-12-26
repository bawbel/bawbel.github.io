/* bawbel.io: theme switch, menu, copy buttons and page navigation. No library, no
   request to any other host. Every page reads without it; copy buttons are added
   here so that none is shown where it cannot work. */
(function () {
  "use strict";
  var root = document.documentElement;
  var SVG = "http://www.w3.org/2000/svg";

  function icon(name) {
    var svg = document.createElementNS(SVG, "svg");
    svg.setAttribute("class", "i");
    svg.setAttribute("aria-hidden", "true");
    var use = document.createElementNS(SVG, "use");
    use.setAttribute("href", "/assets/icons.svg#" + name);
    svg.appendChild(use);
    return svg;
  }

  // theme and menu
  var theme = document.getElementById("themeBtn");
  function nameTheme() {
    theme.setAttribute("aria-label", root.dataset.theme === "dark" ? "Switch to light theme" : "Switch to dark theme");
  }
  nameTheme();
  theme.addEventListener("click", function () {
    root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
    nameTheme();
    try { localStorage.setItem("bawbel-theme", root.dataset.theme); } catch (e) { /* not kept, still switched */ }
  });
  var menu = document.getElementById("menuBtn");
  menu.addEventListener("click", function () {
    menu.setAttribute("aria-expanded", document.getElementById("nav").classList.toggle("open"));
  });

  // copy
  var live = document.createElement("div");
  live.className = "sr";
  live.setAttribute("aria-live", "polite");
  document.body.appendChild(live);

  function select(node) {
    var range = document.createRange();
    range.selectNodeContents(node);
    var sel = getSelection();
    sel.removeAllRanges();
    sel.addRange(range);
  }
  function show(btn, name, text, said) {
    btn.replaceChildren(icon(name));
    var label = document.createElement("span");
    label.textContent = text;
    btn.appendChild(label);
    live.textContent = said || "";
  }
  function wire(btn, node, what) {
    var timer;
    btn.type = "button";
    btn.setAttribute("aria-label", "Copy " + what);
    show(btn, "copy", "Copy");
    btn.addEventListener("click", function () {
      function done(ok) {
        clearTimeout(timer);
        btn.classList.toggle("done", ok);
        if (ok) show(btn, "check", "Copied", "Copied");
        else { select(node); show(btn, "copy", "Selected", "Text selected. Use your keyboard to copy it."); }
        timer = setTimeout(function () { btn.classList.remove("done"); show(btn, "copy", "Copy"); }, 1800);
      }
      if (!navigator.clipboard) return done(false);
      navigator.clipboard.writeText(node.textContent).then(function () { done(true); }, function () { done(false); });
    });
  }
  function add(parent, node, what) {
    var btn = document.createElement("button");
    btn.className = "copy";
    wire(btn, node, what);
    parent.appendChild(btn);
  }
  document.querySelectorAll("[data-copy]").forEach(function (b) {
    wire(b, document.getElementById(b.dataset.copy), "command");
  });
  document.querySelectorAll("[data-copy-all]").forEach(function (box) {
    var head = box.querySelector(".code-head");
    add(head, box.querySelector("pre"), head.textContent.trim());
  });
  document.querySelectorAll("[data-copy-lines] li").forEach(function (li) {
    var code = li.querySelector("code");
    add(li, code, "command: " + code.textContent);
  });

  // commands wrap between words, not at the hyphens inside an option
  document.querySelectorAll(".cmds code, .install code").forEach(function (code) {
    if (code.children.length) return;
    code.replaceChildren.apply(code, code.textContent.split(/( +)/).map(function (part) {
      if (!part.trim()) return part;
      var word = document.createElement("span");
      word.className = "word";
      word.textContent = part;
      return word;
    }));
  });

  // docs pages: a link on each heading, the current section in the list, a list that starts closed on phones
  var toc = document.getElementById("toc");
  if (!toc) return;
  document.querySelectorAll("article h2[id]").forEach(function (h) {
    var a = document.createElement("a");
    a.className = "anchor";
    a.href = "#" + h.id;
    a.setAttribute("aria-label", "Link to " + h.textContent);
    a.appendChild(icon("link"));
    h.appendChild(a);
  });
  var narrow = matchMedia("(max-width:56.25em)");
  function fit() { toc.open = !narrow.matches; }
  fit();
  narrow.addEventListener("change", fit);
  var links = Array.prototype.slice.call(toc.querySelectorAll("a"));
  var targets = links.map(function (a) { return document.getElementById(a.hash.slice(1)); });
  links.forEach(function (a) { a.addEventListener("click", function () { if (narrow.matches) toc.open = false; }); });
  var queued = false;
  function mark() {
    queued = false;
    var at = 0;
    targets.forEach(function (t, i) { if (t && t.getBoundingClientRect().top < 130) at = i; });
    if (innerHeight + scrollY >= document.body.scrollHeight - 4) at = links.length - 1;
    links.forEach(function (a, i) { if (i === at) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
  }
  addEventListener("scroll", function () { if (!queued) { queued = true; requestAnimationFrame(mark); } }, { passive: true });
  mark();
})();
