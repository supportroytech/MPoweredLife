/* M Powered Life: menus, testimonial sliders, scroll reveal, contact form. */
(function () {
  "use strict";
  var doc = document.documentElement;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- mobile menu */
  var toggle = document.querySelector(".menu-toggle");
  if (toggle) {
    toggle.addEventListener("click", function () {
      var open = document.body.classList.toggle("menu-open");
      toggle.setAttribute("aria-expanded", String(open));
    });
  }

  /* ---------- dropdowns: click/tap to open, Escape and outside click to close */
  var subs = Array.prototype.slice.call(document.querySelectorAll(".has-sub"));
  function closeAll(except) {
    subs.forEach(function (li) {
      if (li === except) return;
      li.classList.remove("open");
      li.querySelector(".sub-toggle").setAttribute("aria-expanded", "false");
    });
  }
  subs.forEach(function (li) {
    var btn = li.querySelector(".sub-toggle");
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      var open = !li.classList.contains("open");
      closeAll(li);
      li.classList.toggle("open", open);
      btn.setAttribute("aria-expanded", String(open));
    });
  });
  document.addEventListener("click", function (e) {
    if (!e.target.closest(".has-sub")) closeAll();
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var openLi = document.querySelector(".has-sub.open");
    closeAll();
    if (openLi) openLi.querySelector(".sub-toggle").focus();
  });

  /* ---------- testimonial sliders */
  var PAUSE = '<svg viewBox="0 0 10 10" aria-hidden="true"><path d="M3.5 2.5v5M6.5 2.5v5" stroke="currentColor"/></svg>';
  var PLAY = '<svg viewBox="0 0 10 10" aria-hidden="true"><path d="M3.5 2.3 7.6 5 3.5 7.7z" fill="currentColor"/></svg>';
  Array.prototype.forEach.call(document.querySelectorAll("[data-slider]"), function (el) {
    var slides = el.querySelectorAll(".slides img");
    var pauseBtn = el.querySelector("[data-pause]");
    var i = 0, timer = null, playing = !reduce;
    function show(n) {
      slides[i].hidden = true;
      i = (n + slides.length) % slides.length;
      slides[i].hidden = false;
    }
    function start() { stop(); if (playing) timer = setInterval(function () { show(i + 1); }, 6000); }
    function stop() { if (timer) clearInterval(timer); timer = null; }
    function setPlaying(p) {
      playing = p;
      pauseBtn.innerHTML = p ? PAUSE : PLAY;
      pauseBtn.setAttribute("aria-label", p ? "Pause slideshow" : "Play slideshow");
      p ? start() : stop();
    }
    el.querySelector("[data-prev]").addEventListener("click", function () { show(i - 1); start(); });
    el.querySelector("[data-next]").addEventListener("click", function () { show(i + 1); start(); });
    pauseBtn.addEventListener("click", function () { setPlaying(!playing); });
    el.addEventListener("mouseenter", stop);
    el.addEventListener("mouseleave", start);
    el.addEventListener("focusin", stop);
    // swipe on touch screens
    var x0 = null;
    el.addEventListener("touchstart", function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    el.addEventListener("touchend", function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0;
      if (Math.abs(dx) > 40) { show(dx < 0 ? i + 1 : i - 1); start(); }
      x0 = null;
    });
    setPlaying(playing);
  });

  /* ---------- homepage hero slideshow */
  var hero = document.querySelector("[data-hero-slideshow]");
  if (hero) {
    var heroSlides = hero.querySelectorAll(".hero-slide");
    var heroIndex = 0;
    if (!reduce && heroSlides.length > 1) {
      setInterval(function () {
        heroSlides[heroIndex].classList.remove("is-on");
        heroIndex = (heroIndex + 1) % heroSlides.length;
        heroSlides[heroIndex].classList.add("is-on");
      }, 5000);
    }
  }

  /* ---------- featured testimonials cycle */
  var cycle = document.querySelector("[data-review-cycle]");
  if (cycle) {
    var slides = cycle.querySelectorAll("[data-review-slide]");
    var idx = 0;
    var cycleTimer = null;
    function showSlide(n) {
      slides[idx].classList.remove("is-on");
      idx = (n + slides.length) % slides.length;
      slides[idx].classList.add("is-on");
    }
    function startCycle() {
      if (reduce || slides.length < 2) return;
      stopCycle();
      cycleTimer = setInterval(function () { showSlide(idx + 1); }, 7000);
    }
    function stopCycle() {
      if (cycleTimer) clearInterval(cycleTimer);
      cycleTimer = null;
    }
    cycle.addEventListener("mouseenter", stopCycle);
    cycle.addEventListener("mouseleave", startCycle);
    startCycle();
  }

  /* ---------- reveal on scroll */
  var reveals = document.querySelectorAll(".reveal");
  if (!reduce && "IntersectionObserver" in window && reveals.length) {
    doc.classList.add("reveal-ready");
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px" });
    Array.prototype.forEach.call(reveals, function (r) { io.observe(r); });
  }

  /* ---------- retreat gallery: a few thumbs at a time, one large photo on click */
  var gallery = document.querySelector("[data-gallery]");
  if (gallery) {
    var restNode = document.getElementById("gallery-rest");
    var rest = [];
    try { rest = JSON.parse(restNode ? restNode.textContent : "[]"); } catch (err) { rest = []; }
    var more = document.querySelector("[data-more]");
    var dialog = document.querySelector(".lightbox");
    var full = dialog.querySelector("img");
    function openPhoto(src, alt) {
      full.alt = alt || "";
      full.src = src;
      if (!dialog.open) dialog.showModal();
    }
    function bindShot(button) {
      button.addEventListener("click", function () {
        var img = button.querySelector("img");
        openPhoto(button.getAttribute("data-full"), img ? img.alt : "");
      });
    }
    Array.prototype.forEach.call(gallery.querySelectorAll(".shot"), bindShot);
    function addShot(item) {
      var li = document.createElement("li");
      var button = document.createElement("button");
      button.type = "button";
      button.className = "shot";
      button.setAttribute("data-full", item.f);
      var img = document.createElement("img");
      img.src = item.t;
      img.alt = item.alt || "";
      img.loading = "lazy";
      img.decoding = "async";
      if (item.tw) img.width = item.tw;
      if (item.th) img.height = item.th;
      button.appendChild(img);
      bindShot(button);
      li.appendChild(button);
      gallery.appendChild(li);
    }
    if (more) {
      more.addEventListener("click", function () {
        rest.splice(0, 12).forEach(addShot);
        if (!rest.length) more.hidden = true;
      });
    }
    dialog.addEventListener("click", function (event) {
      if (event.target === dialog) dialog.close();
    });
    dialog.addEventListener("close", function () {
      full.removeAttribute("src");
    });
  }

  /* ---------- contact form: open an email draft */
  var form = document.querySelector(".contact-form");
  if (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;
      var f = form.elements;
      var sr = document.documentElement.lang === "sr";
      var name = (f.first.value + " " + f.last.value).trim();
      var subject = f.subject.value.trim() || (sr ? "Poruka od " : "Message from ") + name;
      var body = f.message.value.trim() + "\n\n" + name + "\n" + f.email.value.trim();
      window.location.href = "mailto:" + form.getAttribute("data-mailto") +
        "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
      form.querySelector(".form-note").textContent = sr
        ? "Hvala. Trebalo bi da se otvori imejl sa spremnom porukom."
        : "Thank you. Your email app should open with your message ready to send.";
    });
  }
})();
