// Shared behaviour for every page: mobile menu, dropdowns, sub-menu highlight, contact forms.
(function () {
  var toggle = document.querySelector('.nav-toggle');
  var menu = document.querySelector('.menu');
  if (toggle && menu) {
    toggle.addEventListener('click', function () {
      var open = menu.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  document.querySelectorAll('.has-dropdown > button').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var li = btn.parentElement;
      var open = li.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  });

  // Highlight the current offering in a service page's sub-menu while scrolling.
  var links = document.querySelectorAll('.submenu a[href^="#"]');
  if (links.length && 'IntersectionObserver' in window) {
    var map = {};
    links.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          links.forEach(function (a) { a.classList.remove('active'); });
          var a = map[e.target.id];
          if (a) a.classList.add('active');
        }
      });
    }, { rootMargin: '-40% 0px -55% 0px' });
    Object.keys(map).forEach(function (id) {
      var el = document.getElementById(id);
      if (el) obs.observe(el);
    });
  }

  // Contact forms post to the form service set in content.json (form_endpoint).
  // The destination email lives in the form service account, never in this page.
  document.querySelectorAll('form.js-contact').forEach(function (form) {
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var status = form.querySelector('.form-status');
      var btn = form.querySelector('button[type="submit"]');
      if (form.querySelector('.hp input').value) return; // spam trap
      if (form.action.indexOf('YOUR_FORM_ID') !== -1) {
        status.className = 'form-status err';
        status.textContent = 'This form is not connected yet. Please email us instead.';
        return;
      }
      btn.disabled = true;
      status.className = 'form-status';
      status.textContent = 'Sending...';
      fetch(form.action, { method: 'POST', body: new FormData(form), headers: { 'Accept': 'application/json' } })
        .then(function (r) {
          if (!r.ok) throw new Error('bad status');
          form.reset();
          status.className = 'form-status ok';
          status.textContent = 'Thank you. We received your inquiry and will reply within one business day.';
        })
        .catch(function () {
          status.className = 'form-status err';
          status.textContent = 'Sorry, something went wrong. Please try again in a moment.';
        })
        .finally(function () { btn.disabled = false; });
    });
  });
})();

// Visitor log: one small record per page view, sent only when the site has a
// log address configured (meta tag added by build.py) and the visitor has not
// asked not to be tracked. No cookies are used.
(function () {
  var meta = document.querySelector('meta[name="visit-log"]');
  if (!meta || !meta.content || !navigator.sendBeacon) return;
  if (navigator.doNotTrack === '1' || window.doNotTrack === '1' || navigator.globalPrivacyControl) return;
  var tz = '';
  try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) {}
  var data = {
    path: location.pathname,
    referrer: document.referrer ? document.referrer.split('?')[0] : '',
    lang: navigator.language || '',
    screen: screen.width + 'x' + screen.height,
    tz: tz
  };
  navigator.sendBeacon(meta.content, new Blob([JSON.stringify(data)], { type: 'text/plain' }));
})();
