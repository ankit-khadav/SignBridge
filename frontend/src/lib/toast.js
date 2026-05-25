let listeners = [];
let nextId = 1;

export function toast(message, type = "info", duration = 3500) {
  const id = nextId++;
  const item = { id, message, type };
  listeners.forEach((fn) => fn({ kind: "add", item }));
  setTimeout(() => {
    listeners.forEach((fn) => fn({ kind: "remove", id }));
  }, duration);
}

export function subscribeToasts(fn) {
  listeners.push(fn);
  return () => { listeners = listeners.filter((l) => l !== fn); };
}