// Hold-to-commit state machine. Mirrors phase1/prediction/sentence_builder.py.
export class SentenceBuilder {
  constructor({ holdMs = 700, threshold = 0.8 } = {}) {
    this.holdMs = holdMs;
    this.threshold = threshold;
    this._currentLabel = null;
    this._holdStart = null;
    this._lastCommitted = null;
    this._armed = true;
    this.sentence = "";
  }

  update(label, confidence) {
    if (label == null || confidence < this.threshold) {
      this._currentLabel = null;
      this._holdStart = null;
      this._armed = true;
      return null;
    }

    const now = performance.now();

    if (label !== this._currentLabel) {
      this._currentLabel = label;
      this._holdStart = now;
      if (label !== this._lastCommitted) this._armed = true;
      return null;
    }

    if (!this._armed) return null;

    if (now - this._holdStart >= this.holdMs) {
      this._armed = false;
      this._lastCommitted = label;
      this._append(label);
      return label;
    }
    return null;
  }

  _append(label) {
    if (label === "space") this.sentence += " ";
    else if (label === "del") this.sentence = this.sentence.slice(0, -1);
    else if (label === "nothing") return;
    else this.sentence += label;
  }

  holdProgress() {
    if (!this._armed || this._currentLabel == null || this._holdStart == null) return 0;
    const elapsed = performance.now() - this._holdStart;
    return Math.min(1, elapsed / this.holdMs);
  }

  clear() {
    this.sentence = "";
    this._currentLabel = null;
    this._holdStart = null;
    this._lastCommitted = null;
    this._armed = true;
  }
}