import { useEffect, useRef } from "react";
import * as THREE from "three";

const HAND_CONNECTIONS = [
  [0,1],[1,2],[2,3],[3,4],
  [0,5],[5,6],[6,7],[7,8],
  [5,9],[9,10],[10,11],[11,12],
  [9,13],[13,14],[14,15],[15,16],
  [13,17],[17,18],[18,19],[19,20],
  [0,17],
];

// Translate by wrist, scale to unit cube, flip Y (image space → 3D space).
function normalizePose(raw) {
  const [wx, wy, wz] = raw[0];
  const translated = raw.map(([x, y, z]) => [x - wx, y - wy, z - wz]);
  let maxV = 0;
  for (const [x, y, z] of translated) {
    if (Math.abs(x) > maxV) maxV = Math.abs(x);
    if (Math.abs(y) > maxV) maxV = Math.abs(y);
    if (Math.abs(z) > maxV) maxV = Math.abs(z);
  }
  const s = maxV > 0 ? 1 / maxV : 1;
  return translated.map(([x, y, z]) => [x * s, -y * s, z * s]);
}

const REST_POSE = Array(21).fill(0).map(() => [0, 0, 0]);

export default function HandAvatar({ poses, currentToken }) {
  const mountRef = useRef(null);
  const currentPoseRef = useRef(REST_POSE.map((p) => [...p]));
  const targetPoseRef = useRef(REST_POSE.map((p) => [...p]));

  useEffect(() => {
    const mount = mountRef.current;
    if (!mount) return;

    const width = mount.clientWidth || 600;
    const height = mount.clientHeight || 400;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x05080f);

    const camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 100);
    camera.position.set(0, 0, 3.2);
    camera.lookAt(0, 0, 0);

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(width, height);
    renderer.setPixelRatio(window.devicePixelRatio);
    mount.appendChild(renderer.domElement);

    const ambient = new THREE.AmbientLight(0xffffff, 0.55);
    scene.add(ambient);
    const point = new THREE.PointLight(0x6ee7ff, 1.4, 100);
    point.position.set(2.5, 2, 3);
    scene.add(point);
    const rim = new THREE.PointLight(0x22d3ee, 0.6, 100);
    rim.position.set(-2, -1, 2);
    scene.add(rim);

    const sphereGeom = new THREE.SphereGeometry(0.05, 18, 18);
    const sphereMat = new THREE.MeshStandardMaterial({
      color: 0x67e8f9,
      emissive: 0x0e7490,
      emissiveIntensity: 0.5,
      roughness: 0.35,
      metalness: 0.1,
    });
    const spheres = [];
    const group = new THREE.Group();
    for (let i = 0; i < 21; i++) {
      const m = new THREE.Mesh(sphereGeom, sphereMat);
      group.add(m);
      spheres.push(m);
    }
    scene.add(group);

    const lineGeom = new THREE.BufferGeometry();
    const linePositions = new Float32Array(HAND_CONNECTIONS.length * 2 * 3);
    lineGeom.setAttribute("position", new THREE.BufferAttribute(linePositions, 3));
    const lineMat = new THREE.LineBasicMaterial({ color: 0x22d3ee, transparent: true, opacity: 0.85 });
    const lines = new THREE.LineSegments(lineGeom, lineMat);
    scene.add(lines);

    let raf;
    const tick = () => {
      const cur = currentPoseRef.current;
      const tgt = targetPoseRef.current;
      const lerp = 0.18;
      for (let i = 0; i < 21; i++) {
        cur[i][0] += (tgt[i][0] - cur[i][0]) * lerp;
        cur[i][1] += (tgt[i][1] - cur[i][1]) * lerp;
        cur[i][2] += (tgt[i][2] - cur[i][2]) * lerp;
        spheres[i].position.set(cur[i][0], cur[i][1], cur[i][2]);
      }
      for (let i = 0; i < HAND_CONNECTIONS.length; i++) {
        const [a, b] = HAND_CONNECTIONS[i];
        const o = i * 6;
        linePositions[o]     = cur[a][0];
        linePositions[o + 1] = cur[a][1];
        linePositions[o + 2] = cur[a][2];
        linePositions[o + 3] = cur[b][0];
        linePositions[o + 4] = cur[b][1];
        linePositions[o + 5] = cur[b][2];
      }
      lineGeom.attributes.position.needsUpdate = true;

      group.rotation.y = Math.sin(performance.now() * 0.0004) * 0.18;
      lines.rotation.y = group.rotation.y;

      renderer.render(scene, camera);
      raf = requestAnimationFrame(tick);
    };
    tick();

    const onResize = () => {
      const w = mount.clientWidth;
      const h = mount.clientHeight;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    };
    window.addEventListener("resize", onResize);

    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener("resize", onResize);
      renderer.dispose();
      sphereGeom.dispose();
      sphereMat.dispose();
      lineGeom.dispose();
      lineMat.dispose();
      if (renderer.domElement && renderer.domElement.parentNode === mount) {
        mount.removeChild(renderer.domElement);
      }
    };
  }, []);

  useEffect(() => {
    if (!poses || !currentToken) {
      targetPoseRef.current = REST_POSE.map((p) => [...p]);
      return;
    }
    const raw = poses[currentToken];
    if (!raw) {
      targetPoseRef.current = REST_POSE.map((p) => [...p]);
      return;
    }
    targetPoseRef.current = normalizePose(raw);
  }, [currentToken, poses]);

  return <div ref={mountRef} className="w-full h-full" />;
}