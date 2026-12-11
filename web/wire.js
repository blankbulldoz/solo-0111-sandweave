export async function operate(name, data) {
  const response = await fetch(`/api/${name}`, {
    method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data)
  });
  const mime = response.headers.get('content-type') || '';
  if (!mime.includes('json')) {
    if (response.ok) return new Uint8Array(await response.arrayBuffer());
    throw new Error('工位暂时繁忙，请重试。');
  }
  const body = await response.json();
  if (response.ok) return body;
  const fault = body.error;
  const location = `${fault.row === undefined ? '' : ` 行 ${fault.row}。`}${fault.offset === undefined ? '' : ` 字节 ${fault.offset}。`}`;
  throw new Error(fault.message + location);
}

export async function getSample(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error('无法载入样件。');
  return new Uint8Array(await response.arrayBuffer());
}

export function asWire(bytes) {
  let raw = '';
  for (let i = 0; i < bytes.length; i += 8192) raw += String.fromCharCode(...bytes.subarray(i, i + 8192));
  return btoa(raw);
}

export function download(bytes, name) {
  const url = URL.createObjectURL(new Blob([bytes], {type:'application/octet-stream'}));
  const link = Object.assign(document.createElement('a'), {href:url, download:name});
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1500);
}
