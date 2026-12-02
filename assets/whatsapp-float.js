/* Mood commercial WhatsApp. No third-party widget or request before a click. */
(() => {
  'use strict';
  if (document.getElementById('mood-whatsapp-float')) return;
  const english = document.documentElement.lang.toLowerCase().startsWith('en');
  const style = document.createElement('style');
  style.id = 'mood-whatsapp-float-style';
  style.textContent = `
#mood-whatsapp-float{position:fixed;right:calc(24px + env(safe-area-inset-right,0px));bottom:var(--mood-whatsapp-bottom,calc(24px + env(safe-area-inset-bottom,0px)));z-index:70;display:flex;align-items:center;justify-content:center;width:60px;height:60px;border-radius:50%;border:1px solid rgba(255,255,255,.28);background:#2f44ff;color:#fff;text-decoration:none;box-shadow:0 8px 28px rgba(0,0,0,.4);transition:background-color .18s ease,transform .18s ease;isolation:isolate}
#mood-whatsapp-float[hidden]{display:none!important}
#mood-whatsapp-float svg{display:block;width:30px;height:30px;flex:none}
#mood-whatsapp-float:focus-visible{outline:3px solid #f2f0ea;outline-offset:4px}
@media(hover:hover){#mood-whatsapp-float:hover{background:#2337df;transform:translateY(-2px)}}
@media(max-width:800px){#mood-whatsapp-float{right:calc(16px + env(safe-area-inset-right,0px));bottom:var(--mood-whatsapp-bottom,calc(16px + env(safe-area-inset-bottom,0px)));width:56px;height:56px}}
@media(prefers-reduced-motion:reduce){#mood-whatsapp-float{transition:none}}
@media print{#mood-whatsapp-float{display:none!important}}
`;
  document.head.append(style);
  const link = document.createElement('a');
  link.id = 'mood-whatsapp-float';
  link.href = 'https://wa.me/525573513896';
  link.target = '_blank';
  link.rel = 'noopener noreferrer';
  link.dataset.cta = 'whatsapp-floating';
  link.setAttribute('aria-label', english ? 'Chat with Mood on WhatsApp (opens in a new tab)' : 'Escríbenos por WhatsApp (abre una nueva pestaña)');
  link.title = english ? 'Chat with Mood on WhatsApp' : 'Escríbenos por WhatsApp';
  link.innerHTML = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" aria-hidden="true" focusable="false"><path d="M20.5 11.7a8.5 8.5 0 0 1-12.6 7.5L3 20.5l1.3-4.8a8.5 8.5 0 1 1 16.2-4Z" stroke="currentColor" stroke-linejoin="round" stroke-width="1.7"/><path d="M8.2 7.6c-.5.2-.8.8-.7 1.6.2 2.7 3.5 6 6.2 6.2.8.1 1.4-.2 1.6-.7l.5-1.2-2.4-1.2-.8 1c-1.1-.5-2.4-1.8-2.9-2.9l1-.8-1.2-2.4-1.3.4Z" fill="currentColor"/></svg>';
  link.hidden = true;
  document.body.append(link);
  const banner = document.getElementById('consent-banner');
  const nav = document.getElementById('main-nav');
  const mobileCta = document.querySelector('.mobile-cta');
  const visible = el => !!el && !el.hidden && el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
  const update = () => {
    link.hidden = visible(banner) || !!nav?.classList.contains('open') || !!document.querySelector('dialog[open]');
    if (visible(mobileCta)) {
      const rect = mobileCta.getBoundingClientRect();
      link.style.setProperty('--mood-whatsapp-bottom', Math.max(16, window.innerHeight - rect.top + 12) + 'px');
    } else {
      link.style.removeProperty('--mood-whatsapp-bottom');
    }
  };
  let frame = 0;
  const schedule = () => {
    if (!frame) frame = requestAnimationFrame(() => { frame = 0; update(); });
  };
  const observer = new MutationObserver(schedule);
  [banner, nav, mobileCta, ...document.querySelectorAll('dialog')].filter(Boolean).forEach(el => {
    observer.observe(el, { attributes: true, attributeFilter: ['hidden', 'class', 'open', 'style'] });
  });
  observer.observe(document.body, { attributes: true, attributeFilter: ['class'] });
  if (mobileCta && 'ResizeObserver' in window) new ResizeObserver(schedule).observe(mobileCta);
  window.addEventListener('resize', schedule, { passive: true });
  window.addEventListener('pageshow', schedule);
  window.visualViewport?.addEventListener('resize', schedule, { passive: true });
  update();
})();
