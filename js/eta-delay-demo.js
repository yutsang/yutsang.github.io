/* Delivery delay demo: arithmetic on two typed numbers. Not the model. */
(function () {
  var planned = document.getElementById('eta-planned');
  var actual = document.getElementById('eta-actual');
  if (!planned || !actual) return;
  var err = document.getElementById('eta-error');
  var out = document.getElementById('eta-out');
  var rows = document.getElementById('eta-rows');
  var el = {
    minutes: document.getElementById('eta-minutes'),
    ratio: document.getElementById('eta-ratio'),
    pct: document.getElementById('eta-pct'),
    log: document.getElementById('eta-log'),
    colRatio: document.getElementById('eta-col-ratio'),
    colMin: document.getElementById('eta-col-min')
  };
  var EXAMPLES = [10, 30, 60, 120];
  var MINUS = '−';

  function signed(n, digits) {
    var r = Number(n.toFixed(digits));
    if (r === 0) return (0).toFixed(digits);
    return (r > 0 ? '+' : MINUS) + Math.abs(r).toFixed(digits);
  }
  function num(n, digits) {
    var r = Number(n.toFixed(digits));
    return (r < 0 ? MINUS : '') + Math.abs(r).toFixed(digits);
  }
  function trim(n) {
    /* up to one decimal, no trailing .0 */
    var t = Math.abs(n).toFixed(1).replace(/\.0$/, '');
    return (n < 0 ? MINUS : '') + t;
  }
  function min(n) { return signed(n, 1).replace(/\.0$/, '') + ' min'; }

  function showError(msg) {
    err.textContent = msg;
    err.hidden = false;
    el.minutes.textContent = el.ratio.textContent = el.pct.textContent = el.log.textContent = '-';
    el.colRatio.textContent = 'If the delay is a ratio';
    el.colMin.textContent = 'If the delay is minutes';
    rows.textContent = '';
  }

  function update() {
    var p = parseFloat(planned.value);
    var a = parseFloat(actual.value);
    if (!isFinite(p) || p <= 0) { showError('Enter a planned duration above 0 minutes.'); return; }
    if (!isFinite(a) || a <= 0) { showError('Enter an actual duration above 0 minutes.'); return; }
    err.hidden = true;
    err.textContent = '';
    var delay = a - p;
    var ratio = a / p;
    el.minutes.textContent = min(delay);
    el.ratio.textContent = num(ratio, 2);
    el.pct.textContent = signed((ratio - 1) * 100, 0) + '%';
    el.log.textContent = signed(Math.log(ratio), 2);
    el.colRatio.textContent = 'If the delay is a ratio (' + num(ratio, 2) + '×)';
    el.colMin.textContent = 'If the delay is minutes (' + min(delay) + ')';
    rows.textContent = '';
    EXAMPLES.forEach(function (P) {
      var byRatio = P * (ratio - 1);
      var impliedRatio = (P + delay) / P;
      var tr = document.createElement('tr');
      var th = document.createElement('th');
      th.scope = 'row';
      th.textContent = P + ' min';
      var c1 = document.createElement('td');
      c1.textContent = min(byRatio) + ' (' + trim(P + byRatio) + ' min in total)';
      var c2 = document.createElement('td');
      c2.textContent = (P + delay > 0)
        ? 'a ratio of ' + num(impliedRatio, 2) + ' (' + trim(P + delay) + ' min in total)'
        : 'not possible: the total would be ' + trim(P + delay) + ' min';
      tr.appendChild(th); tr.appendChild(c1); tr.appendChild(c2);
      rows.appendChild(tr);
    });
  }

  planned.addEventListener('input', update);
  actual.addEventListener('input', update);
  update();
})();
