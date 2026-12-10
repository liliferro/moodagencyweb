/* Topic filtering is a progressive enhancement: every article remains available without JavaScript. */
(() => {
  'use strict';
  const filters = document.querySelector('[data-blog-filters]');
  const cards = Array.from(document.querySelectorAll('[data-blog-topic]'));
  const count = document.querySelector('[data-blog-count]');
  if (!filters || !cards.length || !count) return;
  const buttons = Array.from(filters.querySelectorAll('button[data-topic]'));
  function select(topic) {
    let total = 0;
    cards.forEach(card => {
      const show = topic === 'todos' || card.dataset.blogTopic.split(' ').includes(topic);
      card.hidden = !show;
      if (show) total++;
    });
    buttons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.topic === topic)));
    const label = buttons.find(button => button.dataset.topic === topic).dataset.label;
    count.textContent = total + (total === 1 ? ' artículo' : ' artículos') + (topic === 'todos' ? ' · Todos los temas' : ' · ' + label);
  }
  buttons.forEach(button => button.addEventListener('click', () => select(button.dataset.topic)));
  filters.hidden = false;
  count.hidden = false;
  select('todos');
})();
