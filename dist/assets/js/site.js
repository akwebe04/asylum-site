/* The Asylum — site behaviour (no dependencies) */
(function () {
  "use strict";
  var doc = document.documentElement;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* header shadow on scroll + mobile sticky CTA */
  var header = document.querySelector(".site-header");
  var sticky = document.querySelector(".sticky-cta");
  function onScroll() {
    var y = window.scrollY;
    if (header) header.classList.toggle("is-scrolled", y > 8);
    if (sticky) sticky.classList.toggle("is-visible", y > 640 && !doc.classList.contains("menu-open"));
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* desktop dropdowns: click/keyboard toggle (hover handled in CSS) */
  document.querySelectorAll(".has-sub").forEach(function (li) {
    var btn = li.querySelector(".nav-toggle");
    if (!btn) return;
    btn.addEventListener("click", function () {
      var open = !li.classList.contains("is-open");
      document.querySelectorAll(".has-sub.is-open").forEach(function (o) {
        o.classList.remove("is-open");
        o.querySelector(".nav-toggle").setAttribute("aria-expanded", "false");
      });
      li.classList.toggle("is-open", open);
      btn.setAttribute("aria-expanded", String(open));
    });
    li.addEventListener("keydown", function (e) {
      if (e.key === "Escape") { li.classList.remove("is-open"); btn.setAttribute("aria-expanded", "false"); btn.focus(); }
    });
  });
  document.addEventListener("click", function (e) {
    if (!e.target.closest(".has-sub")) {
      document.querySelectorAll(".has-sub.is-open").forEach(function (o) {
        o.classList.remove("is-open");
        o.querySelector(".nav-toggle").setAttribute("aria-expanded", "false");
      });
    }
  });

  /* mobile menu */
  var menuBtn = document.querySelector(".menu-btn");
  var menu = document.getElementById("mobile-menu");
  function setMenu(open) {
    doc.classList.toggle("menu-open", open);
    menuBtn.setAttribute("aria-expanded", String(open));
    menuBtn.querySelector(".label").textContent = open ? "Close" : "Menu";
    if (menu) menu.inert = !open;
    onScroll();
  }
  if (menuBtn && menu) {
    menu.inert = true;
    menuBtn.addEventListener("click", function () { setMenu(!doc.classList.contains("menu-open")); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && doc.classList.contains("menu-open")) { setMenu(false); menuBtn.focus(); } });
    window.matchMedia("(min-width: 1081px)").addEventListener("change", function (m) { if (m.matches) setMenu(false); });
  }

  /* reveal on scroll */
  var revealEls = document.querySelectorAll(".reveal, .reveal-stagger");
  if (!reduce && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add("is-in"); });
  }

  /* homepage hero video: muted loop, pausable, no autoplay for reduced motion,
     paused while off screen to save battery */
  var hv = document.querySelector("[data-hero-video]");
  var desktopMq = window.matchMedia("(min-width: 861px)");
  if (hv && !desktopMq.matches) {
    // phones show the photo hero; start the video only if the window grows to desktop size
    var onGrow = function (m) { if (m.matches) { desktopMq.removeEventListener("change", onGrow); initHeroVideo(); } };
    desktopMq.addEventListener("change", onGrow);
  } else if (hv) {
    initHeroVideo();
  }
  function initHeroVideo() {
    var video = hv.querySelector("video");
    video.poster = video.dataset.poster;
    video.src = video.dataset.src;
    video.preload = "auto";
    desktopMq.addEventListener("change", function (m) { if (!m.matches && !video.paused) video.pause(); });
    var toggle = hv.querySelector(".hero-video__toggle");
    var useEl = toggle.querySelector("use");
    var userPaused = window.matchMedia("(prefers-reduced-motion: reduce)").matches ||
      (navigator.connection && navigator.connection.saveData);
    function render() {
      var playing = !video.paused;
      toggle.setAttribute("aria-pressed", String(!playing));
      toggle.setAttribute("aria-label", playing ? "Pause background video" : "Play background video");
      useEl.setAttribute("href", playing ? "#i-pause" : "#i-play");
    }
    var inView = true;
    function play() {
      var p = video.play();
      if (p && p.catch) p.catch(function () {
        render();
        // first play() can be rejected while the file is still loading; try again once it can play
        video.addEventListener("canplay", function once() {
          video.removeEventListener("canplay", once);
          if (!userPaused && inView && video.paused) video.play().catch(render);
        });
      });
    }
    video.addEventListener("play", render);
    video.addEventListener("pause", render);
    video.addEventListener("playing", function () { hv.classList.add("is-playing"); });
    toggle.addEventListener("click", function () {
      if (video.paused) { userPaused = false; play(); } else { userPaused = true; video.pause(); }
    });
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          inView = en.isIntersecting;
          if (en.isIntersecting && !userPaused) play();
          else if (!en.isIntersecting && !video.paused) video.pause();
        });
      }, { threshold: 0.15 }).observe(hv);
    }
    if (!userPaused) play();
    render();
  }

  /* reviews: on phones show 4, then "Show more reviews" reveals the rest */
  var moreBtn = document.querySelector("[data-reviews-more]");
  var reviewWall = document.querySelector("[data-reviews]");
  if (moreBtn && reviewWall) {
    moreBtn.addEventListener("click", function () {
      var open = !reviewWall.classList.contains("is-expanded");
      reviewWall.classList.toggle("is-expanded", open);
      moreBtn.setAttribute("aria-expanded", String(open));
      moreBtn.textContent = open ? "Show fewer reviews" : "Show more reviews";
      if (!open) reviewWall.scrollIntoView({ block: "start" });
    });
  }

  /* lightbox */
  var lb = document.getElementById("lightbox");
  if (lb && typeof lb.showModal === "function") {
    var lbImg = lb.querySelector("img");
    var lbCap = lb.querySelector("figcaption");
    var lbCount = lb.querySelector(".lb-count");
    var set = [], idx = 0, opener = null;
    function show(i) {
      idx = (i + set.length) % set.length;
      var a = set[idx];
      var img = a.querySelector("img");
      lbImg.src = a.getAttribute("href");
      lbImg.alt = img ? img.alt : "";
      lbCap.textContent = img ? img.alt : "";
      lbCount.textContent = (idx + 1) + " / " + set.length;
    }
    document.addEventListener("click", function (e) {
      var a = e.target.closest("[data-lightbox]");
      if (!a) return;
      e.preventDefault();
      var group = a.closest("[data-gallery]") || document;
      set = Array.prototype.filter.call(group.querySelectorAll("[data-lightbox]"), function (el) { return !el.hidden; });
      opener = a;
      show(set.indexOf(a));
      lb.showModal();
    });
    lb.querySelector(".lb-close").addEventListener("click", function () { lb.close(); });
    lb.querySelector(".lb-prev").addEventListener("click", function () { show(idx - 1); });
    lb.querySelector(".lb-next").addEventListener("click", function () { show(idx + 1); });
    lb.addEventListener("click", function (e) { if (e.target === lb) lb.close(); });
    lb.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") show(idx - 1);
      if (e.key === "ArrowRight") show(idx + 1);
    });
    var tx = null;
    lb.addEventListener("touchstart", function (e) { tx = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener("touchend", function (e) {
      if (tx === null) return;
      var dx = e.changedTouches[0].clientX - tx;
      if (Math.abs(dx) > 50) show(idx + (dx < 0 ? 1 : -1));
      tx = null;
    });
    lb.addEventListener("close", function () { lbImg.removeAttribute("src"); if (opener) opener.focus(); });
  }

  /* portfolio filters */
  var filters = document.querySelector("[data-filters]");
  if (filters) {
    var items = document.querySelectorAll("[data-gallery] [data-tags]");
    function applyFilter(chip) {
      filters.querySelectorAll(".chip").forEach(function (c) { c.setAttribute("aria-pressed", String(c === chip)); });
      var f = chip.dataset.filter;
      items.forEach(function (it) { it.hidden = f !== "all" && it.dataset.tags.split(" ").indexOf(f) === -1; });
    }
    filters.addEventListener("click", function (e) {
      var chip = e.target.closest(".chip");
      if (!chip) return;
      applyFilter(chip);
      var url = new URL(window.location.href);
      if (chip.dataset.filter === "all") url.searchParams.delete("filter"); else url.searchParams.set("filter", chip.dataset.filter);
      history.replaceState(null, "", url);
    });
    var initial = new URLSearchParams(window.location.search).get("filter");
    var initialChip = initial && filters.querySelector('.chip[data-filter="' + initial.replace(/[^a-z]/g, "") + '"]');
    if (initialChip) applyFilter(initialChip);
  }

  /* contact form: sends through Web3Forms to the studio inbox. Without an access key
     (or if the service is unreachable) it falls back to the visitor's email app. */
  var form = document.querySelector("[data-contact-form]");
  if (form) {
    var status = form.querySelector(".form-status");
    var submitBtn = form.querySelector('button[type="submit"]');
    var submitHTML = submitBtn.innerHTML;
    var success = document.querySelector("[data-form-success]");
    var to = form.dataset.to;
    var setStatus = function (html, isError) {
      status.innerHTML = html;
      status.classList.toggle("is-error", !!isError);
    };
    var mailtoFallback = function (d, name) {
      var body = d.get("message") + "\n\n" + name + "\n" + d.get("email");
      window.location.href = "mailto:" + to + "?subject=" + encodeURIComponent("Website question from " + name) + "&body=" + encodeURIComponent(body);
      setStatus("Opening your email app. If nothing happens, email <a href=\"mailto:" + to + "\">" + to + "</a> directly.");
    };
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;
      var d = new FormData(form);
      if (d.get("botcheck")) return; // spam trap ticked: silently ignore
      var name = (d.get("first") + " " + (d.get("last") || "")).trim();
      if (!form.dataset.key) { mailtoFallback(d, name); return; }

      submitBtn.disabled = true;
      submitBtn.textContent = "Sending…";
      setStatus("");
      fetch(form.dataset.endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify({
          access_key: form.dataset.key,
          subject: "Website message from " + name,
          from_name: "The Asylum website",
          name: name,
          email: d.get("email"),
          replyto: d.get("email"),
          message: d.get("message")
        })
      }).then(function (r) { return r.json().catch(function () { return {}; }); })
        .then(function (res) {
          if (!res.success) throw new Error(res.message || "send failed");
          form.hidden = true;
          success.querySelector("[data-success-email]").textContent = d.get("email");
          success.hidden = false;
          success.focus();
        })
        .catch(function () {
          submitBtn.disabled = false;
          submitBtn.innerHTML = submitHTML;
          setStatus("Your message didn't send. Please try again, or email us at <a href=\"mailto:" + to + "\">" + to + "</a>.", true);
        });
    });
  }

  /* The Heard signup: adds the email to Square via /api/subscribe. If Square isn't
     connected (or the API is unreachable) it emails the signup to the studio inbox
     through Web3Forms instead, so nobody is lost. */
  var HEARD_KEY = "asylum-heard";
  var heardGet = function () { try { return JSON.parse(localStorage.getItem(HEARD_KEY)) || {}; } catch (e) { return {}; } };
  var heardSet = function (v) { try { localStorage.setItem(HEARD_KEY, JSON.stringify(v)); } catch (e) {} };
  var postJSON = function (url, data) {
    return fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(data)
    }).then(function (r) { return r.json().catch(function () { return {}; }); });
  };
  Array.prototype.forEach.call(document.querySelectorAll("[data-heard-form]"), function (heard) {
    var hStatus = heard.querySelector(".form-status");
    var hBtn = heard.querySelector('button[type="submit"]');
    var hBtnHTML = hBtn.innerHTML;
    var hSuccess = heard.closest("[data-heard]").querySelector("[data-heard-success]");
    heard.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!heard.reportValidity()) return;
      var d = new FormData(heard);
      if (d.get("botcheck")) return;
      var first = (d.get("first") || "").trim();
      var email = (d.get("email") || "").trim();
      hBtn.disabled = true;
      hBtn.textContent = "Joining…";
      hStatus.textContent = "";
      hStatus.classList.remove("is-error");
      var fallback = function () {
        if (!heard.dataset.key) throw new Error("no fallback");
        return postJSON(heard.dataset.fallback, {
          access_key: heard.dataset.key,
          subject: "New member of The Heard: " + email,
          from_name: "The Asylum website",
          name: first || "(no name given)",
          email: email,
          message: (first || "Someone") + " joined The Heard from the website.\n\nEmail: " + email + "\n\nAdd them to your Square email list."
        }).then(function (res) { if (!res.success) throw new Error("fallback failed"); });
      };
      postJSON(heard.dataset.endpoint, { first: first, email: email })
        .then(function (res) { if (!res.ok) return fallback(); }, fallback)
        .then(function () {
          heardSet({ joined: Date.now() });
          heard.hidden = true;
          hSuccess.hidden = false;
          hSuccess.focus();
        })
        .catch(function () {
          hBtn.disabled = false;
          hBtn.innerHTML = hBtnHTML;
          hStatus.textContent = "That didn't go through. Please try again in a moment.";
          hStatus.classList.add("is-error");
        });
    });
  });

  /* The Heard pop-up: opens once, 8 seconds into a visit. Never shown again after a
     signup, and not for 30 days after someone closes it. Not opened while the visitor
     is typing in a form or has another dialog open. */
  var pop = document.getElementById("heard-pop");
  if (pop && typeof pop.showModal === "function") {
    var st = heardGet();
    var DAY = 864e5;
    var snoozed = st.joined || (st.closed && Date.now() - st.closed < 30 * DAY);
    var closePop = function () {
      if (!heardGet().joined) heardSet({ closed: Date.now() });
      pop.close();
    };
    Array.prototype.forEach.call(pop.querySelectorAll("[data-heard-close]"), function (b) {
      b.addEventListener("click", closePop);
    });
    pop.addEventListener("cancel", function (e) { e.preventDefault(); closePop(); });
    pop.addEventListener("click", function (e) { if (e.target === pop) closePop(); }); // backdrop
    if (!snoozed) {
      setTimeout(function () {
        var busy = document.activeElement && /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName);
        if (busy || document.querySelector("dialog[open]") || heardGet().joined) return;
        pop.showModal();
        heardSet({ closed: Date.now() }); // seen once; reopen only after 30 days
      }, 8000);
    }
  }
})();
