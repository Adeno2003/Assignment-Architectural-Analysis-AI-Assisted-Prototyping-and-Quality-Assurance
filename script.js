'use strict';
const { parseRequestCount, distribute, percentage, recentRoutes } = window.LoadBalancerLogic;
let countA = 0;
let countB = 0;
const get = id => document.getElementById(id);
function render() {
  const total = countA + countB;
  get('total').textContent = total;
  get('a-count').textContent = countA;
  get('b-count').textContent = countB;
  const routes = recentRoutes(total);
  get('trail').textContent = routes.length
    ? routes.map(route => '#' + route.number + ' ' + route.server).join(' · ')
    : 'No requests yet.';
  for (const [id, value] of [['a', countA], ['b', countB]]) {
    const percent = percentage(value, total);
    get(id + '-percent').textContent = percent + '%';
    get(id + '-bar').style.width = percent + '%';
  }
}
get('batch').addEventListener('submit', event => {
  event.preventDefault();
  const quantity = parseRequestCount(get('request-count').value);
  get('request-count').setAttribute('aria-invalid', String(quantity === null));
  if (quantity === null) {
    get('message').textContent = 'Enter a whole number of requests from 1 to 100.';
    return;
  }
  ({ countA, countB } = distribute(countA, countB, quantity));
  render();
  get('message').textContent = `Simulated ${quantity} request${quantity === 1 ? '' : 's'} successfully.`;
  get('server-a').classList.toggle('active', countA > 0);
  get('server-b').classList.toggle('active', countB > 0);
});
get('reset').addEventListener('click', () => {
  countA = 0;
  countB = 0;
  render();
  get('request-count').value = '10';
  get('request-count').removeAttribute('aria-invalid');
  get('message').textContent = 'Counters reset.';
  get('server-a').classList.remove('active');
  get('server-b').classList.remove('active');
});
render();
