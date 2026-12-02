/**
 * Reality Shader shareable theme links (pure, no DOM).
 *
 * Encodes the reality preset + custom colors + particle speed into a
 * shareable query string (?reality=&p=&s=&v=&speed=) and parses it back
 * with strict allowlists. Prefill only — pure client-side render.
 *
 * UMD: works as window.RealityShare in the browser and as a CommonJS module
 * under node for unit tests.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.RealityShare = factory();
  }
}(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var REALITY_IDS = ['gold', 'emerald', 'cyan', 'crimson', 'purple'];

  function isHexColor(s) {
    if (typeof s !== 'string') return false;
    return /^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$/.test(s.trim());
  }

  function isSpeed(s) {
    if (typeof s !== 'string' && typeof s !== 'number') return false;
    var n = parseFloat(s);
    return isFinite(n) && n >= 0.2 && n <= 3.0;
  }

  function parseThemeView(search) {
    var p;
    try {
      p = new URLSearchParams(search || '');
    } catch (e) {
      return null;
    }
    var out = {};
    if (p.has('reality')) {
      var r = p.get('reality');
      if (REALITY_IDS.indexOf(r) >= 0) out.reality = r;
    }
    if (p.has('p')) {
      var c = p.get('p');
      if (isHexColor(c)) out.p = c.trim();
    }
    if (p.has('s')) {
      var c2 = p.get('s');
      if (isHexColor(c2)) out.s = c2.trim();
    }
    if (p.has('v')) {
      var c3 = p.get('v');
      if (isHexColor(c3)) out.v = c3.trim();
    }
    if (p.has('speed')) {
      var v = p.get('speed');
      if (isSpeed(v)) out.speed = Math.round(parseFloat(v) * 10) / 10;
    }
    return Object.keys(out).length ? out : null;
  }

  function buildThemeQuery(o) {
    var p = new URLSearchParams();
    o = o || {};
    if (REALITY_IDS.indexOf(o.reality) >= 0) p.set('reality', o.reality);
    if (isHexColor(o.p)) p.set('p', o.p.trim());
    if (isHexColor(o.s)) p.set('s', o.s.trim());
    if (isHexColor(o.v)) p.set('v', o.v.trim());
    if (isSpeed(o.speed)) p.set('speed', String(Math.round(parseFloat(o.speed) * 10) / 10));
    return p.toString() ? '?' + p.toString() : '';
  }

  return {
    REALITY_IDS: REALITY_IDS,
    isHexColor: isHexColor,
    isSpeed: isSpeed,
    parseThemeView: parseThemeView,
    buildThemeQuery: buildThemeQuery
  };
}));
