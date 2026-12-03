// Consultation request form for the Advisory Solutions pages.
//
// The site is static (GitHub Pages), so there is no server to receive the form.
// - If the form has a data-endpoint (an approved form backend), the request is POSTed there and
//   success is shown only when the backend answers with HTTP 2xx.
// - Otherwise the request is validated here and handed to the visitor's email app, pre-filled
//   and addressed to info@fcfc.ch. Nothing is sent until the visitor presses Send there,
//   and the page says exactly that — it never reports a submission it cannot confirm.

(function () {
  'use strict';

  var forms = document.querySelectorAll('form.ai-form');
  if (!forms.length) return;

  var LABELS = {
    solution: 'Advisory solution',
    name: 'Full name',
    company: 'Company',
    email: 'Business email',
    job_title: 'Job title',
    country: 'Country',
    phone: 'Phone',
    timeframe: 'Preferred timeframe',
    description: 'Project description'
  };
  var ORDER = ['solution', 'name', 'company', 'email', 'job_title', 'country', 'phone', 'timeframe', 'description'];
  var EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

  // Preselect a solution from ?solution=<name> (e.g. links from other pages)
  var params = new URLSearchParams(window.location.search);
  var wanted = params.get('solution');

  Array.prototype.forEach.call(forms, function (form) {
    var opened = Date.now();
    var status = form.querySelector('.ai-status');
    var btn = form.querySelector('.ai-submit');
    var select = form.querySelector('select[name="solution"]');

    if (wanted && select) {
      Array.prototype.forEach.call(select.options, function (o) {
        if (o.value && o.value.toLowerCase() === wanted.toLowerCase()) select.value = o.value;
      });
    }

    form.addEventListener('input', function (ev) {
      var f = ev.target.closest('.ai-field');
      if (f && f.classList.contains('is-invalid')) validateField(ev.target);
    });

    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      clearStatus();

      // Spam protection: honeypot + minimum fill time
      if (form.website && form.website.value) return;
      if (Date.now() - opened < 2500) {
        showStatus('error', 'Please take a moment to review your request, then send it again.');
        return;
      }

      var firstBad = null;
      Array.prototype.forEach.call(form.querySelectorAll('input, select, textarea'), function (el) {
        if (el.name === 'website') return;
        if (!validateField(el) && !firstBad) firstBad = el;
      });
      if (firstBad) {
        showStatus('error', 'Please complete the highlighted fields.');
        firstBad.focus();
        return;
      }

      var data = collect();
      var endpoint = form.getAttribute('data-endpoint');
      if (endpoint) {
        sendToEndpoint(endpoint, data);
      } else {
        handOffToEmail(data);
      }
    });

    function validateField(el) {
      var field = el.closest('.ai-field');
      if (!field) return true;
      var v = el.type === 'checkbox' ? el.checked : String(el.value || '').trim();
      var msg = '';
      if (el.required && !v) {
        msg = el.type === 'checkbox' ? 'Please confirm to continue.' : 'This field is required.';
      } else if (el.type === 'email' && v && !EMAIL_RE.test(v)) {
        msg = 'Please enter a valid email address.';
      } else if (el.type === 'tel' && v && !/^[0-9+()\-.\s\/]{5,40}$/.test(v)) {
        msg = 'Please enter a valid phone number.';
      }
      var err = field.querySelector('.ai-error');
      if (msg) {
        if (!err) {
          err = document.createElement('span');
          err.className = 'ai-error';
          err.id = el.id + '-error';
          field.appendChild(err);
        }
        err.textContent = msg;
        field.classList.add('is-invalid');
        el.setAttribute('aria-invalid', 'true');
        addDescribedBy(el, err.id);
        return false;
      }
      if (err) err.remove();
      field.classList.remove('is-invalid');
      el.removeAttribute('aria-invalid');
      return true;
    }

    function addDescribedBy(el, id) {
      var cur = (el.getAttribute('aria-describedby') || '').split(/\s+/).filter(Boolean);
      if (cur.indexOf(id) === -1) cur.push(id);
      el.setAttribute('aria-describedby', cur.join(' '));
    }

    function collect() {
      var d = {};
      ORDER.forEach(function (k) {
        var el = form.elements[k];
        d[k] = el ? String(el.value || '').trim() : '';
      });
      d.page = window.location.href.split('#')[0];
      return d;
    }

    function asText(d) {
      return ORDER.filter(function (k) { return d[k]; })
        .map(function (k) { return LABELS[k] + ': ' + d[k]; })
        .join('\n') + '\n\nSent from: ' + d.page;
    }

    function handOffToEmail(d) {
      var to = form.getAttribute('data-mailto') || 'info@fcfc.ch';
      var subject = 'Consultation request — ' + (d.solution || 'Advisory solutions') + ' — ' + d.company;
      var href = 'mailto:' + to + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(asText(d));
      window.location.href = href;
      showStatus('info',
        '<strong>Your email application should now open with this request pre-filled.</strong> ' +
        'Please review it and press Send there — the request has not been sent yet. ' +
        'If no email window opened, copy the request and send it to <a href="mailto:' + to + '">' + to + '</a>.' +
        '<button type="button" class="ai-copy">Copy request text</button>');
      var copy = status.querySelector('.ai-copy');
      copy.addEventListener('click', function () {
        var txt = 'To: ' + to + '\nSubject: ' + subject + '\n\n' + asText(d);
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(txt).then(function () { copy.textContent = 'Copied'; },
            function () { fallbackCopy(txt); });
        } else {
          fallbackCopy(txt);
        }
      });
    }

    function fallbackCopy(txt) {
      var ta = document.createElement('textarea');
      ta.value = txt;
      ta.setAttribute('readonly', '');
      ta.className = 'ai-copy-box';
      status.appendChild(ta);
      ta.select();
    }

    function sendToEndpoint(url, d) {
      btn.disabled = true;
      btn.textContent = 'Sending…';
      fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify(d)
      }).then(function (res) {
        if (!res.ok) throw new Error('HTTP ' + res.status);
        form.reset();
        showStatus('success', '<strong>Thank you — your request has been received.</strong> We will reply to ' + escapeHtml(d.email) + ' shortly.');
      }).catch(function (err) {
        console.error('[fcfc] form submission failed', err);
        showStatus('error', 'Your request could not be sent. Please try again, or write to <a href="mailto:info@fcfc.ch">info@fcfc.ch</a>.');
      }).then(function () {
        btn.disabled = false;
        btn.textContent = 'Send consultation request';
      });
    }

    function showStatus(kind, htmlStr) {
      status.className = 'ai-status ai-status-' + kind;
      status.innerHTML = htmlStr;
      status.hidden = false;
      if (kind !== 'error') status.focus();
    }

    function clearStatus() {
      status.hidden = true;
      status.innerHTML = '';
    }
  });

  function escapeHtml(s) {
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
})();
