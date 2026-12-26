/* The recorded runs on the landing page. Plays once when it comes into view, scanner then gate,
   and stops on the result. It can be paused and replayed. With "reduce motion" set, each run
   shows its result at once. */
(function () {
  "use strict";
  var stage = document.getElementById("stage");
  if (!stage || !window.IntersectionObserver) return;
  var play = stage.querySelector(".stage-play");
  var tabs = [].slice.call(stage.querySelectorAll(".stage-tab"));
  var acts = [].slice.call(stage.querySelectorAll(".act"));
  var still = matchMedia("(prefers-reduced-motion: reduce)");

  // each run: how long a step stays, and what is said while it does
  var runs = acts.map(function (act) {
    var say = act.querySelector(".stage-say");
    return { act: act, say: say, last: say.textContent, steps: JSON.parse(act.dataset.steps) };
  });
  var run = 0, step = 0, timer = 0, playing = false, auto = true;

  function draw(jump) {
    stage.classList.toggle("jump", !!jump);
    runs.forEach(function (r, i) { r.act.classList.toggle("live", i === run); });
    tabs.forEach(function (t, i) { t.setAttribute("aria-pressed", String(i === run)); });
    runs[run].act.querySelectorAll("[data-at]").forEach(function (el) {
      el.classList.toggle("on", step >= Number(el.dataset.at));
    });
    var s = runs[run].steps[step];
    runs[run].say.textContent = (s && s[1]) || runs[run].last;
    if (jump) void stage.offsetWidth;
    stage.classList.remove("jump");
  }
  function label() {
    var end = !playing && step >= runs[run].steps.length;
    var text = playing ? "Pause" : end ? "Replay" : "Play";
    play.querySelector("span").textContent = text;
    play.querySelector("path").setAttribute("d", playing ? "M3 1h3v12H3zM8 1h3v12H8z" : "M3 1l9 6-9 6z");
  }
  function tick() {
    clearTimeout(timer);
    if (!playing) return;
    var steps = runs[run].steps;
    if (step >= steps.length) {
      if (auto && run + 1 < runs.length) {
        timer = setTimeout(function () { show(run + 1, 0); tick(); }, 3200);
      } else { playing = false; auto = false; label(); }
      return;
    }
    timer = setTimeout(function () { step += 1; draw(); tick(); }, steps[step][0]);
  }
  function show(i, at) { run = i; step = at; draw(true); label(); }
  function start(on) { playing = on; label(); tick(); }

  stage.classList.add("js");
  tabs.forEach(function (t, i) {
    t.addEventListener("click", function () {
      auto = false;
      show(i, still.matches ? runs[i].steps.length : 0);
      start(!still.matches);
    });
  });
  play.addEventListener("click", function () {
    if (playing) return start(false);
    if (step >= runs[run].steps.length) show(run, 0);
    start(true);
  });
  if (still.matches) {
    play.hidden = true;
    show(0, runs[0].steps.length);
    return;
  }
  show(0, 0);
  new IntersectionObserver(function (seen, watch) {
    if (!seen[0].isIntersecting) return;
    watch.disconnect();
    if (auto && !playing) start(true);
  }, { threshold: 0.35 }).observe(stage);
})();
