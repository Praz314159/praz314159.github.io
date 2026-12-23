/* Tufte-style margin sidenotes & annotations for essays.
 * - Wide desktop (>= 1180px): aligns every numbered sidenote with its callout
 *   line and every block marginnote with the top of its annotated paragraph,
 *   nudging stacked notes apart and clearing wide breakout figures.
 * - Narrow / mobile (< 1180px): toggles numbered sidenotes cleanly inline;
 *   block marginnotes stay visible in-flow directly after their paragraph.
 */
(function () {
  var article = document.querySelector("article");
  if (!article) return;

  var notes = Array.prototype.slice.call(
    article.querySelectorAll(".sidenote, aside.marginnote")
  );
  if (!notes.length) return;

  var WIDE = window.matchMedia("(min-width: 1180px)");
  var GAP = 18;
  var FIG_PAD = 16;
  var footer = article.querySelector(".essay-footer");
  var baseFooterMarginTop = null;

  function clearDesktopLayout() {
    notes.forEach(function (n) {
      n.style.top = "";
    });
    if (footer && baseFooterMarginTop !== null) {
      footer.style.marginTop = "";
    }
  }

  function layoutDesktop() {
    if (!WIDE.matches) {
      clearDesktopLayout();
      return;
    }

    if (footer) {
      if (baseFooterMarginTop === null) {
        baseFooterMarginTop = parseFloat(window.getComputedStyle(footer).marginTop) || 80;
      }
      footer.style.marginTop = baseFooterMarginTop + "px";
    }

    var artRect = article.getBoundingClientRect();

    // Identify wide breakout figures (TikZ diagrams, interactive panels) whose right
    // edge extends past the centered text column into the right margin.
    var obstacles = [];
    var figs = article.querySelectorAll("figure");
    for (var i = 0; i < figs.length; i++) {
      var fr = figs[i].getBoundingClientRect();
      if (fr.right > artRect.right - 2 && fr.height > 0) {
        obstacles.push({
          top: fr.top - artRect.top - FIG_PAD,
          bottom: fr.bottom - artRect.top + FIG_PAD
        });
      }
    }

    var cursor = 0;
    var maxBottom = 0;

    for (var j = 0; j < notes.length; j++) {
      var note = notes[j];
      var desiredTop = 0;

      if (note.classList.contains("sidenote")) {
        var wrap = note.parentElement;
        var ref = wrap ? wrap.querySelector(".sidenote-ref") : null;
        if (ref) {
          desiredTop = ref.getBoundingClientRect().top - artRect.top - 2;
        }
      } else {
        // Block <aside class="marginnote">: align to the top of its preceding annotated block
        var anchor = note.previousElementSibling;
        while (anchor && anchor.matches("aside.marginnote")) {
          anchor = anchor.previousElementSibling;
        }
        if (!anchor || anchor.tagName === "HR" || anchor.tagName === "HEADER") {
          anchor = note.nextElementSibling;
        }
        if (anchor) {
          desiredTop = anchor.getBoundingClientRect().top - artRect.top + 2;
        }
      }

      var y = Math.max(desiredTop, cursor);
      var h = note.offsetHeight;

      // Clear any wide breakout figure blocking the right margin
      var moved = true;
      while (moved) {
        moved = false;
        for (var k = 0; k < obstacles.length; k++) {
          var ob = obstacles[k];
          if (y < ob.bottom && y + h > ob.top) {
            y = ob.bottom;
            moved = true;
          }
        }
      }

      note.style.top = Math.round(y) + "px";
      cursor = y + h + GAP;
      if (y + h > maxBottom) maxBottom = y + h;
    }

    // Ensure the footer sits cleanly below the lowest margin note
    if (footer) {
      var footerTop = footer.offsetTop;
      if (maxBottom > footerTop - 16) {
        footer.style.marginTop = Math.ceil(baseFooterMarginTop + (maxBottom - footerTop) + 32) + "px";
      }
    }
  }

  // Wire callout buttons: toggle inline on narrow screens, subtle pulse/highlight on desktop
  var refs = article.querySelectorAll(".sidenote-ref");
  for (var r = 0; r < refs.length; r++) {
    (function (btn) {
      var targetId = btn.getAttribute("aria-controls");
      var note = targetId ? document.getElementById(targetId) : null;
      if (!note) return;

      btn.addEventListener("click", function () {
        if (!WIDE.matches) {
          var open = note.classList.toggle("is-open");
          btn.setAttribute("aria-expanded", open ? "true" : "false");
          btn.classList.toggle("is-active", open);
        } else {
          // On desktop, gently spotlight the margin note (and scroll if pushed below fold)
          note.classList.add("is-highlighted");
          btn.classList.add("is-highlighted");
          var rect = note.getBoundingClientRect();
          if (rect.bottom > window.innerHeight || rect.top < 0) {
            note.scrollIntoView({ behavior: "smooth", block: "center" });
          }
          window.setTimeout(function () {
            note.classList.remove("is-highlighted");
            btn.classList.remove("is-highlighted");
          }, 1400);
        }
      });

      btn.addEventListener("mouseenter", function () {
        if (!WIDE.matches) return;
        note.classList.add("is-highlighted");
        btn.classList.add("is-highlighted");
      });
      btn.addEventListener("mouseleave", function () {
        note.classList.remove("is-highlighted");
        btn.classList.remove("is-highlighted");
      });
      note.addEventListener("mouseenter", function () {
        if (!WIDE.matches) return;
        note.classList.add("is-highlighted");
        btn.classList.add("is-highlighted");
      });
      note.addEventListener("mouseleave", function () {
        note.classList.remove("is-highlighted");
        btn.classList.remove("is-highlighted");
      });
    })(refs[r]);
  }

  // Run layout after DOM, webfonts, images, and resizes
  var rafId = null;
  function scheduleLayout() {
    if (rafId) window.cancelAnimationFrame(rafId);
    rafId = window.requestAnimationFrame(function () {
      rafId = null;
      layoutDesktop();
    });
  }

  scheduleLayout();
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(scheduleLayout);
  }
  window.addEventListener("load", scheduleLayout);
  window.addEventListener("resize", scheduleLayout);
  if (WIDE.addEventListener) {
    WIDE.addEventListener("change", function () {
      if (WIDE.matches) {
        // Close mobile inline toggles when expanding to desktop
        for (var i = 0; i < refs.length; i++) {
          refs[i].setAttribute("aria-expanded", "false");
          refs[i].classList.remove("is-active");
        }
        notes.forEach(function (n) { n.classList.remove("is-open"); });
      }
      scheduleLayout();
    });
  }
  if (typeof ResizeObserver === "function") {
    new ResizeObserver(scheduleLayout).observe(article);
  }
})();
