const get = id => document.getElementById(id);

export function clearMap() {
  get('plot').hidden = true;
  get('plot-empty').hidden = false;
  get('kind').hidden = true;
  get('map-title').textContent = '等待复读';
  get('map-meta').textContent = '复读成功后才会显示该件的坐标。';
  for (const type of ['measured', 'unknown', 'masked']) get(type).textContent = '—';
}

export function drawMap(map, onPoint) {
  const {x,y,w,h} = map.view;
  get('map-title').textContent = `${map.panel} · 修订 ${map.revision}`;
  get('map-meta').textContent = `(${x}, ${y}) 起 · ${w} × ${h} 点 · ${map.bytes} 字节 · 定长 ${map.flat_rows} 行、行程 ${map.run_rows} 行`;
  for (const type of ['measured', 'unknown', 'masked']) get(type).textContent = map.counts[type];
  get('kind').textContent = map.excerpt ? '矩形摘件' : '整面原件';
  get('kind').hidden = false;
  get('plot-empty').hidden = true;
  get('plot').hidden = false;
  get('axis').textContent = `横坐标 ${x} → ${x+w-1}`;
  get('axis-bottom').textContent = `纵坐标 ${y} ↓ ${y+h-1}`;
  const canvas = get('map');
  const cell = Math.min(52, Math.max(3, Math.floor(670 / w)), Math.max(3, Math.floor(420 / h)));
  canvas.width = cell * w;
  canvas.height = cell * h;
  const context = canvas.getContext('2d');
  let scale = 1;
  for (const row of map.rows) for (const depth of row) if (typeof depth === 'number') scale = Math.max(scale, Math.abs(depth));
  for (let iy=0; iy<h; iy++) for (let ix=0; ix<w; ix++) {
    const depth = map.rows[iy][ix], dx=ix*cell, dy=iy*cell;
    context.fillStyle = depth === null ? '#eee8d4' : depth === 'masked' ? '#a6a68e' : `hsl(${36-depth/scale*15} 53% ${66-depth/scale*21}%)`;
    context.fillRect(dx,dy,cell,cell);
    if (cell < 14) continue;
    context.strokeStyle = '#302b211e';
    context.strokeRect(dx+.5,dy+.5,cell-1,cell-1);
    if (cell >= 24) {
      context.fillStyle = '#211f14';
      context.font = `${Math.min(14, cell-12)}px monospace`;
      context.textAlign = 'center';
      context.textBaseline = 'middle';
      context.fillText(depth === null ? '·' : depth === 'masked' ? '╱' : String(depth), dx+cell/2, dy+cell/2, cell-4);
    }
  }
  canvas.onclick = event => {
    const rect = canvas.getBoundingClientRect();
    const ix = Math.floor((event.clientX-rect.left) / rect.width * w);
    const iy = Math.floor((event.clientY-rect.top) / rect.height * h);
    if (ix >= 0 && ix < w && iy >= 0 && iy < h) onPoint(x+ix,y+iy);
  };
}
