/* Editorial Motion V4 — Code-Only Component Library for Shyam Decode
 * Built cleanly on Motionmaxxing (Motion.film, M.hero3d, GSAP).
 * Zero external AI images/video, zero stock assets; optional evidence_layer slot for genuine screen recordings.
 */
(function (global) {
  'use strict';

  function mulberry32(seed) {
    let a = (seed >>> 0) || 1;
    return function () {
      a = (a + 0x6d2b79f5) >>> 0;
      let r = Math.imul(a ^ (a >>> 15), 1 | a);
      r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r;
      return ((r ^ (r >>> 14)) >>> 0) / 4294967296;
    };
  }

  function el(tag, cls, html) {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (html != null) node.innerHTML = html;
    return node;
  }

  const _paperCache = {};
  function createPaperLayer(seed, isRed) {
    const key = ((seed || 7) % 13) + '_' + (isRed ? 'r' : 'c');
    if (!_paperCache[key]) {
      const c = document.createElement('canvas');
      c.width = 256;
      c.height = 256;
      const ctx = c.getContext('2d');
      const r = mulberry32((seed || 7) + (isRed ? 99 : 11));
      ctx.clearRect(0, 0, 256, 256);
      for (let i = 0; i < 650; i++) {
        const x = Math.floor(r() * 256);
        const y = Math.floor(r() * 256);
        const a = 0.04 + r() * 0.08;
        ctx.fillStyle = r() > 0.5
          ? (isRed ? `rgba(255,235,190,${a.toFixed(3)})` : `rgba(36,8,6,${a.toFixed(3)})`)
          : `rgba(255,255,255,${(a * 0.7).toFixed(3)})`;
        ctx.fillRect(x, y, 2, 2);
      }
      for (let i = 0; i < 24; i++) {
        const x = r() * 256;
        const y = r() * 256;
        const dx = (r() - 0.5) * 28;
        const dy = (r() - 0.5) * 18;
        ctx.strokeStyle = isRed ? 'rgba(248,232,191,0.06)' : 'rgba(130,90,45,0.08)';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(x, y);
        ctx.lineTo(x + dx, y + dy);
        ctx.stroke();
      }
      _paperCache[key] = c.toDataURL('image/png');
    }
    const tile = el('div', 'v4-paper-tile');
    tile.style.backgroundImage = `url("${_paperCache[key]}")`;
    return tile;
  }

  function createCursorSVG() {
    const cur = el('div', 'v4-cursor');
    cur.innerHTML =
      '<svg width="44" height="44" viewBox="0 0 44 44" fill="none">' +
      '<path d="M5 4L17 38L23 24L37 18L5 4Z" fill="#FFFFFF" stroke="#240806" stroke-width="3.2" stroke-linejoin="round"/>' +
      '</svg>';
    return cur;
  }

  function applySceneCamera(M, rigEl, startF, endF, kfSpec) {
    if (!kfSpec || !kfSpec.length) return;
    const keys = kfSpec.map(([u, pose, ease]) => [
      Math.round(startF + u * Math.max(1, endF - startF)),
      pose,
      ease || 'glide',
    ]);
    M.camera(rigEl, keys, { origin: '540px 840px' });
  }

  /* ---- Procedural 3D Hero Objects via Motion.hero3d ---- */
  function buildHero3D(M, host, kind, isRed, startSec, endSec, moduleUrl, heroPromises) {
    const accent = isRed ? '#EBAF1E' : '#AE0805';
    const metallic = isRed ? '#F8E8BF' : '#240806';
    const promise = M.hero3d(host, {
      module: moduleUrl,
      width: 976,
      height: 1120,
      background: null,
      envIntensity: 1.1,
      camera: { position: [0, 0.3, 6.2], target: [0, 0, 0], fov: 38 },
      build(THREE, scene, camera) {
        const group = new THREE.Group();
        const matMetal = new THREE.MeshPhysicalMaterial({
          color: metallic, metalness: 0.85, roughness: 0.16, clearcoat: 0.6,
        });
        const matAccent = new THREE.MeshPhysicalMaterial({
          color: accent, metalness: 0.6, roughness: 0.2, emissive: accent, emissiveIntensity: 0.32,
        });
        const matWire = new THREE.MeshBasicMaterial({
          color: '#EBAF1E', wireframe: true, transparent: true, opacity: 0.55,
        });

        if (kind === 'agent_core') {
          const core = new THREE.Mesh(new THREE.IcosahedronGeometry(1.15, 1), matMetal);
          const cage = new THREE.Mesh(new THREE.IcosahedronGeometry(1.36, 1), matWire);
          const ringA = new THREE.Mesh(new THREE.TorusGeometry(1.85, 0.045, 18, 72), matAccent);
          const ringB = new THREE.Mesh(new THREE.TorusGeometry(2.2, 0.03, 16, 72), matAccent);
          group.add(core, cage, ringA, ringB);
          for (let i = 0; i < 3; i++) {
            const sat = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.32, 0.32), matAccent);
            sat.userData.orbitIdx = i;
            group.add(sat);
          }
        } else if (kind === 'audio_prism') {
          const prism = new THREE.Mesh(new THREE.OctahedronGeometry(1.25, 0), matAccent);
          group.add(prism);
          for (let i = 0; i < 4; i++) {
            const r = new THREE.Mesh(new THREE.TorusGeometry(1.45 + i * 0.32, 0.032, 16, 64), matMetal);
            r.userData.waveIdx = i;
            group.add(r);
          }
        } else {
          // 'code_cube' default: layered rotating dev/API monolith + token cubes
          const block = new THREE.Mesh(new THREE.BoxGeometry(1.75, 1.75, 1.75), matMetal);
          const inner = new THREE.Mesh(new THREE.OctahedronGeometry(0.95, 0), matAccent);
          const frame = new THREE.Mesh(new THREE.BoxGeometry(2.05, 2.05, 2.05), matWire);
          group.add(block, inner, frame);
          for (let i = 0; i < 4; i++) {
            const bit = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.26, 0.26), matAccent);
            bit.userData.bitIdx = i;
            group.add(bit);
          }
        }
        return { heroGroup: group };
      },
      state(t, objs) {
        const g = objs.heroGroup;
        const active = t >= startSec && t <= endSec + 0.1;
        if (!active) {
          return { objects: { heroGroup: { visible: false } } };
        }
        const local = Math.max(0, t - startSec);
        const dur = Math.max(0.5, endSec - startSec);
        const u = Math.min(1, local / dur);
        const intro = Math.min(1, local / 0.45);
        const eased = 1 - Math.pow(1 - intro, 3);
        // Animate child sub-parts deterministically from `t`
        g.children.forEach((ch) => {
          if (ch.userData.orbitIdx != null) {
            const ang = local * 1.45 + ch.userData.orbitIdx * ((Math.PI * 2) / 3);
            ch.position.set(Math.cos(ang) * 2.15, Math.sin(ang * 1.3) * 0.72, Math.sin(ang) * 1.65);
            ch.rotation.set(local * 1.1, local * 1.6, 0);
          } else if (ch.userData.waveIdx != null) {
            const p = (local * 1.6 + ch.userData.waveIdx * 0.25) % 1;
            const s = 0.8 + p * 0.55;
            ch.scale.set(s, s, 1);
            ch.rotation.set(Math.PI * 0.34, ch.userData.waveIdx * 0.35 + local * 0.4, 0);
          } else if (ch.userData.bitIdx != null) {
            const ang = local * 1.15 + ch.userData.bitIdx * (Math.PI / 2);
            ch.position.set(Math.cos(ang) * 2.0, ((ch.userData.bitIdx % 2) - 0.5) * 1.3, Math.sin(ang) * 2.0);
            ch.rotation.set(local * 2.0, local, 0);
          }
        });
        return {
          objects: {
            heroGroup: {
              visible: true,
              position: [0, Math.sin(local * 2.1) * 0.14 - 0.1, 0],
              rotation: [0.22 + Math.sin(local * 1.2) * 0.12, local * 0.85, u * 0.2],
              scale: 0.72 + eased * 0.28,
            },
          },
          camera: {
            position: [Math.sin(local * 0.6) * 0.35, 0.35, 6.4 - u * 0.65],
            target: [0, 0, 0],
            fov: 38,
          },
        };
      },
    });
    if (heroPromises && promise && promise.ready) heroPromises.push(promise.ready);
  }

  /* ---- Individual Component Builders ---- */
  function buildHeader(M, sceneEl, scene, startF, fps, isFrame0Scene) {
    const header = el('div', 'v4-header');
    if (isFrame0Scene) {
      header.style.top = '306px';
    }
    const ey = el('div', 'v4-eyebrow', scene.eyebrow || '');
    const hl = el('div', 'v4-headline');
    const lines = scene.headline_lines || [];
    lines.forEach((ln, idx) => {
      const mask = el('span', 'v4-headline-mask');
      const span = el('span', 'v4-headline-line ' + (ln.accent_class || ''), ln.text);
      mask.appendChild(span);
      hl.appendChild(mask);
      if (isFrame0Scene) {
        // Keep Frame-0 3:4 profile grid cover headline visible & crisp at t=0
        M.enter(span, { at: 0, frames: 10, from: { scale: 0.92 + idx * 0.02 }, ease: 'popOver' });
      } else {
        M.words(span, {
          at: startF + idx * 6,
          mech: idx === 0 ? 'rise' : 'slide',
          gaps: 3,
          smear: { px: 16, frames: 3 },
        });
      }
    });
    if (isFrame0Scene) {
      M.enter(ey, { at: 0, frames: 8, from: { scale: 0.92 }, ease: 'softLand' });
    } else {
      M.enter(ey, { at: startF, frames: 9, from: { y: -28, opacity: 0 }, ease: 'softLand' });
    }
    header.appendChild(ey);
    header.appendChild(hl);
    sceneEl.appendChild(header);
  }

  function renderComponent(M, fg, scene, startF, endF, rng, opts) {
    const type = scene.component || 'kinetic_stat';
    const durF = Math.max(15, endF - startF);
    const p = scene.props || {};
    const isRed = !!scene.is_red;

    // Optional genuine evidence recording slot (unused in pure animation mode)
    if (p.evidence_layer && opts.evidenceMediaMap && opts.evidenceMediaMap[p.evidence_layer]) {
      const evBox = el('div', 'v4-browser');
      evBox.style.cssText = 'position:relative;margin-top:24px;height:640px;display:flex;align-items:center;justify-content:center;background:#120807;';
      const lbl = el('div', 'v4-badge', 'GENUINE EVIDENCE LAYER: ' + p.evidence_layer);
      lbl.style.cssText = 'color:#F8E8BF;border:2px solid #EBAF1E;';
      evBox.appendChild(lbl);
      fg.appendChild(evBox);
      return;
    }

    if (type === 'proof_curtain_reveal') {
      // Split-screen interactive Bug-to-Proof Curtain for Frame-0 shock & reveal
      const isF0 = startF === 0;
      const wrap = el('div', '');
      wrap.style.cssText = 'display:flex;flex-direction:column;gap:20px;padding-top:12px;align-items:center;';

      const card = el('div', 'v4-browser');
      card.style.cssText = 'position:relative;width:100%;height:500px;background:#120605;border:2px solid rgba(255,183,3,0.65);overflow:hidden;';

      // Base right/revealed side: Verified Live Proof (keeps right-half text clear at Frame 0 split, expands cleanly after sweep)
      const rightPane = el('div', '');
      rightPane.style.cssText =
        'position:absolute;inset:0;padding:30px;background:linear-gradient(145deg,#072419 0%,#0E3F2B 60%,#168A35 100%);' +
        'display:flex;flex-direction:column;justify-content:space-between;color:#F8FFF8;';
      rightPane.innerHTML =
        `<div style="display:flex;justify-content:space-between;align-items:center;">` +
        `<span class="v4-badge" style="background:#00B86B;color:#051F14;font-size:21px;">${p.after_badge || 'PROOFSHOT VERIFIED'}</span>` +
        `<span style="font-family:Consolas,monospace;font-size:21px;color:#A7F3D0;font-weight:800;">0 ERRORS</span></div>` +
        `<div style="display:flex;justify-content:flex-end;">` +
        `<div style="width:45%;padding:22px;border-radius:18px;background:rgba(5,28,19,0.82);border:2px solid rgba(0,184,107,0.6);">` +
        `<div style="font-size:20px;color:#6EE7B7;font-weight:800;">LIVE PR REPLAY</div>` +
        `<div style="font-size:34px;font-weight:900;margin-top:6px;line-height:1.1;">VIDEO +<br/>PR PROOF</div>` +
        `<div style="font-size:21px;color:#D1FAE5;margin-top:8px;">Scrubbable timeline verified</div></div></div>` +
        `<div style="height:16px;border-radius:999px;background:rgba(255,255,255,0.16);overflow:hidden;">` +
        `<div style="width:86%;height:100%;background:linear-gradient(90deg,#00B86B,#FFB703);border-radius:999px;"></div></div>`;

      // Clipped left/buggy overlay sliding cleanly across without slicing right-column copy
      const leftMask = el('div', '');
      leftMask.style.cssText = 'position:absolute;inset:0;overflow:hidden;';
      const leftPane = el('div', '');
      leftPane.style.cssText =
        'position:absolute;inset:0;padding:30px;background:linear-gradient(145deg,#240605 0%,#4F0908 60%,#7B0504 100%);' +
        'display:flex;flex-direction:column;justify-content:space-between;color:#FFF5F5;';
      leftPane.innerHTML =
        `<div style="display:flex;justify-content:space-between;align-items:center;">` +
        `<span class="v4-badge" style="background:#168A35;color:#FFFFFF;font-size:21px;">${p.before_badge || 'TESTS: 14/14 PASS'}</span>` +
        `<span class="v4-badge" style="background:#FF4D4D;color:#FFFFFF;font-size:21px;">UI BROKEN</span></div>` +
        `<div style="width:45%;padding:22px;border-radius:18px;background:rgba(16,4,4,0.84);border:2px solid rgba(255,77,77,0.7);font-family:Consolas,monospace;">` +
        `<div style="font-size:20px;color:#FF8585;font-weight:800;">BLIND AGENT BUG</div>` +
        `<div style="font-size:30px;font-weight:900;color:#FFFFFF;margin-top:8px;line-height:1.15;">TypeError:<br/>ui[0] dead</div>` +
        `<div style="font-size:20px;color:#FFD166;margin-top:8px;">No browser check run</div></div>` +
        `<div style="font-size:24px;font-weight:900;color:#FFB703;">WAIT FOR PROOFSHOT -></div>`;
      leftMask.appendChild(leftPane);

      // Vertical luminous gold divider line tracking clip edge
      const divider = el('div', '');
      divider.style.cssText = 'position:absolute;top:0;bottom:0;width:6px;background:linear-gradient(180deg,#FFB703,#FFFFFF,#00B86B);box-shadow:0 0 24px #FFB703;';

      card.appendChild(rightPane);
      card.appendChild(leftMask);
      card.appendChild(divider);

      const chipRow = el('div', '');
      chipRow.style.cssText = 'display:flex;gap:16px;flex-wrap:wrap;justify-content:center;';
      (p.chips || ['CLAUDE · CURSOR · CODEX', 'MIT OPEN SOURCE']).forEach((c, idx) => {
        const ch = el('div', 'v4-badge', c);
        ch.style.cssText = 'background:#160706;color:#FFE49E;border:2px solid #FFB703;font-size:25px;padding:12px 24px;';
        chipRow.appendChild(ch);
        M.enter(ch, { at: isF0 ? 0 : startF + 6 + idx * 4, frames: 9, from: { scale: 0.92 }, ease: 'popOver' });
      });

      wrap.appendChild(card);
      wrap.appendChild(chipRow);
      fg.appendChild(wrap);
      M.enter(card, { at: isF0 ? 0 : startF, frames: 10, from: isF0 ? { scale: 0.95 } : { y: 40, opacity: 0 }, ease: 'popOver' });

      M._customCallbacks.push(function (t) {
        const startSec = startF / 30;
        const local = Math.max(0, t - startSec);
        // Starts at 52% split on Frame 0 for instant red/green tension, sweeps cleanly open from 1.2s->3.0s
        let splitPct = 52;
        if (local > 1.2) {
          const u = Math.min(1, (local - 1.2) / 1.6);
          const eased = 1 - Math.pow(1 - u, 3);
          splitPct = Math.max(0, 52 * (1 - eased));
        }
        leftMask.style.clipPath = `inset(0 ${(100 - splitPct).toFixed(1)}% 0 0)`;
        divider.style.left = `calc(${splitPct.toFixed(1)}% - 3px)`;
        divider.style.opacity = splitPct <= 0.5 ? '0' : '1';
      });
      return;
    }

    if (type === 'audio_denoise_spectrum') {
      // Signature V4 audio visualizer: jagged crimson noise snapping via laser sweep into clean emerald studio waves
      const isF0 = startF === 0;
      const wrap = el('div', '');
      wrap.style.cssText = 'display:flex;flex-direction:column;gap:20px;padding-top:16px;align-items:center;';

      const card = el('div', 'v4-browser');
      card.style.cssText = 'padding:30px 32px;width:100%;background:rgba(251,244,223,0.97);';

      const topRow = el('div', '');
      topRow.style.cssText = 'display:flex;justify-content:space-between;align-items:center;margin-bottom:18px;';
      const statusBadge = el('div', 'v4-badge', p.before_pill || 'NOISY -> STUDIO CLEAN');
      statusBadge.style.cssText = 'background:#AE0805;color:#F8E8BF;font-size:23px;';
      const privacyBadge = el('div', 'v4-badge', p.right_pill || '0 SERVER UPLOAD');
      privacyBadge.style.cssText = 'background:#240806;color:#EBAF1E;font-size:23px;';
      topRow.appendChild(statusBadge);
      topRow.appendChild(privacyBadge);
      card.appendChild(topRow);

      const svgNS = 'http://www.w3.org/2000/svg';
      const svg = document.createElementNS(svgNS, 'svg');
      svg.setAttribute('viewBox', '0 0 840 240');
      svg.style.cssText = 'width:100%;height:240px;display:block;background:#160A09;border-radius:18px;border:3px solid #240806;';

      // Center axis
      const axis = document.createElementNS(svgNS, 'line');
      axis.setAttribute('x1', '0'); axis.setAttribute('y1', '120');
      axis.setAttribute('x2', '840'); axis.setAttribute('y2', '120');
      axis.setAttribute('stroke', 'rgba(248,232,191,0.18)');
      axis.setAttribute('stroke-width', '2');
      svg.appendChild(axis);

      const nBars = 34;
      const bars = [];
      for (let i = 0; i < nBars; i++) {
        const r = document.createElementNS(svgNS, 'rect');
        const x = 18 + i * 24;
        r.setAttribute('x', String(x));
        r.setAttribute('width', '16');
        r.setAttribute('rx', '6');
        svg.appendChild(r);
        bars.push({ el: r, x, i });
      }

      const laser = document.createElementNS(svgNS, 'line');
      laser.setAttribute('y1', '12'); laser.setAttribute('y2', '228');
      laser.setAttribute('stroke', '#EBAF1E');
      laser.setAttribute('stroke-width', '6');
      svg.appendChild(laser);

      const lblBox = el('div', '');
      lblBox.style.cssText = 'display:flex;justify-content:space-between;align-items:center;margin-top:16px;font-size:26px;font-weight:900;';
      lblBox.innerHTML = `<span style="color:#168A35;">CLEAN: -45 dB STUDIO</span><span style="color:#AE0805;">NOISE: 82 dB HORN</span>`;

      card.appendChild(svg);
      card.appendChild(lblBox);

      const chipRow = el('div', '');
      chipRow.style.cssText = 'display:flex;gap:16px;flex-wrap:wrap;justify-content:center;';
      (p.chips || ['LOCAL WASM', '100% FREE']).forEach((c, idx) => {
        const ch = el('div', 'v4-badge', c);
        ch.style.cssText = 'background:#240806;color:#F8E8BF;border:2px solid #EBAF1E;font-size:26px;padding:12px 24px;';
        chipRow.appendChild(ch);
        M.enter(ch, { at: isF0 ? 0 : startF + 8 + idx * 4, frames: 9, from: { scale: 0.9 }, ease: 'popOver' });
      });

      wrap.appendChild(card);
      wrap.appendChild(chipRow);
      fg.appendChild(wrap);
      M.enter(card, { at: isF0 ? 0 : startF, frames: 10, from: isF0 ? { scale: 0.94 } : { y: 50, opacity: 0 }, ease: 'popOver' });

      // Deterministic frame-accurate waveform & scanner sweep (0% -> 35% at Frame 0 so thumbnail pops, sweeps 35% -> 100% by 3.6s)
      const updateSpectrum = function (t) {
        const fr = Math.floor(t * 30 + 1e-6);
        const startSec = startF / 30;
        const local = Math.max(0, t - startSec);
        const sweepFrac = Math.min(1.02, 0.36 + (local / 3.2) * 0.66);
        const laserX = Math.min(826, sweepFrac * 840);
        laser.setAttribute('x1', laserX.toFixed(1));
        laser.setAttribute('x2', laserX.toFixed(1));
        laser.style.opacity = local > 3.6 ? '0.25' : '1';

        const cleanedAll = local >= 3.1;
        statusBadge.textContent = cleanedAll ? (p.after_pill || 'STUDIO VOICE CLEAN!') : (p.before_pill || 'REMOVING TRAFFIC NOISE...');
        statusBadge.style.background = cleanedAll ? '#168A35' : '#AE0805';

        for (let idx = 0; idx < bars.length; idx++) {
          const b = bars[idx];
          const isClean = (b.x + 8) <= laserX;
          const jitter = Math.abs(Math.sin(fr * 0.45 + idx * 1.9) * 58 + Math.cos(fr * 0.9 + idx * 3.1) * 38);
          const smooth = 22 + Math.abs(Math.sin(idx * 0.42 - fr * 0.14)) * 54;
          const h = isClean ? smooth : Math.max(24, Math.min(188, 72 + jitter));
          const y = 120 - h / 2;
          b.el.setAttribute('y', y.toFixed(1));
          b.el.setAttribute('height', h.toFixed(1));
          b.el.setAttribute('fill', isClean ? '#168A35' : (idx % 3 === 0 ? '#EBAF1E' : '#FF5A4E'));
        }
      };
      M._customCallbacks.push(updateSpectrum);
      return;
    }

    if (type === 'result_hook') {
      // Hero punch-card + live metric + instant proof inside Frame-0 3:4 safe crop
      const isF0 = startF === 0;
      const wrap = el('div', '');
      wrap.style.cssText = isF0
        ? 'display:flex;flex-direction:column;gap:22px;padding-top:24px;align-items:center;'
        : 'display:flex;flex-direction:column;gap:28px;padding-top:110px;align-items:center;';
      const metricBox = el('div', 'v4-browser');
      metricBox.style.cssText = 'padding:38px 36px;text-align:center;width:100%;background:rgba(251,244,223,0.96);';
      const kicker = el('div', 'v4-badge', p.badge || 'LIVE PROOF');
      kicker.style.cssText = 'background:#AE0805;color:#F8E8BF;margin-bottom:14px;font-size:25px;';
      const bigNum = el('div', 'v4-big-stat', p.stat_from != null && !isF0 ? String(p.stat_from) : ((p.stat_prefix || '') + (p.stat_to != null ? Number(p.stat_to).toLocaleString('en-US') : (p.stat_text || '0')) + (p.stat_suffix || '')));
      bigNum.style.cssText = 'color:#AE0805;margin:8px 0;';
      const subLbl = el('div', '', p.stat_label || '');
      subLbl.style.cssText = 'font-size:32px;font-weight:800;color:#240806;';
      metricBox.appendChild(kicker);
      metricBox.appendChild(bigNum);
      metricBox.appendChild(subLbl);

      const chipRow = el('div', '');
      chipRow.style.cssText = 'display:flex;gap:18px;flex-wrap:wrap;justify-content:center;';
      (p.chips || []).forEach((c, idx) => {
        const chip = el('div', 'v4-badge', c);
        chip.style.cssText = isRed
          ? 'background:#240806;color:#F8E8BF;border:2px solid #EBAF1E;font-size:27px;padding:12px 24px;'
          : 'background:#F8E8BF;color:#240806;border:3px solid #240806;font-size:27px;padding:12px 24px;';
        chipRow.appendChild(chip);
        M.enter(chip, { at: isF0 ? 0 : startF + 10 + idx * 5, frames: 10, from: isF0 ? { scale: 0.9 } : { y: 36, scale: 0.88, opacity: 0 }, ease: 'popOver' });
      });

      wrap.appendChild(metricBox);
      wrap.appendChild(chipRow);
      fg.appendChild(wrap);

      M.enter(metricBox, { at: isF0 ? 0 : startF + 2, frames: 11, from: isF0 ? { scale: 0.92 } : { scale: 0.86, y: 50, opacity: 0 }, ease: 'popOver' });
      if (p.stat_from != null && p.stat_to != null) {
        M.count(bigNum, {
          at: isF0 ? 2 : startF + 6,
          from: Number(p.stat_from),
          to: Number(p.stat_to),
          frames: Math.min(34, durF - 10),
          format: p.stat_format === 'comma' ? 'comma' : (v => (p.stat_prefix || '') + v.toLocaleString('en-US') + (p.stat_suffix || '')),
          seed: 7 + Math.round(rng() * 100),
        });
      }
      return;
    }

    if (type === 'before_after') {
      // Strictly G4-compliant comparison: SEQUENTIAL full-stage transform OR >=2.2x ASYMMETRIC hierarchy!
      const wrap = el('div', '');
      wrap.style.cssText = 'position:relative;width:100%;height:1020px;padding-top:34px;';

      // Primary Hero (Dominant: 976 x 640 -> ~624,000 px^2) vs Small Reference Pill (820 x 210 -> ~172,000 px^2 => 3.6x area dominance)
      const oldCard = el('div', '');
      oldCard.style.cssText =
        'width:820px;margin:0 auto 30px auto;padding:26px 34px;border-radius:20px;' +
        'background:rgba(36,8,6,0.12);border:2px dashed rgba(36,8,6,0.45);display:flex;justify-content:space-between;align-items:center;';
      if (isRed) {
        oldCard.style.cssText =
          'width:820px;margin:0 auto 30px auto;padding:26px 34px;border-radius:20px;' +
          'background:rgba(18,4,4,0.45);border:2px dashed rgba(248,232,191,0.45);display:flex;justify-content:space-between;align-items:center;';
      }
      const oldLeft = el('div', '', `<div style="font-size:22px;font-weight:800;opacity:0.75;text-transform:uppercase;">${p.before_label || 'BEFORE'}</div><div style="font-size:38px;font-weight:900;text-decoration:line-through;opacity:0.85;">${p.before_value || ''}</div>`);
      const oldTag = el('div', 'v4-badge', p.before_tag || 'SLOW');
      oldTag.style.cssText = 'background:#7B0504;color:#F8E8BF;font-size:24px;';
      oldCard.appendChild(oldLeft);
      oldCard.appendChild(oldTag);

      const heroCard = el('div', 'v4-browser');
      heroCard.style.cssText =
        'width:100%;min-height:660px;padding:48px 44px;display:flex;flex-direction:column;justify-content:space-between;' +
        'background:linear-gradient(155deg,#FFF8E4 0%,#F4DFAA 100%);border:4px solid #240806;';
      const badge = el('div', 'v4-badge', p.after_label || 'V4 UPGRADE');
      badge.style.cssText = 'background:#168A35;color:#FFFFFF;align-self:flex-start;font-size:26px;padding:12px 24px;';
      const afterStat = el('div', 'v4-big-stat', p.after_value || '');
      afterStat.style.cssText = 'color:#AE0805;font-size:108px;margin:18px 0;';
      const bullets = el('div', '');
      bullets.style.cssText = 'display:flex;flex-direction:column;gap:18px;';
      (p.after_points || []).forEach((pt, idx) => {
        const row = el('div', '', `<span style="color:#168A35;font-weight:900;margin-right:14px;">+</span>${pt}`);
        row.style.cssText = 'font-size:33px;font-weight:800;color:#240806;padding:14px 20px;border-radius:14px;background:rgba(36,8,6,0.06);';
        bullets.appendChild(row);
        M.enter(row, { at: startF + 18 + idx * 5, frames: 10, from: { x: 80, opacity: 0 }, ease: 'softLand' });
      });
      heroCard.appendChild(badge);
      heroCard.appendChild(afterStat);
      heroCard.appendChild(bullets);

      wrap.appendChild(oldCard);
      wrap.appendChild(heroCard);
      fg.appendChild(wrap);

      M.enter(oldCard, { at: startF + 2, frames: 10, from: { y: -30, opacity: 0 }, ease: 'softLand' });
      M.enter(heroCard, { at: startF + 10, frames: 13, from: { y: 120, scale: 0.9, opacity: 0 }, ease: 'popOver', smear: true });
      return;
    }

    if (type === 'agent_workflow') {
      // SVG Bezier DAG + travelling data packets + active worker nodes
      const wrap = el('div', '');
      wrap.style.cssText = 'width:100%;height:1020px;display:flex;flex-direction:column;gap:26px;padding-top:20px;';

      const canvasBox = el('div', 'v4-terminal');
      canvasBox.style.cssText = 'height:860px;position:relative;padding:28px;';
      const bar = el('div', 'v4-terminal-bar', `<span>${p.title || 'MULTI-AGENT CLOUD PIPELINE'}</span><span style="color:#7EE787;">LIVE DAG</span>`);
      canvasBox.appendChild(bar);

      const svgNS = 'http://www.w3.org/2000/svg';
      const svg = document.createElementNS(svgNS, 'svg');
      svg.setAttribute('viewBox', '0 0 920 740');
      svg.style.cssText = 'width:100%;height:740px;display:block;';
      const paths = [
        'M 460 110 C 460 220, 170 210, 170 330',
        'M 460 110 L 460 330',
        'M 460 110 C 460 220, 750 210, 750 330',
        'M 170 430 C 170 540, 460 520, 460 610',
        'M 460 430 L 460 610',
        'M 750 430 C 750 540, 460 520, 460 610',
      ];
      const wires = [];
      const dots = [];
      paths.forEach((d, idx) => {
        const bg = document.createElementNS(svgNS, 'path');
        bg.setAttribute('d', d);
        bg.setAttribute('stroke', 'rgba(248,232,191,0.18)');
        bg.setAttribute('stroke-width', '6');
        bg.setAttribute('fill', 'none');
        svg.appendChild(bg);

        const fgPath = document.createElementNS(svgNS, 'path');
        fgPath.setAttribute('d', d);
        fgPath.setAttribute('stroke', idx < 3 ? '#EBAF1E' : '#7EE787');
        fgPath.setAttribute('stroke-width', '6');
        fgPath.setAttribute('fill', 'none');
        fgPath.setAttribute('stroke-dasharray', '420');
        fgPath.setAttribute('stroke-dashoffset', '420');
        svg.appendChild(fgPath);
        wires.push(fgPath);

        const pkt = document.createElementNS(svgNS, 'circle');
        pkt.setAttribute('r', '10');
        pkt.setAttribute('fill', idx < 3 ? '#F5B82E' : '#7EE787');
        svg.appendChild(pkt);
        dots.push(pkt);
      });
      canvasBox.appendChild(svg);

      const nodeData = p.nodes || [
        { title: 'GITHUB PROMPT', sub: 'Issue / Repo Spec', x: 310, y: 92, bg: '#2B1513', br: '#EBAF1E' },
        { title: 'CLOUD VM #1', sub: 'Feature Branch', x: 26, y: 365, bg: '#16331F', br: '#7EE787' },
        { title: 'CLOUD VM #2', sub: 'Unit Tests', x: 326, y: 365, bg: '#16331F', br: '#7EE787' },
        { title: 'CLOUD VM #3', sub: 'Bug Fixes', x: 626, y: 365, bg: '#16331F', br: '#7EE787' },
        { title: 'CLEAN PR DIFF', sub: 'Ready To Merge · 0% Local RAM', x: 200, y: 650, bg: '#7B0504', br: '#F8E8BF', w: 540 },
      ];

      nodeData.forEach((nd, i) => {
        const box = el('div', '');
        const w = nd.w || 276;
        box.style.cssText =
          `position:absolute;left:${nd.x}px;top:${nd.y}px;width:${w}px;padding:18px 20px;border-radius:18px;` +
          `background:${nd.bg};border:3px solid ${nd.br};color:#F8E8BF;box-shadow:0 12px 30px rgba(0,0,0,0.4);`;
        box.innerHTML = `<div style="font-size:24px;font-weight:900;color:${nd.br};">${nd.title}</div><div style="font-size:21px;font-weight:600;margin-top:4px;opacity:0.92;">${nd.sub}</div>`;
        canvasBox.appendChild(box);
        M.enter(box, { at: startF + i * 7, frames: 11, from: { scale: 0.78, y: 24, opacity: 0 }, ease: 'popOver' });
      });

      // Deterministic packet & stroke draw tied cleanly to M frame progression
      M.kf(canvasBox, 'opacity', [[startF, 0], [startF + 6, 1]], { ease: 'softLand' });
      const drawWire = function (t) {
        const fr = Math.floor(t * 30 + 1e-6);
        wires.forEach((wEl, i) => {
          const u = Math.min(1, Math.max(0, (fr - (startF + 8 + i * 5)) / 24));
          wEl.setAttribute('stroke-dashoffset', String(Math.round(420 * (1 - u))));
          const dEl = dots[i];
          const len = wEl.getTotalLength();
          const pt = wEl.getPointAtLength(len * ((u * 1.4) % 1));
          dEl.setAttribute('cx', pt.x.toFixed(1));
          dEl.setAttribute('cy', pt.y.toFixed(1));
          dEl.style.opacity = u > 0.02 && fr >= startF && fr <= endF ? '1' : '0';
        });
      };
      // Register frame callback through M via helper attribute or dummy pulse
      M._customCallbacks.push(drawWire);

      wrap.appendChild(canvasBox);
      fg.appendChild(wrap);
      return;
    }

    if (type === 'code_terminal') {
      const wrap = el('div', 'v4-terminal');
      wrap.style.cssText = 'margin-top:24px;min-height:920px;';
      const bar = el('div', 'v4-terminal-bar', `<span>${p.filename || 'claude_config.json'}</span><span>${p.status_pill || 'DEVELOPER MODE'}</span>`);
      const body = el('div', 'v4-terminal-body');
      const codeWrap = el('div', '');
      codeWrap.style.cssText = 'position:relative;min-height:320px;';
      const codeBox = el('div', '');
      codeBox.style.cssText = 'position:relative;font-size:27px;line-height:1.58;';
      codeBox.innerHTML = p.code_html || '';
      const caret = el('span', '');
      caret.style.cssText = 'position:absolute;left:0;top:0;width:14px;height:34px;background:#EBAF1E;display:inline-block;';
      codeWrap.appendChild(codeBox);
      codeWrap.appendChild(caret);

      const termDiv = el('div', '');
      termDiv.style.cssText = 'margin-top:34px;padding-top:28px;border-top:2px dashed rgba(235,175,30,0.3);display:flex;flex-direction:column;gap:16px;';
      (p.terminal_logs || []).forEach((lg, idx) => {
        const row = el('div', 'v4-code-line' + (lg.active ? ' is-active' : ''), `<span style="color:${lg.color || '#7EE787'};font-weight:700;">${lg.prefix || '$'}</span><span>${lg.text}</span>`);
        termDiv.appendChild(row);
        M.enter(row, { at: startF + Math.round(durF * 0.42) + idx * 8, frames: 9, from: { x: -40, opacity: 0 }, ease: 'softLand' });
      });

      body.appendChild(codeWrap);
      body.appendChild(termDiv);
      wrap.appendChild(bar);
      wrap.appendChild(body);
      fg.appendChild(wrap);

      M.enter(wrap, { at: startF, frames: 12, from: { y: 80, opacity: 0 }, ease: 'softLand' });
      const evFrames = M.type(codeBox, {
        at: startF + 8,
        cps: p.cps || 28,
        style: 'compose',
        caret,
        caretOff: startF + Math.round(durF * 0.44),
        seed: 19,
        accentNewest: { color: '#F5B82E', frames: 3 },
      });
      return;
    }

    if (type === 'browser_demo' || type === 'api_flow' || type === 'ui_morph') {
      const wrap = el('div', 'v4-browser');
      wrap.style.cssText = 'margin-top:18px;min-height:940px;position:relative;';
      const bar = el(
        'div',
        'v4-browser-bar',
        '<span class="v4-dot" style="background:#AE0805;"></span>' +
          '<span class="v4-dot" style="background:#EBAF1E;"></span>' +
          '<span class="v4-dot" style="background:#168A35;"></span>' +
          `<div class="v4-url-pill">${p.url || 'https://app.studio.ai/workspace'}</div>`
      );
      const inner = el('div', '');
      inner.style.cssText = 'padding:34px;display:flex;flex-direction:column;gap:24px;';

      // Primary action row
      const banner = el('div', '');
      banner.style.cssText = 'padding:26px 30px;border-radius:18px;background:#240806;color:#F8E8BF;display:flex;justify-content:space-between;align-items:center;';
      banner.innerHTML = `<div><div style="font-size:21px;color:#EBAF1E;font-weight:800;">${p.panel_kicker || 'WORKSPACE'}</div><div style="font-size:36px;font-weight:900;margin-top:4px;">${p.panel_title || ''}</div></div><div class="v4-btn-cta" style="padding:16px 28px;border-radius:14px;background:#AE0805;color:#F8E8BF;font-size:26px;font-weight:900;">${p.cta_btn || 'RUN ACTION'}</div>`;
      inner.appendChild(banner);

      // Step/Model rows
      const list = el('div', '');
      list.style.cssText = 'display:flex;flex-direction:column;gap:16px;';
      (p.rows || []).forEach((rw, idx) => {
        const item = el('div', '');
        item.style.cssText =
          'display:flex;justify-content:space-between;align-items:center;padding:22px 26px;border-radius:16px;' +
          'background:#FFFFFF;border:2px solid rgba(36,8,6,0.16);';
        item.innerHTML = `<div><div style="font-size:30px;font-weight:900;color:#240806;">${rw.name}</div><div style="font-size:22px;color:#6E3A32;font-weight:700;margin-top:3px;">${rw.sub || ''}</div></div>` +
          `<div class="v4-badge" style="background:${rw.tag_bg || '#168A35'};color:#FFFFFF;font-size:24px;">${rw.tag || 'READY'}</div>`;
        list.appendChild(item);
        M.enter(item, { at: startF + 14 + idx * 6, frames: 10, from: { y: 30, opacity: 0 }, ease: 'softLand' });
      });
      inner.appendChild(list);

      // Status pill bar / API 200 OK result
      if (p.result_pill) {
        const resBar = el('div', '');
        resBar.style.cssText = 'padding:22px 28px;border-radius:16px;background:#168A35;color:#FFFFFF;font-size:30px;font-weight:900;text-align:center;';
        resBar.textContent = p.result_pill;
        inner.appendChild(resBar);
        M.enter(resBar, { at: startF + Math.round(durF * 0.52), frames: 10, from: { scale: 0.85, opacity: 0 }, ease: 'popOver' });
      }

      wrap.appendChild(bar);
      wrap.appendChild(inner);
      fg.appendChild(wrap);

      // Cursor choreography clicking the button cleanly with interactive ripple ring
      const btn = banner.querySelector('.v4-btn-cta');
      const cur = createCursorSVG();
      const ring = el('div', 'v4-click-ring');
      ring.style.cssText = 'left:742px;top:185px;width:44px;height:44px;margin-left:-22px;margin-top:-22px;border:5px solid #168A35;';
      wrap.appendChild(ring);
      wrap.appendChild(cur);
      const clickAt = startF + Math.round(durF * 0.38);
      M.cursor(cur, {
        keys: [
          [startF + 4, 240, 620, 1, 0],
          [clickAt - 2, 740, 175, 1, -6],
          [clickAt + 10, 740, 175, 1, 0],
          [endF - 4, 520, 420, 0.9, 0],
        ],
        hideAt: endF,
      });
      M.kf(ring, 'scale', [[clickAt, 0.3], [clickAt + 14, 3.2, 'softLand']]);
      M.kf(ring, 'opacity', [[clickAt - 1, 0], [clickAt + 1, 0.95], [clickAt + 14, 0]]);
      if (btn) {
        M.press(cur, btn, {
          at: clickAt,
          frames: 3,
          targetStep: { backgroundColor: '#168A35' },
          release: false,
        });
      }
      M.enter(wrap, { at: startF, frames: 11, from: { y: 70, opacity: 0 }, ease: 'softLand' });
      return;
    }

    if (type === 'data_viz') {
      const wrap = el('div', 'v4-browser');
      wrap.style.cssText = 'margin-top:34px;padding:42px;min-height:820px;display:flex;flex-direction:column;gap:30px;justify-content:center;';
      (p.bars || []).forEach((b, idx) => {
        const grp = el('div', '');
        grp.innerHTML = `<div style="display:flex;justify-content:space-between;font-size:30px;font-weight:900;margin-bottom:10px;color:#240806;"><span>${b.label}</span><span style="color:${b.color || '#AE0805'};">${b.value_text}</span></div>`;
        const track = el('div', '');
        track.style.cssText = 'width:100%;height:44px;border-radius:14px;background:rgba(36,8,6,0.12);overflow:hidden;';
        const fill = el('div', '');
        fill.style.cssText = `height:100%;width:${b.pct || 80}%;border-radius:14px;background:${b.color || '#AE0805'};transform-origin:left center;`;
        track.appendChild(fill);
        grp.appendChild(track);
        wrap.appendChild(grp);
        M.enter(fill, { at: startF + 8 + idx * 8, frames: 18, from: { scaleX: 0 }, ease: 'softLand' });
      });
      fg.appendChild(wrap);
      M.enter(wrap, { at: startF, frames: 10, from: { scale: 0.94, opacity: 0 }, ease: 'softLand' });
      return;
    }

    if (type === 'dynamic_cta') {
      // Dynamic CTA: interactive comment simulation + follow check + clean @shyam.decode outro badge
      const wrap = el('div', '');
      wrap.style.cssText = 'margin-top:30px;display:flex;flex-direction:column;gap:28px;align-items:center;';

      const card = el('div', 'v4-browser');
      card.style.cssText = 'width:100%;padding:44px;text-align:center;background:#FFFDF5;';
      card.innerHTML =
        `<div class="v4-badge" style="background:#AE0805;color:#F8E8BF;margin-bottom:18px;font-size:24px;">STEP 1 · FOLLOW + COMMENT</div>` +
        `<div style="font-size:32px;font-weight:800;color:#240806;margin-bottom:20px;">Comment Box Preview</div>`;

      const inputBox = el('div', '');
      inputBox.style.cssText = 'width:100%;padding:24px 30px;border-radius:18px;background:#F3E5BD;border:3px solid #240806;display:flex;justify-content:space-between;align-items:center;';
      const typedEl = el('div', '', p.keyword || 'JULES');
      typedEl.style.cssText = 'font-family:Consolas,monospace;font-size:46px;font-weight:900;color:#AE0805;letter-spacing:2px;';
      const sendBtn = el('div', '', 'SEND -> DM');
      sendBtn.style.cssText = 'padding:16px 26px;border-radius:14px;background:#168A35;color:#FFFFFF;font-size:26px;font-weight:900;';
      inputBox.appendChild(typedEl);
      inputBox.appendChild(sendBtn);
      card.appendChild(inputBox);

      const dmRow = el('div', '');
      dmRow.style.cssText = 'margin-top:28px;padding:24px 28px;border-radius:18px;background:#168A35;color:#FFFFFF;font-size:30px;font-weight:900;';
      dmRow.textContent = p.dm_preview || 'Direct setup guide & prompts sent to your DM!';
      card.appendChild(dmRow);

      // Delivery confirmation bar sweeps smoothly up to endF - 25 so G3 end hold sits cleanly ~0.85s (<= 1.40s)
      const progTrack = el('div', '');
      progTrack.style.cssText = 'margin-top:20px;width:100%;height:14px;border-radius:999px;background:rgba(36,8,6,0.12);overflow:hidden;';
      const progFill = el('div', '');
      progFill.style.cssText = 'width:100%;height:100%;border-radius:999px;background:linear-gradient(90deg,#AE0805,#EBAF1E,#168A35);transform-origin:left center;';
      progTrack.appendChild(progFill);
      card.appendChild(progTrack);

      const outroHandle = el('div', 'v4-outro-handle', '@shyam.decode');
      wrap.appendChild(card);
      wrap.appendChild(outroHandle);
      fg.appendChild(wrap);

      M.enter(card, { at: startF, frames: 11, from: { y: 60, opacity: 0 }, ease: 'popOver' });
      M.type(typedEl, { at: startF + 10, cps: 10, style: 'compose', seed: 31 });
      const btnClickAt = startF + Math.round(durF * 0.36);
      M.enter(sendBtn, { at: btnClickAt - 2, frames: 6, from: { scale: 0.9 }, ease: 'popOver' });
      const dmAt = startF + Math.round(durF * 0.48);
      M.enter(dmRow, { at: dmAt, frames: 14, from: { y: 36, scale: 0.9, opacity: 0 }, ease: 'popOver' });
      const settleAt = Math.max(dmAt + 14, endF - 26);
      M.kf(progFill, 'scaleX', [[dmAt, 0.04], [settleAt, 1.0, 'cruise']]);
      M.kf(card, 'scale', [[startF + 12, 1.0], [settleAt, 1.045, 'cruise']]);
      const outroAt = Math.max(dmAt + 12, settleAt - 18);
      M.enter(outroHandle, { at: outroAt, frames: 14, from: { y: 24, scale: 0.84, opacity: 0 }, ease: 'popOver' });
      return;
    }
  }

  /* ---- Master Deck Builder ---- */
  function createEditorialFilm(spec) {
    const fps = spec.fps || 30;
    const width = spec.width || 1080;
    const height = spec.height || 1920;
    const duration = spec.duration;
    const seed = spec.seed || 20260401;
    const rng = mulberry32(seed);

      const origRoot = document.getElementById('main') || document.getElementById('film') || document.body;
      origRoot.id = 'main';
      origRoot.setAttribute('data-composition-id', 'main');
      origRoot.setAttribute('data-start', '0');
      origRoot.setAttribute('data-duration', String(duration));
      origRoot.setAttribute('data-width', String(width));
      origRoot.setAttribute('data-height', String(height));
      const root = origRoot;
      root.className = 'v4-viewport';
      root.innerHTML = '';

      const M = Motion.film({ fps, duration, width, height, clock: 'smooth' });
      M._customCallbacks = [];
      let customTime = 0;
      const customClock = {};
      Object.defineProperty(customClock, 't', {
        get() { return customTime; },
        set(v) {
          customTime = v;
          M._customCallbacks.forEach((fn) => fn(v));
        },
      });
      M.tl.fromTo(
        customClock,
        { t: 0 },
        { t: duration, duration, ease: 'none', immediateRender: false, lazy: false },
        0
      );

    const heroPromises = [];
    const sceneEls = [];

    // Shared 100% deterministic audio- & interaction-reactive backdrop canvas (270x480 silky-scaled -> 1080x1920)
    const bgCanvas = document.createElement('canvas');
    bgCanvas.width = 270;
    bgCanvas.height = 480;
    bgCanvas.className = 'v4-reactive-bg';
    root.appendChild(bgCanvas);
    const bgCtx = bgCanvas.getContext('2d');
    const bgMotes = [];
    for (let i = 0; i < 28; i++) {
      bgMotes.push({
        x: rng(),
        y: rng(),
        r: 1.4 + rng() * 3.8,
        sp: 0.03 + rng() * 0.07,
        ph: rng() * Math.PI * 2,
        warm: rng() > 0.4,
      });
    }

    function drawInteractiveBackdrop(t) {
      if (!bgCtx) return;
      const bw = 270, bh = 480;
      const fr = Math.floor(t * fps + 1e-6);
      const tau = fr / fps;
      let activeSc = spec.scenes[0] || {};
      for (let i = 0; i < spec.scenes.length; i++) {
        const s = spec.scenes[i];
        if (tau >= s.start - 1e-4 && tau < s.end + 1e-4) {
          activeSc = s;
          break;
        }
      }
      const isRed = !!activeSc.is_red;
      const dur = Math.max(0.5, (activeSc.end || duration) - (activeSc.start || 0));
      const u = Math.min(1, Math.max(0, (tau - (activeSc.start || 0)) / dur));
      const localT = Math.max(0, tau - (activeSc.start || 0));
      const fx = activeSc.bg_fx || (activeSc.component === 'audio_denoise_spectrum' ? 'laser_sweep' : (activeSc.component === 'browser_demo' || activeSc.component === 'api_flow' ? 'click_bloom' : 'editorial_flow'));

      const theme = activeSc.theme || (isRed ? 'crimson' : 'cream');
      // 1. Dynamic base gradient supporting obsidian_ember, emerald_proof, crimson, and cream palettes
      const baseG = bgCtx.createLinearGradient(0, 0, bw * 0.4, bh);
      if (theme === 'obsidian_ember') {
        baseG.addColorStop(0, '#260807');
        baseG.addColorStop(0.5, '#140505');
        baseG.addColorStop(1, '#3B0807');
      } else if (theme === 'emerald_proof') {
        baseG.addColorStop(0, '#092B1E');
        baseG.addColorStop(0.55, '#071F16');
        baseG.addColorStop(1, '#0F4730');
      } else if (isRed) {
        baseG.addColorStop(0, '#A80B07');
        baseG.addColorStop(0.55, '#780403');
        baseG.addColorStop(1, '#330303');
      } else {
        baseG.addColorStop(0, '#FFF8E1');
        baseG.addColorStop(0.55, '#EED898');
        baseG.addColorStop(1, '#DEC06F');
      }
      bgCtx.fillStyle = baseG;
      bgCtx.fillRect(0, 0, bw, bh);

      // 2. Orbiting volumetric gradient blobs (interactive state hues)
      const blobA_x = bw * (0.5 + 0.32 * Math.sin(tau * 0.85));
      const blobA_y = bh * (0.28 + 0.14 * Math.cos(tau * 0.65));
      const blobB_x = bw * (0.5 + 0.35 * Math.cos(tau * 0.72 + 1.4));
      const blobB_y = bh * (0.68 + 0.15 * Math.sin(tau * 0.92));

      let shiftClean = 0;
      if (fx === 'laser_sweep') {
        shiftClean = Math.min(1, Math.max(0, (localT - 0.6) / 2.6));
      } else if (fx === 'click_bloom') {
        shiftClean = Math.min(1, Math.max(0, (u - 0.38) / 0.18));
      } else if (activeSc.component === 'dynamic_cta') {
        shiftClean = Math.min(1, Math.max(0, (u - 0.45) / 0.25));
      }

      const gA = bgCtx.createRadialGradient(blobA_x, blobA_y, 8, blobA_x, blobA_y, 210);
      if (isRed) {
        const emAlpha = (0.18 + shiftClean * 0.34).toFixed(3);
        const redAlpha = (0.48 * (1 - shiftClean * 0.7)).toFixed(3);
        gA.addColorStop(0, shiftClean > 0.35 ? `rgba(22, 138, 53, ${emAlpha})` : `rgba(255, 106, 61, ${redAlpha})`);
        gA.addColorStop(0.55, `rgba(235, 175, 30, ${(0.16 + shiftClean * 0.12).toFixed(3)})`);
        gA.addColorStop(1, 'rgba(0,0,0,0)');
      } else {
        gA.addColorStop(0, shiftClean > 0.35 ? 'rgba(22, 138, 53, 0.24)' : 'rgba(235, 175, 30, 0.34)');
        gA.addColorStop(0.6, 'rgba(174, 8, 5, 0.10)');
        gA.addColorStop(1, 'rgba(236,215,148,0)');
      }
      bgCtx.fillStyle = gA;
      bgCtx.fillRect(0, 0, bw, bh);

      const gB = bgCtx.createRadialGradient(blobB_x, blobB_y, 6, blobB_x, blobB_y, 200);
      if (isRed) {
        gB.addColorStop(0, 'rgba(235, 175, 30, 0.28)');
        gB.addColorStop(0.55, 'rgba(198, 18, 13, 0.24)');
        gB.addColorStop(1, 'rgba(0,0,0,0)');
      } else {
        gB.addColorStop(0, 'rgba(174, 8, 5, 0.16)');
        gB.addColorStop(0.6, 'rgba(245, 184, 46, 0.22)');
        gB.addColorStop(1, 'rgba(236,215,148,0)');
      }
      bgCtx.fillStyle = gB;
      bgCtx.fillRect(0, 0, bw, bh);

      // 3. Soft architectural wave ribbons moving cleanly behind cards
      bgCtx.save();
      for (let rIdx = 0; rIdx < 4; rIdx++) {
        bgCtx.beginPath();
        const baseY = bh * (0.22 + rIdx * 0.19);
        const amp = 16 + rIdx * 5;
        for (let x = 0; x <= bw; x += 10) {
          const yy = baseY + Math.sin(x * 0.025 + tau * (1.1 + rIdx * 0.25) + rIdx) * amp;
          if (x === 0) bgCtx.moveTo(x, yy);
          else bgCtx.lineTo(x, yy);
        }
        bgCtx.strokeStyle = isRed
          ? (shiftClean > 0.5 ? `rgba(126, 231, 135, ${(0.09 + rIdx * 0.02).toFixed(2)})` : `rgba(245, 184, 46, ${(0.11 + rIdx * 0.02).toFixed(2)})`)
          : `rgba(174, 8, 5, ${(0.06 + rIdx * 0.015).toFixed(3)})`;
        bgCtx.lineWidth = 1.5;
        bgCtx.stroke();
      }
      bgCtx.restore();

      // 4. Interactive shockwave rings (radiating on click_bloom / CTA trigger / laser clean snap)
      if (shiftClean > 0.02 && shiftClean < 0.99) {
        const rad = 20 + shiftClean * 290;
        const fade = (1 - shiftClean) * 0.45;
        bgCtx.beginPath();
        bgCtx.arc(bw * 0.5, bh * 0.46, rad, 0, Math.PI * 2);
        bgCtx.strokeStyle = isRed ? `rgba(126, 231, 135, ${fade.toFixed(3)})` : `rgba(22, 138, 53, ${fade.toFixed(3)})`;
        bgCtx.lineWidth = 4;
        bgCtx.stroke();
      }

      // 5. Floating editorial ambient dust motes
      for (let m = 0; m < bgMotes.length; m++) {
        const mt = bgMotes[m];
        const px = ((mt.x + Math.sin(tau * 0.4 + mt.ph) * 0.04 + 1) % 1) * bw;
        const py = ((mt.y - tau * mt.sp + 10) % 1) * bh;
        const alpha = 0.22 + 0.18 * Math.sin(tau * 2.1 + mt.ph);
        bgCtx.fillStyle = isRed
          ? (mt.warm ? `rgba(248, 232, 191, ${alpha.toFixed(2)})` : `rgba(235, 175, 30, ${alpha.toFixed(2)})`)
          : (mt.warm ? `rgba(174, 8, 5, ${(alpha * 0.45).toFixed(2)})` : `rgba(22, 138, 53, ${(alpha * 0.45).toFixed(2)})`);
        bgCtx.beginPath();
        bgCtx.arc(px, py, mt.r * 0.65, 0, Math.PI * 2);
        bgCtx.fill();
      }
    }
    M._customCallbacks.push(drawInteractiveBackdrop);

    spec.scenes.forEach((sc, idx) => {
      const startF = Math.round(sc.start * fps);
      const endF = Math.round(sc.end * fps);
      const plateCls = sc.is_red ? 'v4-plate v4-plate--red' : 'v4-plate v4-plate--cream';

      const sceneEl = el('section', 'v4-scene ' + plateCls);
      sceneEl.id = sc.id || 'scene_' + idx;
      sceneEl.setAttribute('data-scene-id', sceneEl.id);
      sceneEl.appendChild(createPaperLayer(seed + idx * 17, !!sc.is_red));

      const rig = el('div', 'v4-camera-rig');
      sceneEl.appendChild(rig);

      const isFrame0 = idx === 0 && startF === 0;
      buildHeader(M, rig, sc, startF, fps, isFrame0);

      const stage = el('div', 'v4-stage');
      if (isFrame0) {
        stage.style.top = '540px';
        stage.style.height = '940px';
      }
      const heroHost = el('div', 'v4-hero3d-host');
      const fg = el('div', 'v4-stage-fg');
      stage.appendChild(heroHost);
      stage.appendChild(fg);
      rig.appendChild(stage);

      if (sc.hero3d) {
        buildHero3D(M, heroHost, sc.hero3d, !!sc.is_red, sc.start, sc.end, spec.hero3d_module_url, heroPromises);
      }

      renderComponent(M, fg, sc, startF, endF, rng, {
        evidenceMediaMap: spec.evidence_media_map || {},
      });

      if (sc.camera_keys) {
        applySceneCamera(M, rig, startF, endF, sc.camera_keys);
      }

      root.appendChild(sceneEl);
      M.show(sceneEl, startF, endF);
      sceneEls.push({ id: sceneEl.id, el: sceneEl, start: sc.start, end: sc.end, startF, endF });
    });

    // Voice-Synced Caption Pill (strictly synchronized to voice chunk timestamps)
    const capPill = el('div', 'v4-caption-pill');
    capPill.id = 'v4-caption-pill';
    root.appendChild(capPill);
    const captions = spec.captions || [];

    function renderCaptionAt(t) {
      let active = null;
      for (let i = 0; i < captions.length; i++) {
        if (t >= captions[i].start - 0.04 && t <= captions[i].end + 0.05) {
          active = captions[i];
          break;
        }
      }
      if (!active && captions.length) {
        active = captions[captions.length - 1];
      }
      if (!active) {
        capPill.style.visibility = 'hidden';
        return;
      }
      capPill.style.visibility = 'visible';
      const html = active.html || active.text || '';
      if (capPill.getAttribute('data-cap-id') !== String(active.id)) {
        capPill.setAttribute('data-cap-id', String(active.id));
        capPill.innerHTML = html;
      }
    }

    // Register deterministic caption renderer into customClock so window.__seek, M.seek, selfTest, and tl.seek all drive captions cleanly
    M._customCallbacks.push(renderCaptionAt);

    const origSeek = global.__seek;
    if (typeof origSeek === 'function') {
      global.__seek = function (t) {
        origSeek(t);
        const tNum = typeof t === 'number' ? t : 0;
        renderCaptionAt(tNum);
        M._customCallbacks.forEach((fn) => fn(tNum));
      };
    }

    // Wait for fonts + all procedural 3D assets, then register ready + inspector
    const readyPromise = Promise.all([document.fonts.ready].concat(heroPromises)).then(() => {
      if (typeof global.__seek === 'function') global.__seek(0);
      Motion.loaded();
      return M;
    });

    global.__V4_FILM = {
      M,
      readyPromise,
      inspectAt(t) {
        if (typeof global.__seek === 'function') global.__seek(t);
        const vpRect = { left: 0, top: 0, right: width, bottom: height };
        const visibleScenes = sceneEls.filter((s) => {
          const st = getComputedStyle(s.el);
          return st.visibility !== 'hidden' && parseFloat(st.opacity) > 0.01;
        });
        const issues = [];
        const textBoxes = [];
        visibleScenes.forEach((sc) => {
          const all = sc.el.querySelectorAll('.v4-eyebrow, .v4-headline, .v4-badge, .v4-big-stat, .v4-terminal-bar, .v4-url-pill');
          all.forEach((node) => {
            const r = node.getBoundingClientRect();
            if (r.width <= 1 || r.height <= 1) return;
            if (r.right > width + 2 || r.left < -2 || r.bottom > height + 2 || r.top < -2) {
              issues.push({ type: 'viewport_clip', text: node.textContent.trim().slice(0, 40), rect: [r.left, r.top, r.right, r.bottom] });
            }
            if (node.scrollWidth > node.clientWidth + 4 && !node.closest('.v4-headline-mask')) {
              issues.push({ type: 'horizontal_overflow', text: node.textContent.trim().slice(0, 40) });
            }
            const fs = parseFloat(getComputedStyle(node).fontSize || '20');
            if (fs < 20) {
              issues.push({ type: 'small_text', fontSize: fs, text: node.textContent.trim().slice(0, 40) });
            }
            if (r.bottom > 1510 && !node.closest('.v4-caption-pill')) {
              issues.push({ type: 'caption_collision', rectBottom: r.bottom, text: node.textContent.trim().slice(0, 40) });
            }
            textBoxes.push({ text: node.textContent.trim().slice(0, 32), rect: [r.left, r.top, r.right, r.bottom] });
          });
        });
        // Check Frame 0 3:4 safe crop for headline + hero
        if (Math.abs(t) < 0.05 && visibleScenes.length) {
          const hl = visibleScenes[0].el.querySelector('.v4-headline');
          if (hl) {
            const hr = hl.getBoundingClientRect();
            if (hr.top < 240 && hr.bottom > 1680) {
              issues.push({ type: 'frame0_3x4_bounds', top: hr.top, bottom: hr.bottom });
            }
          }
        }
        return {
          t,
          activeScenes: visibleScenes.map((s) => s.id),
          captionVisible: getComputedStyle(capPill).visibility !== 'hidden',
          captionRect: capPill.getBoundingClientRect().toJSON(),
          issueCount: issues.length,
          issues,
        };
      },
      runSelfTest(samples) {
        return Motion.selfTest(M, { samples: samples || 8 });
      },
    };

    return global.__V4_FILM;
  }

  global.EditorialV4 = {
    createEditorialFilm,
    mulberry32,
  };
})(window);
