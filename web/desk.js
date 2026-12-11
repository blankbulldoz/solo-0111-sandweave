import {get, readNumber, area, chosenFile, note} from '/controls.js';
import {operate, getSample, asWire, download} from '/wire.js';
import {clearMap, drawMap} from '/grid.js';
import {showResult, showHistory} from '/result.js';

let active, right;
let working = false;

function run(fn) {
  if (working) return;
  working = true;
  const controls = [...document.querySelectorAll('button, input, select, textarea')].filter(control=>!control.disabled);
  for (const control of controls) control.disabled=true;
  get('result').replaceChildren();
  note('处理中…');
  return Promise.resolve().then(fn).catch(error=>note(error.message,'error')).finally(()=>{
    for (const control of controls) control.disabled=false;
    working=false;
  });
}

function install(id, fn) { get(id).onclick=()=>run(fn); }
function primary() {
  if (!active) throw new Error('请先选择原件。');
  return asWire(active);
}

async function read() {
  clearMap();
  const map = await operate('inspect',{wire:primary()});
  drawMap(map,(x,y)=>{get('x').value=x;get('y').value=y;run(point);});
  for (const key of ['x','y','w','h']) get(key).value=map.view[key];
  get('panel').value=map.panel;
  note('已完整复读。','good');
  return map;
}

async function result(name, params, message) {
  const response=await operate(name,params);
  showResult(name,response,get('result'));
  note(message,'good');
  return response;
}

function point() {
  return result('point',{wire:primary(),x:readNumber('x'),y:readNumber('y')},'已查点。');
}

async function history(before=2147483648) {
  const saved=await operate('history',{panel:get('panel').value.trim(),before});
  showHistory(saved,get('records'),digest=>run(async()=>{
    const bytes=await operate('recall',{digest});
    download(bytes,`砂纹-${digest.slice(0,12)}.swm`);
    active=bytes;
    get('filename').textContent='已取回的确认原件';
    await read();
  }),next=>run(()=>history(next)));
  get('expected').value=saved.current ?? 0;
  note('已读取交接历史。','good');
}

install('sample',async()=>{
  active=await getSample('/north.swm');
  get('filename').textContent='北模合成样件';
  await read();
});
get('wire').onchange=()=>run(async()=>{
  active=null;
  clearMap();
  active=await chosenFile('wire');
  get('filename').textContent=get('wire').files[0]?.name || '支持 SWM，最大 168 KiB';
  if (!active) {note('请选择交接件。');return;}
  await read();
});
get('right').onchange=()=>run(async()=>{right=null;right=await chosenFile('right');note(right?'复扫对照件已选择。':'请选择复扫对照件。');});
install('inspect',read);
install('paired',async()=>{right=await getSample('/repeat.swm');note('已载入北模复扫件。','good');});
install('point',point);
install('gaps',()=>result('gaps',{wire:primary(),y:readNumber('y')},'已查行缺测段。'));
install('coverage',()=>result('coverage',{wire:primary(),area:area(),threshold:readNumber('threshold')},'已核定齐测。'));
install('compare',()=>{
  if (!right) throw new Error('请先选择复扫对照件。');
  return result('compare',{left:primary(),right:asWire(right),tolerance:readNumber('tolerance')},'已完成对读。');
});
install('crop',async()=>{
  const bytes=await operate('crop',{wire:primary(),area:area(),mode:get('mode').value});
  download(bytes,'砂纹-矩形摘件.swm');
  note('已复读并下载摘件。','good');
});
install('mint',async()=>{
  let source;
  try {source=JSON.parse(get('source').value);} catch {throw new Error('源表 JSON 格式不合法。');}
  active=await operate('mint',{source,mode:get('mode').value});
  const map=await read();
  get('filename').textContent='新制压痕图';
  download(active,`${map.panel}-${map.revision}.swm`);
});
install('publish',async()=>{
  const published=await result('publish',{wire:primary(),expected:readNumber('expected')},'已确认交接。');
  get('panel').value=published.receipt.panel;
  await history();
  note('已确认交接，回执如下。','good');
});
install('history',()=>history());
fetch('/example.json').then(response=>response.json()).then(source=>{get('source').value=JSON.stringify(source,null,2);}).catch(()=>note('无法载入示例源表。','error'));
