'use strict';
/**
 * Pure functions for a teaching simulation of two equal-weight NGINX upstreams.
 * This is NOT network traffic or active health checking.
 */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  root.LoadBalancerLogic = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  function parseRequestCount(raw) {
    const input = String(raw).trim();
    if (!/^[0-9]+$/.test(input)) return null;
    const number = Number(input);
    return Number.isSafeInteger(number) && number >= 1 && number <= 100 ? number : null;
  }

  function distribute(countA, countB, requests) {
    if (![countA, countB].every(v => Number.isSafeInteger(v) && v >= 0) ||
        !Number.isSafeInteger(requests) || requests < 1 || requests > 100) {
      throw new RangeError('Invalid simulation parameters.');
    }
    const totalBefore = countA + countB;
    const toA = Math.floor((requests + (totalBefore % 2 === 0 ? 1 : 0)) / 2);
    return { countA: countA + toA, countB: countB + requests - toA };
  }

  function percentage(part, total) {
    return total === 0 ? 0 : Math.round(part / total * 100);
  }

  function recentRoutes(total) {
    const routes = [];
    for (let number = Math.max(1, total - 5); number <= total; number++) {
      routes.push({ number, server: number % 2 === 1 ? 'A' : 'B' });
    }
    return routes;
  }

  return { parseRequestCount, distribute, percentage, recentRoutes };
});
