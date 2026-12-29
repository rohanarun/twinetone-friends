"""HTML/CSS/JS rendering for Twintone Friends 3D directory, character profile, and full-screen 3D chat.
Styled to match getsupers.com/friends Cabinet Grotesk white/black editorial design system.
"""

from __future__ import annotations

import html
import json
import urllib.parse
from typing import Any, Dict, List, Tuple

FONT_LINKS = (
    '<link rel="preconnect" href="https://api.fontshare.com" />'
    '<link rel="stylesheet" href="https://api.fontshare.com/v2/css?f[]=cabinet-grotesk@400,500,700,800,900&display=swap" />'
)


def _esc(value: Any) -> str:
    return html.escape(str(value or ""), quote=True)


def _initials(name: str) -> str:
    parts = [p for p in str(name or "").split() if p]
    if not parts:
        return "3D"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[1][0]).upper()


def _avatar_svg_data_uri(name: str, c1: str, c2: str) -> str:
    ini = html.escape(_initials(name))
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240">'
        f'<defs>'
        f'<linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{c1}"/><stop offset="100%" stop-color="{c2}"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<rect width="240" height="240" fill="url(#g)"/>'
        f'<text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle" '
        f'fill="#ffffff" font-family="Cabinet Grotesk,system-ui,-apple-system,sans-serif" '
        f'font-size="82" font-weight="800" letter-spacing="-2">{ini}</text>'
        f'</svg>'
    )
    return "data:image/svg+xml;utf8," + urllib.parse.quote(svg)


def _create_character_modal_html() -> str:
    return """
  <style>
    .create-modal-backdrop {
      display: none;
      position: fixed;
      inset: 0;
      z-index: 90;
      background: rgba(0, 0, 0, 0.48);
      backdrop-filter: blur(8px);
      align-items: center;
      justify-content: center;
      padding: 20px;
    }
    .create-modal-backdrop.open { display: flex; }
    .create-modal-card {
      width: 100%;
      max-width: 490px;
      background: #ffffff;
      border: 1px solid #dedede;
      border-radius: 24px;
      padding: 26px 24px 22px;
      box-shadow: 0 26px 80px rgba(0, 0, 0, 0.16);
      max-height: 90dvh;
      overflow-y: auto;
      text-align: left;
      color: #000000;
    }
    .create-modal-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 16px;
    }
    .create-modal-head h3 {
      margin: 0;
      font-family: 'Cabinet Grotesk', -apple-system, BlinkMacSystemFont, sans-serif;
      font-size: 26px;
      font-weight: 800;
      letter-spacing: -0.03em;
      color: #000000;
    }
    .create-close-btn {
      width: 36px;
      height: 36px;
      border-radius: 999px;
      border: 1px solid #dedede;
      background: #ffffff;
      color: #000000;
      font-size: 18px;
      cursor: pointer;
    }
    .create-close-btn:hover { background: #f2f2f2; }
    .create-form { display: flex; flex-direction: column; gap: 13px; }
    .create-field { display: flex; flex-direction: column; gap: 6px; }
    .create-field label { font-size: 13px; font-weight: 700; color: #111111; }
    .create-field input,
    .create-field select,
    .create-field textarea {
      width: 100%;
      background: #ffffff;
      border: 1px solid #dedede;
      border-radius: 14px;
      padding: 11px 14px;
      color: #000000;
      font-family: inherit;
      font-size: 14.5px;
      outline: none;
    }
    .create-field input:focus,
    .create-field select:focus,
    .create-field textarea:focus { border-color: #000000; }
    .create-row { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
    .create-err { color: #dc2626; font-size: 13px; min-height: 18px; }
    .create-submit-btn {
      width: 100%;
      min-height: 46px;
      padding: 12px 18px;
      border-radius: 999px;
      border: 0;
      background: #000000;
      color: #ffffff;
      font-family: inherit;
      font-size: 15px;
      font-weight: 700;
      cursor: pointer;
    }
    .create-submit-btn:hover { opacity: 0.86; }
    .create-submit-btn:disabled { opacity: 0.5; cursor: not-allowed; }
    @media (max-width: 520px) {
      .create-modal-card { padding: 20px 16px 18px; }
      .create-row { grid-template-columns: 1fr; }
    }
  </style>
  <div class="create-modal-backdrop" id="createCharModal" role="dialog" aria-modal="true" aria-labelledby="createCharTitle">
    <div class="create-modal-card">
      <div class="create-modal-head">
        <h3 id="createCharTitle">Create 3D Avatar</h3>
        <button type="button" class="create-close-btn" id="closeCreateCharBtn" aria-label="Close">&times;</button>
      </div>
      <form class="create-form" id="createCharForm">
        <div class="create-field">
          <label for="ccName">Person / Character Name *</label>
          <input id="ccName" name="name" type="text" required minlength="2" maxlength="80" placeholder="e.g. Carl Jung" />
        </div>
        <div class="create-row">
          <div class="create-field">
            <label for="ccSeries">Era / Field (optional)</label>
            <input id="ccSeries" name="series" type="text" maxlength="60" placeholder="e.g. Analytical Psychology" />
          </div>
          <div class="create-field">
            <label for="ccCategory">Category</label>
            <select id="ccCategory" name="category">
              <option value="science">science</option>
              <option value="history">history</option>
              <option value="music">music</option>
              <option value="philosophy">philosophy</option>
              <option value="literature">literature</option>
              <option value="art">art</option>
              <option value="sports">sports</option>
              <option value="exploration">exploration</option>
              <option value="business">business</option>
            </select>
          </div>
        </div>
        <div class="create-field">
          <label for="ccTagline">Short Tagline (optional)</label>
          <input id="ccTagline" name="tagline" type="text" maxlength="120" placeholder="e.g. Explorer of archetypes and the collective unconscious" />
        </div>
        <div class="create-field">
          <label for="ccDetails">Personality &amp; Voice *</label>
          <textarea id="ccDetails" name="details" rows="4" required minlength="5" maxlength="2000" placeholder="Describe their voice, background, mannerisms, and how they speak..."></textarea>
        </div>
        <div class="create-field">
          <label for="ccGreeting">Opening Message (optional)</label>
          <input id="ccGreeting" name="greeting" type="text" maxlength="500" placeholder="e.g. Tell me the last dream you remember." />
        </div>
        <div class="create-err" id="ccError"></div>
        <button type="submit" class="create-submit-btn" id="ccSubmitBtn">Create &amp; Launch 3D Chat</button>
      </form>
    </div>
  </div>
  <script>
    (function() {
      const modal = document.getElementById('createCharModal');
      const closeBtn = document.getElementById('closeCreateCharBtn');
      const form = document.getElementById('createCharForm');
      const errBox = document.getElementById('ccError');
      const submitBtn = document.getElementById('ccSubmitBtn');
      if (!modal || !form) return;
      function openCreateModal() {
        errBox.textContent = '';
        modal.classList.add('open');
        const nameInput = document.getElementById('ccName');
        if (nameInput) setTimeout(() => nameInput.focus(), 40);
      }
      function closeCreateModal() { modal.classList.remove('open'); }
      document.querySelectorAll('[data-open-create-character]').forEach((el) => {
        el.addEventListener('click', (e) => { e.preventDefault(); openCreateModal(); });
      });
      if (closeBtn) closeBtn.addEventListener('click', closeCreateModal);
      modal.addEventListener('click', (e) => { if (e.target === modal) closeCreateModal(); });
      form.addEventListener('submit', async (e) => {
        e.preventDefault();
        errBox.textContent = '';
        submitBtn.disabled = true;
        submitBtn.textContent = 'Creating 3D Avatar...';
        try {
          const payload = {
            name: document.getElementById('ccName').value.trim(),
            series: document.getElementById('ccSeries').value.trim(),
            category: document.getElementById('ccCategory').value,
            tagline: document.getElementById('ccTagline').value.trim(),
            details: document.getElementById('ccDetails').value.trim(),
            greeting: document.getElementById('ccGreeting').value.trim(),
          };
          const resp = await fetch('/api/friends/create', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
          });
          const data = await resp.json();
          if (!resp.ok || !data.success) {
            errBox.textContent = data.error || 'Could not create avatar.';
            submitBtn.disabled = false;
            submitBtn.textContent = 'Create & Launch 3D Chat';
            return;
          }
          window.location.href = '/friends/' + encodeURIComponent(data.character.slug) + '?chat=1';
        } catch (err) {
          errBox.textContent = 'Network error. Please try again.';
          submitBtn.disabled = false;
          submitBtn.textContent = 'Create & Launch 3D Chat';
        }
      });
    })();
  </script>
"""


