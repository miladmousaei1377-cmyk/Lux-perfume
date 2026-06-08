/* ══════════════════════════════════════════════════════════════════════════
   LUX PERFUME — Three.js Hero 3D Scene
   ══════════════════════════════════════════════════════════════════════════ */

(function () {
  const canvas = document.getElementById('heroCanvas');
  if (!canvas || typeof THREE === 'undefined') return;

  // Scene setup
  const scene = new THREE.Scene();
  const W = window.innerWidth, H = window.innerHeight;
  const camera = new THREE.PerspectiveCamera(50, W / H, 0.1, 200);
  camera.position.set(0, 0, 12);

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setSize(W, H);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;

  // Resize
  window.addEventListener('resize', () => {
    const w = window.innerWidth, h = window.innerHeight;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
  });

  // ── Lights ──────────────────────────────────────────────────────────────
  const ambLight = new THREE.AmbientLight(0xFFF8E7, 0.8);
  scene.add(ambLight);

  const goldLight = new THREE.PointLight(0xD4AF37, 3, 20);
  goldLight.position.set(4, 4, 4);
  scene.add(goldLight);

  const blueLight = new THREE.PointLight(0xADD8E6, 1.5, 15);
  blueLight.position.set(-4, -2, 3);
  scene.add(blueLight);

  const rimLight = new THREE.DirectionalLight(0xFFFFFF, 0.5);
  rimLight.position.set(0, 10, -5);
  scene.add(rimLight);

  // ── Helper: create perfume bottle ───────────────────────────────────────
  function createBottle(color, x, y, z, scale = 1) {
    const group = new THREE.Group();

    // Body
    const bodyGeo = new THREE.CylinderGeometry(0.35 * scale, 0.3 * scale, 1.6 * scale, 24);
    const bodyMat = new THREE.MeshPhysicalMaterial({
      color,
      metalness: 0.1,
      roughness: 0.05,
      transparent: true,
      opacity: 0.82,
      transmission: 0.3,
      thickness: 0.5,
      envMapIntensity: 1,
    });
    const body = new THREE.Mesh(bodyGeo, bodyMat);
    group.add(body);

    // Shoulder
    const shoulderGeo = new THREE.CylinderGeometry(0.2 * scale, 0.35 * scale, 0.25 * scale, 24);
    const shoulder = new THREE.Mesh(shoulderGeo, bodyMat);
    shoulder.position.y = 0.92 * scale;
    group.add(shoulder);

    // Neck
    const neckGeo = new THREE.CylinderGeometry(0.12 * scale, 0.2 * scale, 0.3 * scale, 16);
    const neckMat = new THREE.MeshPhysicalMaterial({ color: 0xD4AF37, metalness: 0.8, roughness: 0.2 });
    const neck = new THREE.Mesh(neckGeo, neckMat);
    neck.position.y = 1.2 * scale;
    group.add(neck);

    // Cap
    const capGeo = new THREE.CylinderGeometry(0.18 * scale, 0.18 * scale, 0.35 * scale, 16);
    const cap = new THREE.Mesh(capGeo, neckMat);
    cap.position.y = 1.52 * scale;
    group.add(cap);

    // Nozzle
    const nozGeo = new THREE.CylinderGeometry(0.06 * scale, 0.06 * scale, 0.2 * scale, 8);
    const noz = new THREE.Mesh(nozGeo, neckMat);
    noz.position.y = 1.82 * scale;
    group.add(noz);

    // Label (plane)
    const labelGeo = new THREE.PlaneGeometry(0.55 * scale, 0.7 * scale);
    const labelMat = new THREE.MeshBasicMaterial({
      color: 0xFFFAF0,
      transparent: true,
      opacity: 0.6,
      depthWrite: false
    });
    const label = new THREE.Mesh(labelGeo, labelMat);
    label.position.z = 0.36 * scale;
    group.add(label);

    group.position.set(x, y, z);
    scene.add(group);
    return group;
  }

  // ── Create bottles ───────────────────────────────────────────────────────
  const bottles = [
    createBottle(0xFFB6C1, 3.5, 0, 0, 1.2),      // pink - large center-right
    createBottle(0x4169E1, -3.5, -0.5, -1, 1.0),  // blue
    createBottle(0xD4AF37, 0, -1.5, -2, 0.85),    // gold - background
    createBottle(0x9B59B6, 1.5, 1.2, -3, 0.7),   // purple
    createBottle(0x2ECC71, -1.5, 1, -2.5, 0.6),  // green
    createBottle(0xFF8C00, -5, 0.5, -1, 0.55),    // orange
    createBottle(0x00CED1, 5.5, -0.5, -2, 0.5),  // teal
  ];

  // Initial rotations
  const rotSpeeds = bottles.map(() => (Math.random() - 0.5) * 0.008);
  const floatPhases = bottles.map(() => Math.random() * Math.PI * 2);
  const floatAmps = bottles.map(() => 0.08 + Math.random() * 0.12);

  // ── Particle System ───────────────────────────────────────────────────────
  const PARTICLE_COUNT = 120;
  const positions = new Float32Array(PARTICLE_COUNT * 3);
  const colors = new Float32Array(PARTICLE_COUNT * 3);
  const sizes = new Float32Array(PARTICLE_COUNT);

  for (let i = 0; i < PARTICLE_COUNT; i++) {
    positions[i * 3]     = (Math.random() - 0.5) * 30;
    positions[i * 3 + 1] = (Math.random() - 0.5) * 20;
    positions[i * 3 + 2] = (Math.random() - 0.5) * 15;
    const goldHue = Math.random();
    colors[i * 3]     = 0.83 + goldHue * 0.1;
    colors[i * 3 + 1] = 0.69 + goldHue * 0.1;
    colors[i * 3 + 2] = 0.22;
    sizes[i] = 1.5 + Math.random() * 3;
  }

  const particleGeo = new THREE.BufferGeometry();
  particleGeo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  particleGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  particleGeo.setAttribute('size', new THREE.BufferAttribute(sizes, 1));

  const particleMat = new THREE.PointsMaterial({
    size: 0.08,
    vertexColors: true,
    transparent: true,
    opacity: 0.7,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    sizeAttenuation: true
  });

  scene.add(new THREE.Points(particleGeo, particleMat));

  // ── Mouse parallax ────────────────────────────────────────────────────────
  let mouseX = 0, mouseY = 0;
  let targetX = 0, targetY = 0;

  document.addEventListener('mousemove', e => {
    mouseX = (e.clientX / window.innerWidth - 0.5) * 2;
    mouseY = -(e.clientY / window.innerHeight - 0.5) * 2;
  });

  // ── Scroll parallax ───────────────────────────────────────────────────────
  let scrollY = 0;
  window.addEventListener('scroll', () => {
    scrollY = window.scrollY;
  });

  // ── Animation Loop ────────────────────────────────────────────────────────
  let time = 0;
  function animate() {
    requestAnimationFrame(animate);
    time += 0.016;

    // Smooth mouse follow
    targetX += (mouseX - targetX) * 0.05;
    targetY += (mouseY - targetY) * 0.05;

    camera.position.x = targetX * 1.5;
    camera.position.y = targetY * 0.8 - scrollY * 0.002;
    camera.lookAt(scene.position);

    // Animate bottles
    bottles.forEach((bottle, i) => {
      bottle.rotation.y += rotSpeeds[i];
      bottle.rotation.x = Math.sin(time * 0.3 + i) * 0.04;
      bottle.position.y = bottle.userData.baseY === undefined
        ? (bottle.userData.baseY = bottle.position.y)
        : bottle.userData.baseY + Math.sin(time * 0.8 + floatPhases[i]) * floatAmps[i];
    });

    // Rotate particles slowly
    const pos = particleGeo.attributes.position.array;
    for (let i = 0; i < PARTICLE_COUNT; i++) {
      const idx = i * 3;
      const x = pos[idx], z = pos[idx + 2];
      const cos = Math.cos(0.0003), sin = Math.sin(0.0003);
      pos[idx]     = x * cos - z * sin;
      pos[idx + 2] = x * sin + z * cos;
    }
    particleGeo.attributes.position.needsUpdate = true;

    // Pulsing lights
    goldLight.intensity = 2.5 + Math.sin(time * 1.5) * 0.8;
    goldLight.position.x = Math.sin(time * 0.4) * 5;
    goldLight.position.z = Math.cos(time * 0.4) * 4;

    renderer.render(scene, camera);
  }
  animate();

  // Store base Y positions after first frame
  setTimeout(() => {
    bottles.forEach(b => { b.userData.baseY = b.position.y; });
  }, 50);
})();
