/**
 * cursor_overlay.js — Shyam Decode Browser Recorder
 * Injected into every recorded page via context.add_init_script()
 * Adds: animated SVG cursor, click ripples, element highlights, intelligent zoom
 * Brand: Warm Red #AE0805 · Cream #ECD794 · Ink #240806
 */

(function () {
  const BRAND = {
    red:   '#AE0805',
    cream: '#ECD794',
    ink:   '#240806',
    gold:  '#D2B97D',
    white: '#F8E8BF',
  };

  function mountOverlay() {
    if (document.getElementById('__sd_cursor__')) return;
    const root = document.body || document.documentElement;
    if (!root) return;

    const cursor = document.createElement('div');
    cursor.id = '__sd_cursor__';
    Object.assign(cursor.style, {
      position:      'fixed',
      top:           '0',
      left:          '0',
      width:         '28px',
      height:        '28px',
      borderRadius:  '50%',
      background:    BRAND.red,
      border:        `3px solid ${BRAND.cream}`,
      boxShadow:     `0 0 12px ${BRAND.red}99, 0 2px 8px ${BRAND.ink}66`,
      pointerEvents: 'none',
      zIndex:        '2147483647',
      transform:     'translate(-50%, -50%)',
      transition:    'width 0.1s, height 0.1s',
      willChange:    'transform',
    });
    root.appendChild(cursor);

    const trail = document.createElement('div');
    trail.id = '__sd_trail__';
    Object.assign(trail.style, {
      position:      'fixed',
      top:           '0',
      left:          '0',
      width:         '10px',
      height:        '10px',
      borderRadius:  '50%',
      background:    BRAND.gold,
      pointerEvents: 'none',
      zIndex:        '2147483646',
      transform:     'translate(-50%, -50%)',
      opacity:       '0.75',
    });
    root.appendChild(trail);

    let mouseX = 540, mouseY = 960;
    let trailX = 540, trailY = 960;

    document.addEventListener('mousemove', (e) => {
      mouseX = e.clientX;
      mouseY = e.clientY;
      cursor.style.transform = `translate(calc(${mouseX}px - 50%), calc(${mouseY}px - 50%))`;
    }, { passive: true });

    function animateTrail() {
      trailX += (mouseX - trailX) * 0.16;
      trailY += (mouseY - trailY) * 0.16;
      trail.style.transform = `translate(calc(${trailX}px - 50%), calc(${trailY}px - 50%))`;
      requestAnimationFrame(animateTrail);
    }
    animateTrail();

    document.addEventListener('mousedown', (e) => {
      cursor.style.width  = '20px';
      cursor.style.height = '20px';

      const ripple = document.createElement('div');
      Object.assign(ripple.style, {
        position:      'fixed',
        left:          `${e.clientX}px`,
        top:           `${e.clientY}px`,
        width:         '0',
        height:        '0',
        borderRadius:  '50%',
        border:        `3px solid ${BRAND.red}`,
        transform:     'translate(-50%, -50%)',
        pointerEvents: 'none',
        zIndex:        '2147483645',
        opacity:       '1',
        transition:    'width 0.45s ease-out, height 0.45s ease-out, opacity 0.45s ease-out',
      });
      root.appendChild(ripple);
      requestAnimationFrame(() => {
        ripple.style.width   = '84px';
        ripple.style.height  = '84px';
        ripple.style.opacity = '0';
      });
      setTimeout(() => ripple.remove(), 520);
    }, { passive: true });

    document.addEventListener('mouseup', () => {
      cursor.style.width  = '28px';
      cursor.style.height = '28px';
    }, { passive: true });

    const style = document.createElement('style');
    style.textContent = '*, *::before, *::after { cursor: none !important; }';
    (document.head || root).appendChild(style);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', mountOverlay);
  } else {
    mountOverlay();
  }

  // Element highlight box
  window.__sd_highlight = function (selector, durationMs = 1800) {
    mountOverlay();
    const el = document.querySelector(selector);
    if (!el) return false;
    const rect = el.getBoundingClientRect();
    const hl = document.createElement('div');
    Object.assign(hl.style, {
      position:     'fixed',
      left:         `${rect.left - 8}px`,
      top:          `${rect.top - 8}px`,
      width:        `${rect.width + 16}px`,
      height:       `${rect.height + 16}px`,
      borderRadius: '12px',
      border:       `3.5px solid ${BRAND.red}`,
      background:   `${BRAND.cream}24`,
      boxShadow:    `0 0 24px ${BRAND.red}77`,
      pointerEvents:'none',
      zIndex:       '2147483644',
      transition:   'opacity 0.25s ease-out',
    });
    (document.body || document.documentElement).appendChild(hl);
    setTimeout(() => { hl.style.opacity = '0'; }, Math.max(200, durationMs - 300));
    setTimeout(() => hl.remove(), durationMs);
    return true;
  };

  // Intelligent smooth zoom onto an element
  window.__sd_zoom = function (selector, scale = 1.32, durationMs = 1800) {
    const el = document.querySelector(selector);
    if (!el || !document.body) return false;
    const rect = el.getBoundingClientRect();
    const cx = rect.left + rect.width / 2;
    const cy = rect.top + rect.height / 2;
    document.body.style.transition = 'transform 0.45s cubic-bezier(0.22, 1, 0.36, 1)';
    document.body.style.transformOrigin = `${cx}px ${cy}px`;
    document.body.style.transform = `scale(${scale})`;
    setTimeout(() => {
      document.body.style.transform = 'scale(1)';
    }, Math.max(400, durationMs));
    return true;
  };

  window.__sd_scroll_indicator = function () {
    mountOverlay();
    const indicator = document.createElement('div');
    Object.assign(indicator.style, {
      position:     'fixed',
      right:        '18px',
      top:          '50%',
      width:        '6px',
      height:       '64px',
      borderRadius: '3px',
      background:   BRAND.red,
      opacity:      '0.85',
      zIndex:       '2147483643',
      transform:    'translateY(-50%)',
      transition:   'opacity 0.35s',
    });
    (document.body || document.documentElement).appendChild(indicator);
    setTimeout(() => { indicator.style.opacity = '0'; }, 900);
    setTimeout(() => indicator.remove(), 1300);
  };
})();
