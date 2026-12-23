/* Editorial micro-animation controller for Pabu on the home page.
 * Keeps the illustration calm and print-like at rest, with organic randomized
 * blinks, occasional quiet ear flicks / tail settles, and a friendly reaction
 * on hover or click. Respects prefers-reduced-motion and pauses in hidden tabs.
 */
(function () {
  var stage = document.querySelector(".pabu-stage");
  if (!stage) return;

  var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var head = stage.querySelector(".pabu-head-group");
  var tail = stage.querySelector(".pabu-tail");
  var earL = stage.querySelector(".pabu-ear-l");
  var earR = stage.querySelector(".pabu-ear-r");
  var blinkHalf = stage.querySelector(".pabu-blink-half");
  var blinkClosed = stage.querySelector(".pabu-blink-closed");

  if (!head || !tail || !earL || !earR || !blinkHalf || !blinkClosed) return;

  var blinkTimer = null;
  var idleTimer = null;
  var isBlinking = false;
  var isHappy = false;
  var isHovering = false;
  var activeClassTimers = [];

  function later(fn, ms) {
    var id = window.setTimeout(fn, ms);
    activeClassTimers.push(id);
    return id;
  }

  function rand(min, max) {
    return min + Math.random() * (max - min);
  }

  function setEyes(state) {
    blinkHalf.style.opacity = state === "half" ? "1" : "0";
    blinkClosed.style.opacity = state === "closed" ? "1" : "0";
  }

  function doBlink(doubleChance) {
    if (isBlinking || isHappy || document.hidden) return;
    isBlinking = true;
    setEyes("half");
    later(function () {
      if (isHappy) return;
      setEyes("closed");
      later(function () {
        if (isHappy) return;
        setEyes("half");
        later(function () {
          if (!isHappy) setEyes("open");
          isBlinking = false;
          if (doubleChance && Math.random() < doubleChance && !isHappy && !document.hidden) {
            later(function () {
              doBlink(0);
            }, 135);
          }
        }, 48);
      }, 115);
    }, 42);
  }

  function triggerAnim(el, cls, durationMs) {
    el.classList.remove(cls);
    // Force reflow so re-triggering the same class restarts cleanly
    void el.offsetWidth;
    el.classList.add(cls);
    later(function () {
      el.classList.remove(cls);
    }, durationMs);
  }

  function scheduleBlink() {
    window.clearTimeout(blinkTimer);
    if (reduced) return;
    blinkTimer = window.setTimeout(function () {
      doBlink(0.26);
      scheduleBlink();
    }, rand(4200, 7600));
  }

  function scheduleIdle() {
    window.clearTimeout(idleTimer);
    if (reduced) return;
    idleTimer = window.setTimeout(function () {
      if (!document.hidden && !isHovering && !isHappy) {
        var r = Math.random();
        if (r < 0.42) {
          // Subtle single ear twitch
          if (Math.random() < 0.55) {
            triggerAnim(earR, "pabu-twitch-r", 480);
          } else {
            triggerAnim(earL, "pabu-twitch-l", 480);
          }
        } else if (r < 0.74) {
          // Quiet lazy tail settle
          triggerAnim(tail, "pabu-tail-settle", 1650);
        } else {
          // Gentle curious micro head-tilt + subtle ear perk
          triggerAnim(head, "pabu-head-glance", 2600);
          later(function () {
            triggerAnim(earR, "pabu-twitch-r", 480);
          }, 220);
        }
      }
      scheduleIdle();
    }, rand(7200, 12500));
  }

  // Friendly hover reaction (calm curious head tilt + ear perk + gentle tail swish)
  stage.addEventListener("mouseenter", function () {
    isHovering = true;
    if (reduced) return;
    head.classList.remove("pabu-head-glance");
    stage.classList.add("is-hovering");
    triggerAnim(tail, "pabu-tail-swish", 1100);
    if (Math.random() < 0.5) {
      later(function () {
        doBlink(0);
      }, 160);
    }
  });

  stage.addEventListener("mouseleave", function () {
    isHovering = false;
    stage.classList.remove("is-hovering");
  });

  // Super-friendly click / tap Easter egg: warm happy closed-eye smile + cheerful tail wag!
  function playHappyGreeting() {
    if (isHappy) return;
    isHappy = true;
    isBlinking = false;
    head.classList.remove("pabu-head-glance");
    stage.classList.add("is-happy");
    setEyes("half");
    triggerAnim(tail, "pabu-tail-wag", 1150);
    triggerAnim(earL, "pabu-ear-perk-l", 620);
    triggerAnim(earR, "pabu-ear-perk-r", 620);
    later(function () {
      setEyes("closed");
      later(function () {
        setEyes("half");
        later(function () {
          setEyes("open");
          stage.classList.remove("is-happy");
          isHappy = false;
        }, 55);
      }, 420);
    }, 45);
  }

  stage.addEventListener("click", playHappyGreeting);
  stage.addEventListener("keydown", function (e) {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      playHappyGreeting();
    }
  });

  document.addEventListener("visibilitychange", function () {
    if (document.hidden) {
      window.clearTimeout(blinkTimer);
      window.clearTimeout(idleTimer);
    } else if (!reduced) {
      scheduleBlink();
      scheduleIdle();
    }
  });

  // Kick off gentle organic idle timers after initial calm pause
  if (!reduced) {
    blinkTimer = window.setTimeout(function () {
      doBlink(0.2);
      scheduleBlink();
    }, rand(2800, 4400));
    scheduleIdle();
  }
})();