def _three_stage_script() -> str:
    return r"""<script type="module">
    import * as THREE from 'three';
    import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
    import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

    const MOOD_COLORS = {
      wave: 0x60a5fa,
      happy: 0x34d399,
      excited: 0xfbbf24,
      laugh: 0xf472b6,
      think: 0x818cf8,
      surprised: 0x38bdf8,
      proud: 0xf59e0b,
      nod: 0x2dd4bf,
      sad: 0x6366f1,
      angry: 0xef4444,
      dance: 0xe879f9,
      bow: 0xa78bfa,
    };

    const canvas = document.getElementById('stage3dCanvas');
    const emotePill = document.getElementById('stage3dEmotePill');
    const stageLayer = document.getElementById('stage3dLayer');

    let initialized = false;
    let enabled = true;
    let visible = false;
    let rafId = null;

    let renderer, scene, camera, rootGroup, characterPivot;
    let rimLight1, rimLight2, keyLight, particles, mixer;
    let riggedBones = { head: [], neck: [], spine: [], leftArm: [], rightArm: [], all: [] };
    let boneRest = new Map();
    let procMouth = null;
    let procProp = null;
    let procEyes = [];
    let nextBlinkAt = 2.4;

    let baseC1 = new THREE.Color((window.DATA && DATA.c1) || '#4f6bff');
    let baseC2 = new THREE.Color((window.DATA && DATA.c2) || '#8b5cf6');
    let targetRimColor = baseC2.clone();

    let clock = new THREE.Clock();
    let currentAnim = 'idle';
    let animStart = 0;
    let animEnd = 0;
    let isThinking = false;
    let isTalking = false;
    let talkUntil = 0;
    let pointerX = 0;
    let pointerY = 0;
    let dragYaw = 0;
    let dragging = false;
    let lastDragX = 0;
    let emoteTimer = null;

    function showEmote(text, durationMs) {
      if (!emotePill || !text) return;
      emotePill.textContent = '\u2728 ' + text;
      emotePill.classList.add('visible');
      clearTimeout(emoteTimer);
      emoteTimer = setTimeout(() => {
        emotePill.classList.remove('visible');
      }, Math.max(1800, durationMs || 3600));
    }

    function classifyRigBones(sceneObj) {
      riggedBones = { head: [], neck: [], spine: [], leftArm: [], rightArm: [], all: [] };
      boneRest = new Map();
      const bones = [];
      sceneObj.updateMatrixWorld(true);
      sceneObj.traverse((child) => {
        if (child.isBone || child.userData.rigRole) {
          const wp = new THREE.Vector3();
          child.getWorldPosition(wp);
          bones.push({ bone: child, pos: wp, role: child.userData.rigRole || '' });
          boneRest.set(child, { rot: child.rotation.clone(), pos: child.position.clone() });
        }
      });
      if (!bones.length) return;

      let minY = Infinity, maxY = -Infinity;
      for (const b of bones) {
        if (b.pos.y < minY) minY = b.pos.y;
        if (b.pos.y > maxY) maxY = b.pos.y;
      }
      const spanY = Math.max(0.01, maxY - minY);

      for (const { bone, pos, role } of bones) {
        riggedBones.all.push(bone);
        if (role && riggedBones[role]) {
          riggedBones[role].push(bone);
          continue;
        }
        const ny = (pos.y - minY) / spanY;
        const name = (bone.name || '').toLowerCase();
        if (name.includes('head') || ny >= 0.80) {
          riggedBones.head.push(bone);
        } else if (name.includes('neck') || (ny >= 0.66 && Math.abs(pos.x) < 0.22)) {
          riggedBones.neck.push(bone);
        } else if (name.includes('left') || (ny >= 0.40 && pos.x < -0.22)) {
          riggedBones.leftArm.push(bone);
        } else if (name.includes('right') || (ny >= 0.40 && pos.x > 0.22)) {
          riggedBones.rightArm.push(bone);
        } else if (ny >= 0.25) {
          riggedBones.spine.push(bone);
        }
      }
    }

    function buildProcedural3DAvatar() {
      const traits = (window.DATA && DATA.traits) || {};
      const skinColor = new THREE.Color(traits.skin || '#f1c7a5');
      const hairColor = new THREE.Color(traits.hair_color || '#292524');
      const outfitMat = new THREE.MeshStandardMaterial({ color: baseC1, roughness: 0.45, metalness: 0.15 });
      const accentMat = new THREE.MeshStandardMaterial({ color: baseC2, roughness: 0.35, metalness: 0.25 });
      const skinMat = new THREE.MeshStandardMaterial({ color: skinColor, roughness: 0.55, metalness: 0.05 });
      const hairMat = new THREE.MeshStandardMaterial({ color: hairColor, roughness: 0.7, metalness: 0.05 });
      const darkMat = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.35, metalness: 0.2 });
      const goldMat = new THREE.MeshStandardMaterial({ color: 0xfbbf24, roughness: 0.25, metalness: 0.85 });
      const whiteMat = new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.3 });

      const root = new THREE.Group();

      // Studio pedestal
      const pedBase = new THREE.Mesh(
        new THREE.CylinderGeometry(0.95, 1.05, 0.12, 48),
        new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.25, metalness: 0.75 })
      );
      pedBase.position.y = -1.28;
      root.add(pedBase);
      const pedRing = new THREE.Mesh(
        new THREE.TorusGeometry(0.98, 0.025, 16, 64),
        new THREE.MeshStandardMaterial({ color: baseC2, emissive: baseC1, emissiveIntensity: 1.2, roughness: 0.2 })
      );
      pedRing.rotation.x = Math.PI / 2;
      pedRing.position.y = -1.21;
      root.add(pedRing);

      // Spine / Torso
      const spine = new THREE.Group();
      spine.userData.rigRole = 'spine';
      spine.position.y = -0.35;
      root.add(spine);

      const torso = new THREE.Mesh(new THREE.CapsuleGeometry(0.42, 0.68, 12, 24), outfitMat);
      torso.position.y = 0.05;
      spine.add(torso);

      const collar = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.055, 12, 32), accentMat);
      collar.rotation.x = Math.PI / 2;
      collar.position.y = 0.45;
      spine.add(collar);

      // Legs / Lower stand
      [-0.18, 0.18].forEach((lx) => {
        const leg = new THREE.Mesh(new THREE.CapsuleGeometry(0.13, 0.55, 8, 16), darkMat);
        leg.position.set(lx, -0.52, 0);
        spine.add(leg);
      });

      // Arms
      const leftArm = new THREE.Group();
      leftArm.userData.rigRole = 'leftArm';
      leftArm.position.set(-0.54, 0.36, 0);
      const lMesh = new THREE.Mesh(new THREE.CapsuleGeometry(0.11, 0.55, 8, 16), outfitMat);
      lMesh.position.y = -0.26;
      const lHand = new THREE.Mesh(new THREE.SphereGeometry(0.11, 16, 16), skinMat);
      lHand.position.y = -0.60;
      leftArm.add(lMesh, lHand);
      leftArm.rotation.z = 0.16;
      spine.add(leftArm);

      const rightArm = new THREE.Group();
      rightArm.userData.rigRole = 'rightArm';
      rightArm.position.set(0.54, 0.36, 0);
      const rMesh = new THREE.Mesh(new THREE.CapsuleGeometry(0.11, 0.55, 8, 16), outfitMat);
      rMesh.position.y = -0.26;
      const rHand = new THREE.Mesh(new THREE.SphereGeometry(0.11, 16, 16), skinMat);
      rHand.position.y = -0.60;
      rightArm.add(rMesh, rHand);
      rightArm.rotation.z = -0.16;
      spine.add(rightArm);

      // Neck & Head
      const neck = new THREE.Group();
      neck.userData.rigRole = 'neck';
      neck.position.y = 0.52;
      spine.add(neck);

      const neckMesh = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.14, 0.22, 20), skinMat);
      neckMesh.position.y = 0.08;
      neck.add(neckMesh);

      const head = new THREE.Group();
      head.userData.rigRole = 'head';
      head.position.y = 0.34;
      neck.add(head);

      const cranium = new THREE.Mesh(new THREE.SphereGeometry(0.36, 32, 32), skinMat);
      cranium.scale.set(0.95, 1.06, 0.96);
      head.add(cranium);

      // Eyes
      procEyes = [];
      [-0.12, 0.12].forEach((ex) => {
        const eyeGroup = new THREE.Group();
        eyeGroup.position.set(ex, 0.04, 0.31);
        const sclera = new THREE.Mesh(new THREE.SphereGeometry(0.052, 16, 16), whiteMat);
        sclera.scale.set(1, 1.15, 0.6);
        const pupil = new THREE.Mesh(new THREE.SphereGeometry(0.028, 14, 14), darkMat);
        pupil.position.z = 0.026;
        eyeGroup.add(sclera, pupil);
        head.add(eyeGroup);
        procEyes.push(eyeGroup);
      });

      // Nose & Mouth
      const nose = new THREE.Mesh(new THREE.ConeGeometry(0.036, 0.10, 12), skinMat);
      nose.rotation.x = Math.PI * 0.42;
      nose.position.set(0, -0.02, 0.35);
      head.add(nose);

      procMouth = new THREE.Mesh(
        new THREE.CapsuleGeometry(0.024, 0.08, 8, 12),
        new THREE.MeshStandardMaterial({ color: 0x991b1b, roughness: 0.5 })
      );
      procMouth.rotation.z = Math.PI / 2;
      procMouth.position.set(0, -0.14, 0.31);
      head.add(procMouth);

      // Hair styles
      const hs = traits.hair_style || 'short_part';
      if (hs !== 'bald') {
        const hairCap = new THREE.Mesh(
          new THREE.SphereGeometry(0.375, 28, 24, 0, Math.PI * 2, 0, Math.PI * 0.58),
          hairMat
        );
        hairCap.position.y = 0.04;
        hairCap.rotation.x = -0.18;
        head.add(hairCap);
        if (hs === 'wild' || hs === 'afro') {
          for (let i = 0; i < 10; i++) {
            const ang = (i / 10) * Math.PI * 2;
            const puff = new THREE.Mesh(new THREE.SphereGeometry(0.15, 14, 14), hairMat);
            puff.position.set(Math.cos(ang) * 0.28, 0.22 + (i % 2) * 0.08, Math.sin(ang) * 0.25);
            head.add(puff);
          }
        } else if (hs === 'wavy_long' || hs === 'braids' || hs === 'dreads') {
          [-0.31, 0.31].forEach((sx) => {
            const side = new THREE.Mesh(new THREE.CapsuleGeometry(0.10, 0.45, 8, 12), hairMat);
            side.position.set(sx, -0.12, -0.04);
            head.add(side);
          });
        } else if (hs === 'bun' || hs === 'updo' || hs === 'topknot') {
          const bun = new THREE.Mesh(new THREE.SphereGeometry(0.15, 16, 16), hairMat);
          bun.position.set(0, 0.38, -0.14);
          head.add(bun);
        }
      }

      // Facial hair
      const fh = traits.facial_hair || 'none';
      if (fh === 'mustache' || fh === 'walrus_mustache' || fh === 'dali_mustache') {
        const must = new THREE.Mesh(new THREE.CapsuleGeometry(0.025, 0.14, 6, 12), hairMat);
        must.rotation.z = Math.PI / 2;
        must.position.set(0, -0.085, 0.335);
        head.add(must);
      } else if (fh === 'beard' || fh === 'long_beard' || fh === 'chin_beard' || fh === 'goatee') {
        const bLen = fh === 'long_beard' ? 0.28 : 0.14;
        const beard = new THREE.Mesh(new THREE.ConeGeometry(0.24, bLen + 0.22, 16), hairMat);
        beard.rotation.x = Math.PI;
        beard.position.set(0, -0.22 - bLen * 0.3, 0.16);
        head.add(beard);
      }

      // Glasses
      const gl = traits.glasses || 'none';
      if (gl !== 'none') {
        const glassMat = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.2, metalness: 0.8 });
        [-0.12, 0.12].forEach((gx) => {
          const rim = new THREE.Mesh(new THREE.TorusGeometry(0.075, 0.012, 10, 24), glassMat);
          rim.position.set(gx, 0.04, 0.355);
          head.add(rim);
        });
        const bridge = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.012, 0.012), glassMat);
        bridge.position.set(0, 0.05, 0.355);
        head.add(bridge);
      }

      // Headwear
      const hw = traits.headwear || 'none';
      if (hw === 'crown' || hw === 'tiara') {
        const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.22, 0.14, 8, 1, true), goldMat);
        crown.position.set(0, 0.42, 0);
        head.add(crown);
      } else if (hw === 'tophat') {
        const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.03, 28), darkMat);
        brim.position.set(0, 0.36, 0);
        const top = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.24, 0.36, 24), darkMat);
        top.position.set(0, 0.54, 0);
        head.add(brim, top);
      } else if (hw === 'fedora' || hw === 'bowler' || hw === 'straw_hat') {
        const hatMat = hw === 'straw_hat' ? goldMat : darkMat;
        const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.03, 28), hatMat);
        brim.position.set(0, 0.34, 0);
        const dome = new THREE.Mesh(new THREE.SphereGeometry(0.26, 24, 16, 0, Math.PI * 2, 0, Math.PI * 0.5), hatMat);
        dome.position.set(0, 0.34, 0);
        head.add(brim, dome);
      } else if (hw === 'laurel') {
        const wreath = new THREE.Mesh(new THREE.TorusGeometry(0.35, 0.03, 10, 32), goldMat);
        wreath.rotation.x = Math.PI / 2 - 0.15;
        wreath.position.set(0, 0.22, 0);
        head.add(wreath);
      } else if (hw === 'beanie' || hw === 'red_beanie') {
        const bMat = hw === 'red_beanie' ? new THREE.MeshStandardMaterial({ color: 0xdc2626, roughness: 0.7 }) : accentMat;
        const cap = new THREE.Mesh(new THREE.SphereGeometry(0.38, 24, 16, 0, Math.PI * 2, 0, Math.PI * 0.55), bMat);
        cap.position.y = 0.08;
        head.add(cap);
      }

      // Floating signature 3D prop
      procProp = new THREE.Mesh(
        new THREE.OctahedronGeometry(0.14, 0),
        new THREE.MeshStandardMaterial({ color: baseC2, emissive: baseC1, emissiveIntensity: 0.7, roughness: 0.2, metalness: 0.6 })
      );
      procProp.position.set(0.95, 0.55, 0.2);
      root.add(procProp);

      characterPivot.add(root);
      classifyRigBones(root);
    }

    function mountCharacterGlb(gltf) {
      const sceneObj = gltf.scene;
      while (characterPivot.children.length) {
        characterPivot.remove(characterPivot.children[0]);
      }

      sceneObj.traverse((child) => {
        if (child.isMesh) {
          child.castShadow = false;
          child.receiveShadow = false;
          if (child.material) {
            const mats = Array.isArray(child.material) ? child.material : [child.material];
            mats.forEach((m) => {
              if (m.map) m.map.colorSpace = THREE.SRGBColorSpace;
              if (typeof m.roughness === 'number') m.roughness = Math.max(0.35, m.roughness);
              if (typeof m.envMapIntensity === 'number') m.envMapIntensity = 0.9;
              m.needsUpdate = true;
            });
          }
        }
      });

      sceneObj.updateMatrixWorld(true);
      const box = new THREE.Box3().setFromObject(sceneObj);
      const size = new THREE.Vector3();
      const center = new THREE.Vector3();
      box.getSize(size);
      box.getCenter(center);

      const maxDim = Math.max(size.y, size.x, size.z, 0.01);
      const normScale = 2.75 / maxDim;
      sceneObj.scale.multiplyScalar(normScale);
      sceneObj.position.set(
        -center.x * normScale,
        -center.y * normScale + 0.28,
        -center.z * normScale
      );

      characterPivot.add(sceneObj);
      classifyRigBones(sceneObj);

      if (gltf.animations && gltf.animations.length) {
        mixer = new THREE.AnimationMixer(sceneObj);
        mixer.clipAction(gltf.animations[0]).play();
      } else {
        mixer = null;
      }
    }

    function blendBoneOffset(bones, dx, dy, dz, damp) {
      for (const bone of bones) {
        const r = boneRest.get(bone);
        if (!r) continue;
        bone.rotation.x += (r.rot.x + dx - bone.rotation.x) * damp;
        bone.rotation.y += (r.rot.y + dy - bone.rotation.y) * damp;
        bone.rotation.z += (r.rot.z + dz - bone.rotation.z) * damp;
      }
    }

    function applyPose(t, dt) {
      if (!characterPivot) return;
      if (mixer) mixer.update(dt);

      const damp = Math.min(1, dt * 6.5);
      const nowMs = performance.now();
      const activeAnim = isThinking ? 'think' : (nowMs < animEnd ? currentAnim : 'idle');
      const animT = (nowMs - animStart) * 0.001;
      const speaking = isTalking || nowMs < talkUntil;

      const breath = Math.sin(t * 1.9);
      let posY = breath * 0.035;
      let posZ = 0;
      let rotY = dragYaw + pointerX * 0.35 + Math.sin(t * 0.6) * 0.08;
      let rotX = pointerY * 0.14 + Math.cos(t * 0.85) * 0.02;
      let rotZ = Math.sin(t * 0.5) * 0.015;

      let headX = pointerY * 0.14;
      let headY = pointerX * 0.24;
      let headZ = 0;
      let spineX = breath * 0.025;
      let spineY = 0;
      let spineZ = 0;
      let lArmZ = 0, rArmZ = 0, rArmX = 0;

      if (speaking) {
        headX += Math.sin(t * 9.0) * 0.05;
        headZ += Math.cos(t * 6.5) * 0.035;
        posY += Math.abs(Math.sin(t * 8.0)) * 0.015;
        if (procMouth) {
          procMouth.scale.set(1, 1 + Math.abs(Math.sin(t * 16.0)) * 1.4, 1);
        }
      } else if (procMouth) {
        procMouth.scale.set(1, 1, 1);
      }

      if (procEyes.length) {
        if (t > nextBlinkAt) {
          if (t < nextBlinkAt + 0.13) {
            procEyes.forEach((e) => { e.scale.y = 0.1; });
          } else {
            procEyes.forEach((e) => { e.scale.y = 1.0; });
            nextBlinkAt = t + 2.5 + Math.random() * 3.0;
          }
        }
      }

      if (procProp) {
        procProp.rotation.y = t * 0.9;
        procProp.rotation.x = Math.sin(t * 0.7) * 0.3;
        procProp.position.y = 0.55 + Math.sin(t * 2.1) * 0.08;
      }

      if (activeAnim === 'wave') {
        rotY += Math.sin(animT * 3.0) * 0.15;
        headZ += Math.sin(animT * 5.0) * 0.08;
        rArmZ += 0.95 + Math.sin(animT * 9.0) * 0.25;
      } else if (activeAnim === 'happy') {
        posY += Math.abs(Math.sin(animT * 5.0)) * 0.08;
        headZ += Math.sin(animT * 5.0) * 0.06;
        spineX -= 0.04;
      } else if (activeAnim === 'excited') {
        posY += Math.abs(Math.sin(animT * 8.5)) * 0.14;
        posZ += 0.24;
        lArmZ -= 0.35 + Math.sin(animT * 10) * 0.15;
        rArmZ += 0.35 + Math.sin(animT * 10) * 0.15;
      } else if (activeAnim === 'laugh') {
        posY += Math.abs(Math.sin(animT * 12.5)) * 0.07;
        headX -= 0.14 + Math.sin(animT * 12.5) * 0.08;
        spineX -= 0.08 + Math.sin(animT * 12.5) * 0.04;
      } else if (activeAnim === 'think') {
        rotY += 0.24 + Math.sin(t * 1.1) * 0.10;
        headZ += 0.12;
        headX -= 0.06;
        rArmX -= 0.45;
      } else if (activeAnim === 'surprised') {
        const pop = Math.exp(-animT * 2.4);
        posZ += pop * 0.36;
        posY += pop * 0.12;
        headX -= pop * 0.18;
      } else if (activeAnim === 'proud') {
        posY += 0.07;
        posZ += 0.16;
        headX -= 0.10;
        rotY += Math.sin(animT * 2.0) * 0.22;
      } else if (activeAnim === 'nod') {
        const nod = Math.sin(animT * 7.5) * 0.22;
        headX += nod;
        rotX += nod * 0.35;
      } else if (activeAnim === 'sad') {
        posY -= 0.09;
        headX += 0.22;
        spineX += 0.10;
      } else if (activeAnim === 'angry') {
        rotZ += Math.sin(animT * 26.0) * 0.04;
        posZ += 0.22;
        headX += 0.10;
        spineX += 0.08;
      } else if (activeAnim === 'dance') {
        posY += Math.abs(Math.sin(animT * 6.8)) * 0.12;
        rotY += animT * 1.8;
        spineZ += Math.sin(animT * 6.8) * 0.12;
        lArmZ -= 0.3 + Math.sin(animT * 9) * 0.25;
        rArmZ += 0.3 - Math.sin(animT * 9) * 0.25;
      } else if (activeAnim === 'bow') {
        const bowCurve = Math.sin(Math.min(1, animT / 2.2) * Math.PI);
        rotX += bowCurve * 0.28;
        spineX += bowCurve * 0.22;
        headX += bowCurve * 0.16;
      }

      characterPivot.position.y += (posY - characterPivot.position.y) * damp;
      characterPivot.position.z += (posZ - characterPivot.position.z) * damp;
      characterPivot.rotation.y += (rotY - characterPivot.rotation.y) * damp;
      characterPivot.rotation.x += (rotX - characterPivot.rotation.x) * damp;
      characterPivot.rotation.z += (rotZ - characterPivot.rotation.z) * damp;

      if (riggedBones.all.length) {
        blendBoneOffset(riggedBones.head, headX, headY, headZ, damp);
        blendBoneOffset(riggedBones.neck, headX * 0.5, headY * 0.5, headZ * 0.5, damp);
        blendBoneOffset(riggedBones.spine, spineX, spineY, spineZ, damp);
        blendBoneOffset(riggedBones.leftArm, 0, 0, lArmZ, damp);
        blendBoneOffset(riggedBones.rightArm, rArmX, 0, rArmZ, damp);
      }

      if (rimLight2) {
        rimLight2.color.lerp(targetRimColor, Math.min(1, dt * 3.5));
        rimLight2.intensity = activeAnim === 'idle' ? 3.0 : 5.0;
      }
      if (particles) {
        particles.rotation.y = t * 0.04;
        particles.position.y = Math.sin(t * 0.5) * 0.08;
      }
    }

    function resize() {
      if (!renderer || !camera || !stageLayer) return;
      const w = stageLayer.clientWidth || window.innerWidth;
      const h = stageLayer.clientHeight || window.innerHeight;
      if (w < 2 || h < 2) return;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h, false);
    }

    function loop() {
      if (!enabled || !visible) {
        rafId = null;
        return;
      }
      rafId = requestAnimationFrame(loop);
      const dt = Math.min(0.05, clock.getDelta());
      const t = clock.elapsedTime;
      applyPose(t, dt);
      renderer.render(scene, camera);
    }

    function ensureRunning() {
      if (initialized && enabled && visible && !rafId) {
        clock.getDelta();
        rafId = requestAnimationFrame(loop);
      }
    }

    function init() {
      if (initialized || !canvas) return;
      initialized = true;
      try {
        renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'high-performance' });
        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
        renderer.toneMapping = THREE.ACESFilmicToneMapping;
        renderer.toneMappingExposure = 1.15;
      } catch (err) {
        console.warn('[Twintone3D] WebGL unavailable:', err);
        return;
      }

      scene = new THREE.Scene();
      const pmrem = new THREE.PMREMGenerator(renderer);
      scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

      camera = new THREE.PerspectiveCamera(34, 1, 0.1, 60);
      camera.position.set(0, 0.35, 4.6);
      camera.lookAt(0, 0.25, 0);

      scene.add(new THREE.HemisphereLight(0xf8fafc, 0x1e293b, 1.15));
      keyLight = new THREE.DirectionalLight(0xfff8ee, 2.0);
      keyLight.position.set(2.4, 3.8, 4.2);
      scene.add(keyLight);

      rimLight1 = new THREE.PointLight(baseC1, 3.4, 14);
      rimLight1.position.set(-2.6, 1.8, -1.6);
      scene.add(rimLight1);

      rimLight2 = new THREE.PointLight(baseC2, 3.2, 14);
      rimLight2.position.set(2.6, 1.5, 1.4);
      scene.add(rimLight2);

      const count = 90;
      const posArr = new Float32Array(count * 3);
      for (let i = 0; i < count; i++) {
        posArr[i * 3] = (Math.random() - 0.5) * 9.0;
        posArr[i * 3 + 1] = (Math.random() - 0.35) * 6.0;
        posArr[i * 3 + 2] = (Math.random() - 0.5) * 5.5 - 1.2;
      }
      const pGeo = new THREE.BufferGeometry();
      pGeo.setAttribute('position', new THREE.BufferAttribute(posArr, 3));
      const pMat = new THREE.PointsMaterial({ color: 0xffffff, size: 0.028, transparent: true, opacity: 0.38 });
      particles = new THREE.Points(pGeo, pMat);
      scene.add(particles);

      rootGroup = new THREE.Group();
      characterPivot = new THREE.Group();
      rootGroup.add(characterPivot);
      scene.add(rootGroup);

      const modelUrl = (window.DATA && DATA.modelUrl) || '';
      if (modelUrl) {
        const loader = new GLTFLoader();
        loader.load(
          modelUrl,
          (gltf) => {
            if (gltf && gltf.scene) {
              mountCharacterGlb(gltf);
            } else {
              buildProcedural3DAvatar();
            }
          },
          undefined,
          () => {
            buildProcedural3DAvatar();
          }
        );
      } else {
        buildProcedural3DAvatar();
      }

      window.addEventListener('resize', resize);
      window.addEventListener('pointermove', (e) => {
        pointerX = (e.clientX / Math.max(1, window.innerWidth)) * 2 - 1;
        pointerY = (e.clientY / Math.max(1, window.innerHeight)) * 2 - 1;
        if (dragging) {
          dragYaw += (e.clientX - lastDragX) * 0.012;
          lastDragX = e.clientX;
        }
      });
      canvas.addEventListener('pointerdown', (e) => {
        dragging = true;
        lastDragX = e.clientX;
      });
      window.addEventListener('pointerup', () => { dragging = false; });

      resize();
      ensureRunning();
    }

    const api = {
      init,
      setVisible(v) {
        visible = Boolean(v);
        if (visible) {
          init();
          resize();
          ensureRunning();
        }
      },
      setEnabled(v) {
        enabled = Boolean(v);
        if (enabled) ensureRunning();
      },
      setThinking(v) {
        isThinking = Boolean(v);
        if (isThinking) {
          targetRimColor = new THREE.Color(MOOD_COLORS.think);
          showEmote('Thinking...', 6000);
        } else {
          targetRimColor = baseC2.clone();
        }
      },
      setTalking(v) {
        isTalking = Boolean(v);
      },
      trigger(animName, reactionText, durationMs = 3800) {
        const name = String(animName || 'happy').toLowerCase();
        currentAnim = MOOD_COLORS[name] ? name : 'happy';
        animStart = performance.now();
        animEnd = animStart + durationMs;
        talkUntil = animStart + Math.min(durationMs, 2600);
        targetRimColor = new THREE.Color(MOOD_COLORS[currentAnim] || baseC2);
        if (reactionText) showEmote(reactionText, durationMs);
        ensureRunning();
      },
    };

    window.SuperFriends3D = api;
    if (document.getElementById('shell')?.classList.contains('chat-open')) {
      api.init();
      api.setVisible(true);
      api.trigger('wave', 'Waves hello', 3200);
    }
  </script>"""


