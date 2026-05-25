# Train ASL alphabet classifier on MediaPipe landmark features
import sys
from pathlib import Path
import json
import argparse

sys.path.append(str(Path(__file__).resolve().parents[2]))

import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import tensorflow as tf
from tensorflow.keras import layers, models, callbacks


def build_model(input_dim, num_classes):
    model = models.Sequential([
        layers.Input(shape=(input_dim,)),
        layers.Dense(128, activation='relu'),
        layers.Dropout(0.3),
        layers.Dense(64, activation='relu'),
        layers.Dropout(0.3),
        layers.Dense(32, activation='relu'),
        layers.Dense(num_classes, activation='softmax'),
    ])
    model.compile(optimizer='adam',
                  loss='sparse_categorical_crossentropy',
                  metrics=['accuracy'])
    return model


def filter_and_remap(features, labels, label_map, drop=("nothing",)):
    # Remove classes we don't want, then reassign consecutive label ids
    drop_ids = {label_map[c] for c in drop if c in label_map}
    keep_mask = np.array([l not in drop_ids for l in labels])
    features, labels = features[keep_mask], labels[keep_mask]

    kept_names = [n for n, i in sorted(label_map.items(), key=lambda x: x[1]) if i not in drop_ids]
    new_map = {name: idx for idx, name in enumerate(kept_names)}
    old_to_new = {label_map[n]: new_map[n] for n in kept_names}
    new_labels = np.array([old_to_new[l] for l in labels], dtype=np.int64)
    return features, new_labels, new_map


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="datasets/processed/asl_landmarks.npz")
    parser.add_argument("--label-map", default="datasets/processed/label_map.json")
    parser.add_argument("--out", default="models")
    parser.add_argument("--epochs", type=int, default=40)
    parser.add_argument("--batch", type=int, default=128)
    args = parser.parse_args()

    # Load extracted landmarks
    data = np.load(args.data)
    X, y = data["features"], data["labels"]
    with open(args.label_map) as f:
        label_map = json.load(f)

    # Drop 'nothing' class (no hand) – handled at inference, not training
    X, y, label_map = filter_and_remap(X, y, label_map, drop=("nothing",))
    print(f"Samples: {X.shape[0]}  features: {X.shape[1]}  classes: {len(label_map)}")

    # Stratified 70 / 15 / 15 split
    X_train, X_tmp, y_train, y_tmp = train_test_split(
        X, y, test_size=0.30, stratify=y, random_state=42)
    X_val, X_test, y_val, y_test = train_test_split(
        X_tmp, y_tmp, test_size=0.50, stratify=y_tmp, random_state=42)
    print(f"Train: {len(y_train)}  Val: {len(y_val)}  Test: {len(y_test)}")

    # Build, train, evaluate
    model = build_model(X.shape[1], len(label_map))
    model.summary()

    cbs = [
        callbacks.EarlyStopping(monitor='val_accuracy', patience=6, restore_best_weights=True),
        callbacks.ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=3, min_lr=1e-5),
    ]

    model.fit(X_train, y_train,
              validation_data=(X_val, y_val),
              epochs=args.epochs,
              batch_size=args.batch,
              callbacks=cbs,
              verbose=2)

    loss, acc = model.evaluate(X_test, y_test, verbose=0)
    print(f"\nHeld-out test accuracy: {acc * 100:.2f}%")

    # Per-class report
    y_pred = np.argmax(model.predict(X_test, verbose=0), axis=1)
    inv_map = {v: k for k, v in label_map.items()}
    target_names = [inv_map[i] for i in range(len(label_map))]
    print("\nClassification report:")
    print(classification_report(y_test, y_pred, target_names=target_names, digits=3))

    # Save artifacts
    out_dir = Path(args.out)
    out_dir.mkdir(exist_ok=True)
    model.save(out_dir / "asl_landmark_classifier.keras")
    with open(out_dir / "asl_label_map.json", "w") as f:
        json.dump(label_map, f, indent=2)
    print(f"\nSaved model -> {out_dir / 'asl_landmark_classifier.keras'}")
    print(f"Saved labels -> {out_dir / 'asl_label_map.json'}")


if __name__ == "__main__":
    main()