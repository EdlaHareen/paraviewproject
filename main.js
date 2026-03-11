// ============================================================
// Solar System — Three.js Visualization
// ============================================================

import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ------------------------------------------------------------------
// Planet data
// ------------------------------------------------------------------
const PLANET_DATA = [
  { name: 'Mercury', radius: 0.25, orbit: 4.0,  speed: 0.012,  color: 0xb0b0b0, emissive: 0x222222, detail: 'Closest to the Sun · 88-day orbit' },
  { name: 'Venus',   radius: 0.45, orbit: 6.5,  speed: 0.009,  color: 0xe8a840, emissive: 0x3a2800, detail: 'Hottest planet · 225-day orbit' },
  { name: 'Earth',   radius: 0.50, orbit: 9.0,  speed: 0.007,  color: 0x4090e8, emissive: 0x0a1a40, detail: 'Our home · 365-day orbit' },
  { name: 'Mars',    radius: 0.35, orbit: 12.0, speed: 0.005,  color: 0xe04828, emissive: 0x3a0a00, detail: 'The Red Planet · 687-day orbit' },
];

// ------------------------------------------------------------------
// Scene setup
// ------------------------------------------------------------------
const canvas = document.getElementById('solar-canvas');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;

const scene = new THREE.Scene();

// Camera
const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 500);
camera.position.set(0, 14, 22);
camera.lookAt(0, 0, 0);

// Orbit controls
const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 5;
controls.maxDistance = 80;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.3;

// ------------------------------------------------------------------
// Stars background
// ------------------------------------------------------------------
function createStars() {
  const count = 2000;
  const positions = new Float32Array(count * 3);
  const sizes = new Float32Array(count);

  for (let i = 0; i < count; i++) {
    const r = 80 + Math.random() * 120;
    const theta = Math.random() * Math.PI * 2;
    const phi = Math.acos(2 * Math.random() - 1);
    positions[i * 3]     = r * Math.sin(phi) * Math.cos(theta);
    positions[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta);
    positions[i * 3 + 2] = r * Math.cos(phi);
    sizes[i] = 0.5 + Math.random() * 1.5;
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geo.setAttribute('size', new THREE.BufferAttribute(sizes, 1));

  const mat = new THREE.PointsMaterial({
    color: 0xffffff,
    size: 0.25,
    sizeAttenuation: true,
    transparent: true,
    opacity: 0.85,
  });

  scene.add(new THREE.Points(geo, mat));
}
createStars();

// ------------------------------------------------------------------
// Sun
// ------------------------------------------------------------------
function createSun() {
  // Core sphere
  const geo = new THREE.SphereGeometry(1.5, 64, 64);
  const mat = new THREE.MeshBasicMaterial({ color: 0xffd040 });
  const sun = new THREE.Mesh(geo, mat);
  scene.add(sun);

  // Glow layers
  for (let i = 1; i <= 3; i++) {
    const glowGeo = new THREE.SphereGeometry(1.5 + i * 0.35, 32, 32);
    const glowMat = new THREE.MeshBasicMaterial({
      color: 0xffaa20,
      transparent: true,
      opacity: 0.08 / i,
      side: THREE.BackSide,
    });
    scene.add(new THREE.Mesh(glowGeo, glowMat));
  }

  // Point light from Sun
  const light = new THREE.PointLight(0xffeedd, 2.5, 100);
  light.position.set(0, 0, 0);
  scene.add(light);

  // Subtle ambient
  scene.add(new THREE.AmbientLight(0x223344, 0.4));

  return sun;
}
const sun = createSun();

// ------------------------------------------------------------------
// Orbit rings
// ------------------------------------------------------------------
function createOrbitRing(radius) {
  const segments = 128;
  const points = [];
  for (let i = 0; i <= segments; i++) {
    const angle = (i / segments) * Math.PI * 2;
    points.push(new THREE.Vector3(Math.cos(angle) * radius, 0, Math.sin(angle) * radius));
  }
  const geo = new THREE.BufferGeometry().setFromPoints(points);
  const mat = new THREE.LineBasicMaterial({
    color: 0x445577,
    transparent: true,
    opacity: 0.3,
  });
  const ring = new THREE.Line(geo, mat);
  scene.add(ring);
  return ring;
}

// ------------------------------------------------------------------
// Planets
// ------------------------------------------------------------------
const planets = [];

PLANET_DATA.forEach((data) => {
  // Orbit ring
  createOrbitRing(data.orbit);

  // Planet sphere
  const geo = new THREE.SphereGeometry(data.radius, 48, 48);
  const mat = new THREE.MeshPhongMaterial({
    color: data.color,
    emissive: data.emissive,
    shininess: 30,
  });
  const mesh = new THREE.Mesh(geo, mat);

  // Initial position
  const startAngle = Math.random() * Math.PI * 2;
  mesh.position.set(
    Math.cos(startAngle) * data.orbit,
    0,
    Math.sin(startAngle) * data.orbit
  );

  scene.add(mesh);

  planets.push({
    mesh,
    angle: startAngle,
    ...data,
  });
});

// ------------------------------------------------------------------
// Raycaster for hover info
// ------------------------------------------------------------------
const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2(-999, -999);
const planetInfoEl = document.getElementById('planet-info');
const planetNameEl = document.getElementById('planet-name');
const planetDetailEl = document.getElementById('planet-detail');

window.addEventListener('pointermove', (e) => {
  pointer.x = (e.clientX / window.innerWidth) * 2 - 1;
  pointer.y = -(e.clientY / window.innerHeight) * 2 + 1;
});

function updateHover() {
  raycaster.setFromCamera(pointer, camera);
  const meshes = planets.map((p) => p.mesh);
  const intersects = raycaster.intersectObjects(meshes);

  if (intersects.length > 0) {
    const hit = intersects[0].object;
    const planet = planets.find((p) => p.mesh === hit);
    if (planet) {
      planetNameEl.textContent = planet.name;
      planetNameEl.style.color = '#' + planet.color.toString(16).padStart(6, '0');
      planetDetailEl.textContent = planet.detail;
      planetInfoEl.classList.remove('hidden');
    }
  } else {
    planetInfoEl.classList.add('hidden');
  }
}

// ------------------------------------------------------------------
// Resize
// ------------------------------------------------------------------
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// ------------------------------------------------------------------
// Animation loop
// ------------------------------------------------------------------
const clock = new THREE.Clock();

function animate() {
  requestAnimationFrame(animate);
  const delta = clock.getDelta();

  // Orbit planets
  planets.forEach((p) => {
    p.angle += p.speed;
    p.mesh.position.x = Math.cos(p.angle) * p.orbit;
    p.mesh.position.z = Math.sin(p.angle) * p.orbit;
    // Slow self-rotation
    p.mesh.rotation.y += delta * 0.5;
  });

  // Gentle sun pulsation
  const t = clock.getElapsedTime();
  const scale = 1 + Math.sin(t * 1.5) * 0.02;
  sun.scale.set(scale, scale, scale);

  controls.update();
  updateHover();
  renderer.render(scene, camera);
}

animate();