def render_directory_page(
    characters: List[Dict[str, Any]],
    categories: List[Tuple[str, int]],
    total_characters: int,
    filtered_total: int,
    query: str,
    selected_category: str,
    page: int,
    total_pages: int,
    twintone_app_url: str,
    public_origin: str,
) -> str:
    cat_pills = [
        f'<a class="cat-pill {"active" if not selected_category or selected_category == "all" else ""}" '
        f'href="/{("?q=" + urllib.parse.quote(query)) if query else ""}">All ({total_characters:,})</a>'
    ]
    for cat, cnt in categories[:14]:
        active = "active" if selected_category == cat else ""
        qs = urllib.parse.urlencode({k: v for k, v in [("category", cat), ("q", query)] if v})
        cat_pills.append(f'<a class="cat-pill {active}" href="/?{qs}">{_esc(cat.title())} ({cnt:,})</a>')

    cards_html: List[str] = []
    for ch in characters:
        fb = _avatar_svg_data_uri(ch["name"], ch["c1"], ch["c2"])
        img = ch.get("image") or fb
        series_badge = (
            f'<span class="badge">{_esc(ch["series"])}</span>'
            if ch.get("series")
            else f'<span class="badge">{_esc(ch["category"])}</span>'
        )
        cards_html.append(
            f'<a class="card" href="/friends/{_esc(ch["slug"])}">'
            f'  <div class="card-top">'
            f'    <img src="{_esc(img)}" alt="{_esc(ch["name"])}" loading="lazy" '
            f'         onerror="this.onerror=null;this.src=\'{_esc(fb)}\'">'
            f'    <div class="card-head">'
            f'      <h3>{_esc(ch["name"])}</h3>'
            f'      {series_badge}'
            f'    </div>'
            f'  </div>'
            f'  <p class="card-tag">{_esc(ch["tagline"])}</p>'
            f'  <div class="card-foot">'
            f'    <span>3D Live Avatar</span>'
            f'    <span class="go">Chat in 3D &rarr;</span>'
            f'  </div>'
            f'</a>'
        )

    def _page_url(p: int) -> str:
        params = {}
        if query:
            params["q"] = query
        if selected_category:
            params["category"] = selected_category
        if p > 1:
            params["page"] = str(p)
        return "/" + ("?" + urllib.parse.urlencode(params) if params else "")

    pager_parts: List[str] = []
    if page > 1:
        pager_parts.append(f'<a class="page-btn" href="{_page_url(page - 1)}">&larr; Prev</a>')
    pager_parts.append(f'<span class="page-info">Page {page:,} of {total_pages:,}</span>')
    if page < total_pages:
        pager_parts.append(f'<a class="page-btn" href="{_page_url(page + 1)}">Next &rarr;</a>')

    dir_title = f"Twintone Friends — Chat with {total_characters:,} Famous 3D Avatars"
    dir_desc = (
        f"Talk face-to-face in 3D with {total_characters:,} famous real people across science, history, "
        f"music, philosophy, art, and sports on Twintone."
    )[:160]

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="theme-color" content="#ffffff" />
  <title>{_esc(dir_title)}</title>
  <link rel="icon" type="image/svg+xml" href="/friends/logo.svg" />
  <meta name="description" content="{_esc(dir_desc)}" />
  <link rel="canonical" href="{_esc(public_origin + _page_url(page))}" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="Twintone Friends" />
  <meta property="og:title" content="{_esc(dir_title)}" />
  <meta property="og:description" content="{_esc(dir_desc)}" />
  {FONT_LINKS}
  <style>
    :root {{
      --paper: #ffffff;
      --ink: #000000;
      --muted: #5f5f5f;
      --quiet: #7a7a7a;
      --surface: #f5f5f5;
      --line: #dedede;
      --shadow-soft: 0 24px 70px rgba(0, 0, 0, 0.08);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--paper);
      color: var(--ink);
      font-family: 'Cabinet Grotesk', -apple-system, BlinkMacSystemFont, sans-serif;
      -webkit-font-smoothing: antialiased;
      overflow-x: hidden;
    }}
    a {{ color: inherit; text-decoration: none; }}
    .wrap {{ max-width: 1200px; margin: 0 auto; padding: 24px 20px 64px; }}
    .topbar {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      margin-bottom: 44px;
      flex-wrap: wrap;
    }}
    .brand {{
      display: flex;
      align-items: center;
      gap: 10px;
      font-weight: 900;
      font-size: 21px;
      letter-spacing: -0.03em;
    }}
    .brand-logo {{
      width: 32px;
      height: 32px;
      border-radius: 9px;
      border: 1px solid #e5e5e5;
      display: block;
    }}
    .top-actions {{ display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }}
    .pill-btn {{
      padding: 9px 16px;
      border-radius: 999px;
      font-family: inherit;
      font-size: 13.5px;
      font-weight: 700;
      background: var(--paper);
      border: 1px solid var(--line);
      color: var(--ink);
      cursor: pointer;
    }}
    .pill-btn:hover {{ background: var(--surface); }}
    .pill-btn.primary {{
      background: #000000;
      border-color: #000000;
      color: #ffffff;
    }}
    .pill-btn.primary:hover {{ opacity: 0.85; background: #000000; }}
    .hero {{ text-align: center; max-width: 760px; margin: 0 auto 30px; }}
    .hero h1 {{
      margin: 0 0 12px;
      font-size: clamp(38px, 6vw, 64px);
      font-weight: 900;
      line-height: 1.0;
      letter-spacing: -0.045em;
    }}
    .hero p {{
      margin: 0 0 24px;
      color: var(--muted);
      font-size: 18px;
      line-height: 1.45;
    }}
    .search-bar {{
      display: flex;
      gap: 8px;
      max-width: 560px;
      margin: 0 auto 24px;
      background: var(--paper);
      border: 1px solid var(--line);
      border-radius: 999px;
      padding: 6px 6px 6px 18px;
      box-shadow: var(--shadow-soft);
    }}
    .search-bar input {{
      flex: 1;
      border: 0;
      outline: 0;
      font-family: inherit;
      font-size: 15px;
      background: transparent;
      color: var(--ink);
    }}
    .search-bar button {{
      padding: 10px 20px;
      border-radius: 999px;
      border: 0;
      background: #000000;
      color: #ffffff;
      font-family: inherit;
      font-size: 14px;
      font-weight: 700;
      cursor: pointer;
    }}
    .cats {{
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 8px;
      margin-bottom: 30px;
    }}
    .cat-pill {{
      padding: 7px 14px;
      border-radius: 999px;
      border: 1px solid var(--line);
      font-size: 13px;
      font-weight: 700;
      color: var(--muted);
      background: var(--paper);
      transition: background 0.15s, color 0.15s, border-color 0.15s;
    }}
    .cat-pill:hover {{ background: var(--surface); color: var(--ink); }}
    .cat-pill.active {{
      background: #000000;
      border-color: #000000;
      color: #ffffff;
    }}
    .results-meta {{
      font-size: 13.5px;
      color: var(--muted);
      margin-bottom: 16px;
      font-weight: 600;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(270px, 1fr));
      gap: 16px;
    }}
    .card {{
      display: flex;
      flex-direction: column;
      gap: 12px;
      padding: 18px;
      border-radius: 20px;
      border: 1px solid var(--line);
      background: var(--paper);
      transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
    }}
    .card:hover {{
      transform: translateY(-2px);
      border-color: #000000;
      box-shadow: var(--shadow-soft);
    }}
    .card-top {{ display: flex; align-items: center; gap: 12px; }}
    .card-top img {{
      width: 56px;
      height: 56px;
      border-radius: 16px;
      object-fit: cover;
      flex-shrink: 0;
      border: 1px solid #ececec;
    }}
    .card-head {{ min-width: 0; }}
    .card-head h3 {{
      margin: 0 0 4px;
      font-size: 17px;
      font-weight: 800;
      letter-spacing: -0.02em;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .badge {{
      display: inline-block;
      padding: 3px 9px;
      border-radius: 999px;
      background: var(--surface);
      border: 1px solid #e6e6e6;
      font-size: 11.5px;
      font-weight: 700;
      color: var(--muted);
      max-width: 100%;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .card-tag {{
      margin: 0;
      color: var(--muted);
      font-size: 14px;
      line-height: 1.4;
      flex: 1;
    }}
    .card-foot {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 12.5px;
      font-weight: 700;
      color: var(--quiet);
      padding-top: 8px;
      border-top: 1px solid #f0f0f0;
    }}
    .card-foot .go {{ color: #000000; }}
    .pager {{
      display: flex;
      justify-content: center;
      align-items: center;
      gap: 14px;
      margin-top: 36px;
    }}
    .page-btn {{
      padding: 10px 18px;
      border-radius: 999px;
      border: 1px solid var(--line);
      font-size: 14px;
      font-weight: 700;
    }}
    .page-btn:hover {{ background: var(--surface); }}
    .page-info {{ font-size: 14px; color: var(--muted); font-weight: 600; }}
    .site-footer {{
      margin-top: 56px;
      padding-top: 24px;
      border-top: 1px solid var(--line);
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 12px;
      font-size: 13px;
      color: var(--muted);
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <header class="topbar">
      <a class="brand" href="/">
        <img class="brand-logo" src="/friends/logo.svg" alt="Twintone" />
        <span>Twintone Friends</span>
      </a>
      <div class="top-actions">
        <button type="button" class="pill-btn" data-open-create-character>+ Create Avatar</button>
        <a class="pill-btn primary" href="{_esc(twintone_app_url)}">Open Twintone</a>
      </div>
    </header>

    <section class="hero">
      <h1>Chat with {total_characters:,} Famous 3D Avatars</h1>
      <p>Interactive 3D avatars of real historical icons, scientists, artists, musicians, and leaders. Click anyone to start a live 3D conversation.</p>
      <form class="search-bar" action="/" method="get">
        <input type="search" name="q" value="{_esc(query)}" placeholder="Search Einstein, Cleopatra, Taylor Swift, Messi..." />
        <button type="submit">Search</button>
      </form>
      <div class="cats">{"".join(cat_pills)}</div>
    </section>

    <div class="results-meta">Showing {len(characters):,} of {filtered_total:,} 3D avatars</div>
    <main class="grid">{"".join(cards_html)}</main>
    <nav class="pager">{"".join(pager_parts)}</nav>

    <footer class="site-footer">
      <span>Twintone 3D Avatars &middot; Subdomain ready for twinetone.com</span>
      <a href="{_esc(twintone_app_url)}">app.twinetone.com &rarr;</a>
    </footer>
  </div>
  {_create_character_modal_html()}
</body>
</html>"""


def render_character_page(
    character: Dict[str, Any],
    related: List[Dict[str, Any]],
    total_characters: int,
    twintone_app_url: str,
    public_origin: str,
) -> str:
    name = character["name"]
    slug = character["slug"]
    series = character.get("series") or ""
    category = character.get("category") or "science"
    tagline = character["tagline"]
    greeting = character["greeting"]
    c1 = character["c1"]
    c2 = character["c2"]
    fallback_avatar = _avatar_svg_data_uri(name, c1, c2)
    avatar_src = character.get("image") or fallback_avatar

    page_title = f"Chat with {name} 3D Avatar" + (f" ({series})" if series else "") + " | Twintone Friends"
    meta_desc = f"Talk face-to-face with {name}'s interactive 3D avatar ({series}). {tagline}."[:160]

    starters_html = "".join(
        f'<button type="button" class="starter-pill" data-starter="{_esc(r)}">{_esc(r)}</button>'
        for r in character["replies"]
    )

    faq_items = [
        {
            "q": f"How does the {name} 3D avatar work?",
            "a": f"Click 'Chat with {name} in 3D' to open an interactive Three.js 3D stage. {name} responds in character with animated gestures, gaze tracking, and voice synthesis.",
        },
        {
            "q": f"Can I rotate and inspect {name}'s 3D model?",
            "a": "Yes! Drag anywhere on the 3D stage to orbit around the avatar, or move your cursor to see the avatar track your gaze.",
        },
        {
            "q": "How is this connected to Twintone?",
            "a": f"This 3D avatar directory runs as a companion subdomain for Twintone (app.twinetone.com).",
        },
    ]
    faq_html = "".join(
        f'<details class="faq-item"><summary>{_esc(f["q"])}</summary><p>{_esc(f["a"])}</p></details>'
        for f in faq_items
    )

    related_cards: List[str] = []
    for r in related:
        r_fb = _avatar_svg_data_uri(r["name"], r["c1"], r["c2"])
        r_img = r.get("image") or r_fb
        r_sub = r.get("series") or r.get("category") or "3D Avatar"
        related_cards.append(
            f'<a class="rel-card" href="/friends/{_esc(r["slug"])}">'
            f'  <img src="{_esc(r_img)}" alt="{_esc(r["name"])}" loading="lazy" '
            f'       onerror="this.onerror=null;this.src=\'{_esc(r_fb)}\'">'
            f'  <div class="rel-info">'
            f'    <div class="rel-name">{_esc(r["name"])}</div>'
            f'    <div class="rel-sub">{_esc(r_sub)}</div>'
            f'  </div>'
            f'</a>'
        )

    client_data = json.dumps(
        {
            "slug": slug,
            "name": name,
            "series": series,
            "tagline": tagline,
            "greeting": greeting,
            "replies": character["replies"],
            "avatar": avatar_src,
            "fallbackAvatar": fallback_avatar,
            "modelUrl": f"/friends/{urllib.parse.quote(slug)}/model.glb",
            "traits": character.get("traits") or {},
            "c1": c1,
            "c2": c2,
            "twintoneUrl": twintone_app_url,
        },
        ensure_ascii=False,
    ).replace("</", "<\\/")

    badge_text = series if series else category

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
  <meta name="theme-color" content="#ffffff" />
  <title>{_esc(page_title)}</title>
  <link rel="icon" type="image/svg+xml" href="/friends/logo.svg" />
  <meta name="description" content="{_esc(meta_desc)}" />
  <link rel="canonical" href="{_esc(public_origin)}/friends/{_esc(slug)}" />
  <script type="importmap">{{"imports":{{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}}}</script>
  {FONT_LINKS}
  <style>
    :root {{
      --paper: #ffffff;
      --ink: #000000;
      --muted: #5f5f5f;
      --quiet: #7a7a7a;
      --surface: #f5f5f5;
      --line: #dedede;
      --shadow-soft: 0 24px 70px rgba(0, 0, 0, 0.09);
      --c1: {_esc(c1)};
      --c2: {_esc(c2)};
    }}
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0;
      padding: 0;
      min-height: 100%;
      background: var(--paper);
      color: var(--ink);
      font-family: 'Cabinet Grotesk', -apple-system, BlinkMacSystemFont, sans-serif;
      -webkit-font-smoothing: antialiased;
      overflow-x: hidden;
    }}
    a {{ color: inherit; text-decoration: none; }}
    .navbar {{
      position: sticky;
      top: 0;
      z-index: 30;
      min-height: 64px;
      padding: calc(10px + env(safe-area-inset-top, 0px)) 20px 10px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      background: rgba(255, 255, 255, 0.92);
      backdrop-filter: blur(16px);
      border-bottom: 1px solid var(--line);
    }}
    .shell.chat-open .navbar {{ display: none; }}
    .nav-left {{ display: flex; align-items: center; gap: 14px; min-width: 0; }}
    .brand {{
      display: flex;
      align-items: center;
      gap: 9px;
      font-weight: 900;
      font-size: 19px;
      letter-spacing: -0.03em;
      white-space: nowrap;
    }}
    .brand-logo {{ width: 30px; height: 30px; border-radius: 9px; border: 1px solid #e5e5e5; }}
    .nav-search {{
      display: flex;
      align-items: center;
      background: var(--paper);
      border: 1px solid var(--line);
      border-radius: 999px;
      padding: 7px 14px;
      width: 240px;
    }}
    .nav-search input {{
      background: transparent;
      border: 0;
      outline: 0;
      color: var(--ink);
      font-family: inherit;
      font-size: 14px;
      width: 100%;
    }}
    .nav-right {{ display: flex; align-items: center; gap: 8px; }}
    .nav-btn {{
      padding: 9px 15px;
      border-radius: 999px;
      border: 1px solid var(--line);
      background: var(--paper);
      color: var(--ink);
      font-family: inherit;
      font-size: 13.5px;
      font-weight: 700;
      cursor: pointer;
      white-space: nowrap;
    }}
    .nav-btn:hover {{ background: var(--surface); }}
    .nav-btn.primary {{ background: #000000; border-color: #000000; color: #ffffff; }}
    .nav-btn.primary:hover {{ opacity: 0.85; }}

    .profile-view {{ min-height: calc(100dvh - 64px); padding: 36px 20px 72px; }}
    .shell.chat-open .profile-view {{ display: none; }}
    .profile-container {{ max-width: 1020px; margin: 0 auto; }}
    .breadcrumb {{
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 13px;
      color: var(--muted);
      margin-bottom: 18px;
    }}
    .hero-card {{
      display: grid;
      grid-template-columns: auto 1fr;
      gap: 28px;
      align-items: center;
      padding: 32px;
      border-radius: 26px;
      border: 1px solid var(--line);
      background: var(--paper);
      box-shadow: var(--shadow-soft);
      margin-bottom: 28px;
    }}
    .hero-avatar {{
      width: 148px;
      height: 148px;
      border-radius: 28px;
      object-fit: cover;
      border: 1px solid #ececec;
      box-shadow: 0 14px 36px rgba(0, 0, 0, 0.12);
    }}
    .hero-meta {{ display: flex; flex-direction: column; gap: 10px; }}
    .badge-row {{ display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }}
    .pill-badge {{
      padding: 5px 12px;
      border-radius: 999px;
      background: var(--surface);
      border: 1px solid var(--line);
      font-size: 12px;
      font-weight: 700;
      color: var(--ink);
    }}
    .pill-badge.live {{
      background: #000000;
      color: #ffffff;
      border-color: #000000;
    }}
    .hero-meta h1 {{
      margin: 0;
      font-size: clamp(30px, 4.5vw, 48px);
      font-weight: 900;
      letter-spacing: -0.04em;
      line-height: 1.04;
    }}
    .hero-tagline {{ margin: 0; font-size: 17px; color: var(--muted); line-height: 1.45; }}
    .cta-row {{ display: flex; gap: 10px; flex-wrap: wrap; margin-top: 6px; }}
    .cta-primary {{
      padding: 13px 24px;
      border-radius: 999px;
      border: 0;
      background: #000000;
      color: #ffffff;
      font-family: inherit;
      font-size: 15px;
      font-weight: 800;
      cursor: pointer;
    }}
    .cta-primary:hover {{ opacity: 0.86; }}
    .cta-secondary {{
      padding: 13px 20px;
      border-radius: 999px;
      border: 1px solid var(--line);
      background: var(--paper);
      font-size: 14.5px;
      font-weight: 700;
    }}
    .cta-secondary:hover {{ background: var(--surface); }}

    .section-box {{
      border: 1px solid var(--line);
      border-radius: 22px;
      padding: 24px;
      margin-bottom: 22px;
      background: var(--paper);
    }}
    .section-box h2 {{
      margin: 0 0 14px;
      font-size: 20px;
      font-weight: 800;
      letter-spacing: -0.025em;
    }}
    .starters {{ display: flex; flex-wrap: wrap; gap: 9px; }}
    .starter-pill {{
      padding: 10px 16px;
      border-radius: 999px;
      border: 1px solid var(--line);
      background: var(--surface);
      color: var(--ink);
      font-family: inherit;
      font-size: 13.5px;
      font-weight: 700;
      cursor: pointer;
      transition: background 0.15s, border-color 0.15s;
    }}
    .starter-pill:hover {{ background: #000000; color: #ffffff; border-color: #000000; }}
    .facts-bar {{
      display: flex;
      flex-wrap: wrap;
      gap: 14px;
      padding: 12px 16px;
      border-radius: 14px;
      background: var(--surface);
      margin-bottom: 14px;
      font-size: 13.5px;
      color: var(--muted);
    }}
    .rel-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
      gap: 12px;
    }}
    .rel-card {{
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 12px;
      border-radius: 16px;
      border: 1px solid var(--line);
    }}
    .rel-card:hover {{ border-color: #000000; background: var(--surface); }}
    .rel-card img {{ width: 46px; height: 46px; border-radius: 12px; object-fit: cover; }}
    .rel-name {{ font-weight: 800; font-size: 14.5px; }}
    .rel-sub {{ font-size: 12px; color: var(--muted); }}
    .faq-item {{ border-top: 1px solid var(--line); padding: 14px 0; }}
    .faq-item:first-of-type {{ border-top: 0; padding-top: 4px; }}
    .faq-item summary {{ font-weight: 800; cursor: pointer; font-size: 15px; }}
    .faq-item p {{ margin: 8px 0 0; color: var(--muted); font-size: 14px; line-height: 1.5; }}

    /* Full-Screen 3D Chat View */
    .chat-view {{
      display: none;
      position: fixed;
      inset: 0;
      z-index: 50;
      background: radial-gradient(circle at 50% 30%, #1e293b 0%, #090d16 70%, #020617 100%);
      color: #ffffff;
      flex-direction: column;
    }}
    .shell.chat-open .chat-view {{ display: flex; }}
    .stage3d-layer {{
      position: absolute;
      inset: 0;
      z-index: 1;
      overflow: hidden;
    }}
    #stage3dCanvas {{
      width: 100%;
      height: 100%;
      display: block;
      cursor: grab;
    }}
    #stage3dCanvas:active {{ cursor: grabbing; }}
    .stage3d-emote-pill {{
      position: absolute;
      top: 76px;
      left: 50%;
      transform: translateX(-50%) translateY(-8px);
      z-index: 8;
      padding: 7px 16px;
      border-radius: 999px;
      background: rgba(15, 23, 42, 0.72);
      border: 1px solid rgba(255, 255, 255, 0.18);
      backdrop-filter: blur(12px);
      font-size: 13px;
      font-weight: 700;
      color: #f8fafc;
      opacity: 0;
      pointer-events: none;
      transition: opacity 0.25s, transform 0.25s;
    }}
    .stage3d-emote-pill.visible {{ opacity: 1; transform: translateX(-50%) translateY(0); }}

    .chat-topbar {{
      position: relative;
      z-index: 10;
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: calc(12px + env(safe-area-inset-top, 0px)) 18px 12px;
      background: linear-gradient(180deg, rgba(2, 6, 23, 0.78) 0%, rgba(2, 6, 23, 0) 100%);
    }}
    .chat-peer {{ display: flex; align-items: center; gap: 11px; }}
    .chat-peer img {{ width: 38px; height: 38px; border-radius: 12px; object-fit: cover; border: 1px solid rgba(255,255,255,0.2); }}
    .chat-peer-name {{ font-weight: 800; font-size: 16px; }}
    .chat-peer-sub {{ font-size: 12px; color: rgba(255,255,255,0.72); }}
    .chat-controls {{ display: flex; gap: 8px; align-items: center; }}
    .glass-btn {{
      padding: 8px 14px;
      border-radius: 999px;
      border: 1px solid rgba(255, 255, 255, 0.22);
      background: rgba(15, 23, 42, 0.65);
      backdrop-filter: blur(12px);
      color: #ffffff;
      font-family: inherit;
      font-size: 13px;
      font-weight: 700;
      cursor: pointer;
    }}
    .glass-btn:hover {{ background: rgba(255, 255, 255, 0.16); }}
    .glass-btn.active {{ background: #ffffff; color: #000000; border-color: #ffffff; }}

    .chat-overlay {{
      position: relative;
      z-index: 10;
      margin-top: auto;
      width: 100%;
      max-width: 720px;
      margin-left: auto;
      margin-right: auto;
      padding: 0 16px calc(18px + env(safe-area-inset-bottom, 0px));
      display: flex;
      flex-direction: column;
      gap: 10px;
      pointer-events: none;
    }}
    .chat-stream {{
      max-height: 40dvh;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 9px;
      padding: 8px 2px;
      pointer-events: auto;
      scrollbar-width: none;
    }}
    .chat-stream::-webkit-scrollbar {{ display: none; }}
    .msg {{
      max-width: 85%;
      padding: 11px 15px;
      border-radius: 18px;
      font-size: 14.5px;
      line-height: 1.45;
      backdrop-filter: blur(14px);
    }}
    .msg.assistant {{
      align-self: flex-start;
      background: rgba(15, 23, 42, 0.78);
      border: 1px solid rgba(255, 255, 255, 0.16);
      color: #f8fafc;
    }}
    .msg.user {{
      align-self: flex-end;
      background: #ffffff;
      color: #000000;
      font-weight: 600;
    }}
    .quick-chips {{
      display: flex;
      flex-wrap: wrap;
      gap: 7px;
      pointer-events: auto;
    }}
    .chip-btn {{
      padding: 7px 13px;
      border-radius: 999px;
      border: 1px solid rgba(255, 255, 255, 0.24);
      background: rgba(15, 23, 42, 0.7);
      backdrop-filter: blur(10px);
      color: #f8fafc;
      font-family: inherit;
      font-size: 12.5px;
      font-weight: 700;
      cursor: pointer;
    }}
    .chip-btn:hover {{ background: #ffffff; color: #000000; }}
    .composer {{
      display: flex;
      gap: 8px;
      background: rgba(15, 23, 42, 0.82);
      border: 1px solid rgba(255, 255, 255, 0.22);
      backdrop-filter: blur(16px);
      border-radius: 999px;
      padding: 6px 6px 6px 16px;
      pointer-events: auto;
    }}
    .composer input {{
      flex: 1;
      border: 0;
      outline: 0;
      background: transparent;
      color: #ffffff;
      font-family: inherit;
      font-size: 15px;
    }}
    .composer input::placeholder {{ color: rgba(255, 255, 255, 0.55); }}
    .composer button {{
      padding: 10px 20px;
      border-radius: 999px;
      border: 0;
      background: #ffffff;
      color: #000000;
      font-family: inherit;
      font-size: 14px;
      font-weight: 800;
      cursor: pointer;
    }}
    .composer button:disabled {{ opacity: 0.5; cursor: not-allowed; }}
    .drag-hint {{
      text-align: center;
      font-size: 11.5px;
      color: rgba(255, 255, 255, 0.52);
    }}
    @media (max-width: 720px) {{
      .nav-search {{ display: none; }}
      .hero-card {{ grid-template-columns: 1fr; text-align: center; padding: 24px 18px; }}
      .hero-avatar {{ margin: 0 auto; width: 120px; height: 120px; }}
      .badge-row, .cta-row {{ justify-content: center; }}
    }}
  </style>
</head>
<body>
  <div class="shell" id="shell">
    <nav class="navbar">
      <div class="nav-left">
        <a class="brand" href="/">
          <img class="brand-logo" src="/friends/logo.svg" alt="Twintone" />
          <span>Twintone Friends</span>
        </a>
        <form class="nav-search" action="/" method="get">
          <input type="search" name="q" placeholder="Search {total_characters:,} avatars..." />
        </form>
      </div>
      <div class="nav-right">
        <a class="nav-btn" href="/">All {total_characters:,}</a>
        <a class="nav-btn" href="{_esc(twintone_app_url)}">Twintone App</a>
        <button type="button" class="nav-btn primary" id="navStartChatBtn">Chat in 3D</button>
      </div>
    </nav>

    <main class="profile-view">
      <div class="profile-container">
        <div class="breadcrumb">
          <a href="/">Twintone Friends</a> &rsaquo;
          <a href="/?category={urllib.parse.quote(category)}">{_esc(category.title())}</a> &rsaquo;
          <span>{_esc(name)}</span>
        </div>

        <section class="hero-card">
          <img class="hero-avatar" src="{_esc(avatar_src)}" alt="{_esc(name)}" onerror="this.onerror=null;this.src='{_esc(fallback_avatar)}'" />
          <div class="hero-meta">
            <div class="badge-row">
              <span class="pill-badge live">3D Avatar Ready</span>
              <span class="pill-badge">{_esc(badge_text)}</span>
            </div>
            <h1>{_esc(name)}</h1>
            <p class="hero-tagline">{_esc(tagline)}</p>
            <div class="cta-row">
              <button type="button" class="cta-primary" id="heroStartChatBtn">Chat with {_esc(name)} in 3D</button>
              <a class="cta-secondary" href="{_esc(twintone_app_url)}">Open Twintone &rarr;</a>
            </div>
          </div>
        </section>

        <section class="section-box">
          <h2>Start a conversation</h2>
          <div class="starters">{starters_html}</div>
        </section>

        <section class="section-box">
          <h2>About {_esc(name)}</h2>
          <div class="facts-bar">
            <span><strong>Field / Era:</strong> {_esc(series or category.title())}</span>
            <span><strong>Category:</strong> {_esc(category.title())}</span>
            <span><strong>3D Stage:</strong> Interactive WebGL + Voice</span>
          </div>
          <p style="margin:0;color:var(--muted);line-height:1.6;">
            Talk face-to-face with {_esc(name)}'s interactive 3D avatar right in your browser.
            {_esc(tagline)}. Drag to orbit the 3D stage, tap quick replies, or type anything below.
          </p>
        </section>

        <section class="section-box">
          <h2>More famous 3D avatars</h2>
          <div class="rel-grid">{"".join(related_cards)}</div>
        </section>

        <section class="section-box">
          <h2>Frequently asked questions</h2>
          {faq_html}
        </section>
      </div>
    </main>

    <section class="chat-view" id="chatView" aria-label="3D Avatar Chat">
      <div class="stage3d-layer" id="stage3dLayer">
        <canvas id="stage3dCanvas"></canvas>
        <div class="stage3d-emote-pill" id="stage3dEmotePill"></div>
      </div>

      <header class="chat-topbar">
        <div class="chat-peer">
          <button type="button" class="glass-btn" id="backToProfileBtn">&larr; Profile</button>
          <img src="{_esc(avatar_src)}" alt="{_esc(name)}" onerror="this.onerror=null;this.src='{_esc(fallback_avatar)}'" />
          <div>
            <div class="chat-peer-name">{_esc(name)}</div>
            <div class="chat-peer-sub">{_esc(badge_text)} &middot; 3D Live</div>
          </div>
        </div>
        <div class="chat-controls">
          <button type="button" class="glass-btn" id="voiceToggleBtn">Voice: Off</button>
          <a class="glass-btn" href="{_esc(twintone_app_url)}">Twintone</a>
        </div>
      </header>

      <div class="chat-overlay">
        <div class="chat-stream" id="chatStream"></div>
        <div class="quick-chips" id="quickChips"></div>
        <form class="composer" id="chatForm">
          <input id="chatInput" type="text" autocomplete="off" placeholder="Message {_esc(name)}..." />
          <button type="submit" id="sendBtn">Send</button>
        </form>
        <div class="drag-hint">Drag anywhere on the 3D stage to rotate &middot; Cursor tracks gaze</div>
      </div>
    </section>
  </div>

  <script>window.DATA = {client_data};</script>
  {_three_stage_script()}
  <script>
    (function() {{
      const shell = document.getElementById('shell');
      const stream = document.getElementById('chatStream');
      const chips = document.getElementById('quickChips');
      const form = document.getElementById('chatForm');
      const input = document.getElementById('chatInput');
      const sendBtn = document.getElementById('sendBtn');
      const voiceBtn = document.getElementById('voiceToggleBtn');
      let voiceOn = false;
      let history = [{{ role: 'assistant', content: DATA.greeting }}];

      function appendMsg(role, text) {{
        const div = document.createElement('div');
        div.className = 'msg ' + role;
        div.textContent = text;
        stream.appendChild(div);
        stream.scrollTop = stream.scrollHeight;
      }}

      function renderChips(list) {{
        chips.innerHTML = '';
        (list || []).slice(0, 3).forEach((text) => {{
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.className = 'chip-btn';
          btn.textContent = text;
          btn.addEventListener('click', () => sendMessage(text));
          chips.appendChild(btn);
        }});
      }}

      function speak(text) {{
        if (!voiceOn || !('speechSynthesis' in window)) return;
        try {{
          window.speechSynthesis.cancel();
          const u = new SpeechSynthesisUtterance(text);
          u.rate = 1.0;
          u.onstart = () => window.SuperFriends3D?.setTalking(true);
          u.onend = () => window.SuperFriends3D?.setTalking(false);
          window.speechSynthesis.speak(u);
        }} catch (_) {{}}
      }}

      function openChat(initialPrompt) {{
        shell.classList.add('chat-open');
        if (stream.children.length === 0) {{
          appendMsg('assistant', DATA.greeting);
          renderChips(DATA.replies);
        }}
        window.SuperFriends3D?.setVisible(true);
        window.SuperFriends3D?.trigger('wave', 'Waves hello', 3000);
        if (initialPrompt) {{
          sendMessage(initialPrompt);
        }} else {{
          setTimeout(() => input.focus(), 60);
        }}
      }}

      function closeChat() {{
        shell.classList.remove('chat-open');
        window.SuperFriends3D?.setVisible(false);
        if ('speechSynthesis' in window) window.speechSynthesis.cancel();
      }}

      async function sendMessage(text) {{
        const msg = String(text || '').trim();
        if (!msg) return;
        input.value = '';
        appendMsg('user', msg);
        history.push({{ role: 'user', content: msg }});
        sendBtn.disabled = true;
        window.SuperFriends3D?.setThinking(true);
        try {{
          const resp = await fetch('/api/friends/' + encodeURIComponent(DATA.slug) + '/chat', {{
            method: 'POST',
            headers: {{ 'Content-Type': 'application/json' }},
            body: JSON.stringify({{ message: msg, history: history.slice(-12) }}),
          }});
          const data = await resp.json();
          window.SuperFriends3D?.setThinking(false);
          if (resp.ok && data.success) {{
            appendMsg('assistant', data.reply);
            history.push({{ role: 'assistant', content: data.reply }});
            renderChips(data.suggestions || DATA.replies);
            window.SuperFriends3D?.trigger(data.animation || 'happy', data.reaction || 'Responds', 3600);
            speak(data.reply);
          }} else {{
            appendMsg('assistant', data.error || 'Could not reach avatar right now.');
          }}
        }} catch (err) {{
          window.SuperFriends3D?.setThinking(false);
          appendMsg('assistant', 'Connection hiccup—please try again.');
        }} finally {{
          sendBtn.disabled = false;
          input.focus();
        }}
      }}

      document.getElementById('heroStartChatBtn')?.addEventListener('click', () => openChat());
      document.getElementById('navStartChatBtn')?.addEventListener('click', () => openChat());
      document.getElementById('backToProfileBtn')?.addEventListener('click', closeChat);
      document.querySelectorAll('[data-starter]').forEach((btn) => {{
        btn.addEventListener('click', () => openChat(btn.getAttribute('data-starter')));
      }});
      voiceBtn?.addEventListener('click', () => {{
        voiceOn = !voiceOn;
        voiceBtn.textContent = voiceOn ? 'Voice: On' : 'Voice: Off';
        voiceBtn.classList.toggle('active', voiceOn);
        if (!voiceOn && 'speechSynthesis' in window) window.speechSynthesis.cancel();
      }});
      form.addEventListener('submit', (e) => {{
        e.preventDefault();
        sendMessage(input.value);
      }});

      if (new URLSearchParams(window.location.search).get('chat') === '1') {{
        openChat();
      }}
    }})();
  </script>
</body>
</html>"""
