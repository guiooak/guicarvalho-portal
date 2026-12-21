/*
 * The only script of the static copy of guicarvalho.com.br. It stands in for
 * jQuery, bootstrap.js and the theme's script.js:
 *  - Bootstrap 3 collapse toggles (mobile menu, header search box)
 *  - the back-to-top button
 *  - search, over assets/search-index.js (no server)
 *  - newsletter and contact forms, which have no backend any more
 */
(function () {
  "use strict";
  var root = document.documentElement.getAttribute("data-root") || "";

  // Collapse toggles: Bootstrap 3 shows a .collapse element when it has .in
  document.addEventListener("click", function (e) {
    var btn = e.target.closest('[data-toggle="collapse"]');
    if (!btn) return;
    e.preventDefault();
    var target = document.querySelector(btn.getAttribute("data-target") || btn.getAttribute("href"));
    if (!target) return;
    var open = target.classList.toggle("in");
    btn.classList.toggle("collapsed", !open);
    btn.setAttribute("aria-expanded", open ? "true" : "false");
    if (open) {
      var input = target.querySelector("input");
      if (input) input.focus();
    }
  });

  // Back to top
  var top = document.querySelector("a.back-to-top");
  if (top) {
    var onScroll = function () {
      top.style.display = window.scrollY > 200 ? "block" : "none";
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
    top.addEventListener("click", function (e) {
      e.preventDefault();
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }

  // Forms that used to post to WordPress
  function notice(form, text) {
    var box = form.parentNode.querySelector(".megs_enqtran_sub, .wpcf7-response-output");
    if (!box) {
      box = document.createElement("div");
      form.appendChild(box);
    }
    box.className += " alert alert-warning";
    box.style.display = "block";
    box.textContent = text;
  }
  document.addEventListener("submit", function (e) {
    var form = e.target;
    if (form.matches(".enqtran-send-mail")) {
      e.preventDefault();
      notice(form, "Este é um arquivo estático do blog: o boletim não aceita novas inscrições.");
    } else if (form.matches(".wpcf7-form")) {
      e.preventDefault();
      notice(form, "Este é um arquivo estático do blog: o formulário de contato está desativado.");
    }
  });

  // Search page
  var results = document.getElementById("legacy-search-results");
  if (!results || !window.LEGACY_SEARCH_INDEX) return;

  var fold = function (s) {
    return (s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  };
  var esc = function (s) {
    var d = document.createElement("div");
    d.textContent = s;
    return d.innerHTML;
  };
  var months = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
    "agosto", "setembro", "outubro", "novembro", "dezembro"];
  var longDate = function (iso) {
    var p = iso.split("-");
    return p.length === 3 ? +p[2] + " de " + months[+p[1] - 1] + " de " + p[0] : "";
  };

  var term = new URLSearchParams(location.search).get("s") || "";
  document.getElementById("legacy-search-term").textContent = term;
  document.querySelectorAll('input[name="s"]').forEach(function (i) { i.value = term; });
  document.title = (term ? term + " - " : "") + "Busca - Gui Carvalho Blog";

  var words = fold(term).split(/\s+/).filter(Boolean);
  var hits = window.LEGACY_SEARCH_INDEX.filter(function (p) {
    var hay = fold(p.title + " " + p.text);
    return words.every(function (w) { return hay.indexOf(w) !== -1; });
  });

  if (!hits.length) {
    results.innerHTML = '<div class="col-md-12"><p>Nada encontrado. Tente outras palavras.</p></div>';
    return;
  }
  results.innerHTML = hits.map(function (p) {
    var href = root + p.url;
    var img = p.image
      ? '<a href="' + href + '" rel="bookmark"><img src="' + root + p.image + '" class="attachment-medium_large size-medium_large wp-post-image" alt="" loading="lazy"></a>'
      : "";
    return '<div class="col-sm-12 col-xs-12 col-lg-4 col-md-6 eq-blockss" id="gridItemHomePage">' +
      '<div class="post-block">' + img +
      '<div class="summary"><div class="excerptBox">' +
      '<h2><a href="' + href + '" rel="bookmark">' + esc(p.title) + "</a></h2>" +
      esc(p.excerpt.slice(0, 150)) + " ... <br /></div>" +
      '<div class="readMoreBox"><hr /><a href="' + href + '" rel="bookmark" class="btn btn-babyBlue">Leia Mais</a>' +
      '<div style="float: right;" class="boxDate">' + longDate(p.date) + "</div></div>" +
      "</div></div></div>";
  }).join("");
})();
