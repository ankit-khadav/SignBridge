// Convert MediaPipe normalized landmarks ([{x,y,z} × 21]) into a 63-dim
// feature vector. Matches phase1/landmarks/hand_landmarker.py to_feature_vector:
// translate by wrist (landmark 0), then scale so max |coord| == 1.
export function landmarksToFeatureVector(landmarks) {
  if (!landmarks || landmarks.length !== 21) return null;
  const wx = landmarks[0].x, wy = landmarks[0].y, wz = landmarks[0].z;

  const translated = landmarks.map((lm) => [lm.x - wx, lm.y - wy, lm.z - wz]);

  let maxVal = 0;
  for (const [x, y, z] of translated) {
    const ax = Math.abs(x), ay = Math.abs(y), az = Math.abs(z);
    if (ax > maxVal) maxVal = ax;
    if (ay > maxVal) maxVal = ay;
    if (az > maxVal) maxVal = az;
  }
  const scale = maxVal > 0 ? 1 / maxVal : 1;

  const out = new Array(63);
  let idx = 0;
  for (const [x, y, z] of translated) {
    out[idx++] = x * scale;
    out[idx++] = y * scale;
    out[idx++] = z * scale;
  }
  return out;
}