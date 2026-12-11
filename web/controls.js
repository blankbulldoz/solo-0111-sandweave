export const get = id => document.getElementById(id);

export function readNumber(id) {
  const control = get(id), value = control.valueAsNumber;
  if (!Number.isInteger(value) || !control.validity.valid) throw new Error(`请核对${control.parentElement.firstChild.textContent.trim()}。`);
  return value;
}

export function area() {
  return Object.fromEntries(['x','y','w','h'].map(id => [id,readNumber(id)]));
}

export async function chosenFile(id) {
  const file = get(id).files[0];
  if (!file) return null;
  if (file.size > 168*1024) throw new Error('原件超过 168 KiB。');
  return new Uint8Array(await file.arrayBuffer());
}

export function note(message, kind='') {
  const field = get('message');
  field.textContent = message;
  field.className = kind;
}
