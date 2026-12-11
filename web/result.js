const statuses = {measured:'实测',unknown:'缺测',masked:'遮罩',ready:'达到门限',rescan:'需要复扫'};

function node(tag, content) {
  const element = document.createElement(tag);
  if (content !== undefined) element.textContent = content;
  return element;
}

export function table(labels, rows) {
  const grid = node('table'), head=node('thead'), header=node('tr'), body=node('tbody');
  for (const name of labels) header.append(node('th',name));
  head.append(header);
  for (const row of rows) {
    const line = node('tr');
    for (const value of row) {
      const cell = node('td');
      if (value instanceof Node) cell.append(value); else cell.textContent=value;
      line.append(cell);
    }
    body.append(line);
  }
  grid.append(head,body);
  return grid;
}

export function showResult(operation, result, output) {
  if (operation === 'point') {
    output.append(table(['坐标','状态','深度（微米）'],[[`(${result.x}, ${result.y})`,statuses[result.status],typeof result.value==='number' ? result.value : '—']]));
  } else if (operation === 'gaps') {
    output.append(node('p',`第 ${result.y} 行缺测 ${result.unknown} 点。`));
    if (result.intervals.length) output.append(table(['起点（含）','终点（不含）'],result.intervals));
  } else if (operation === 'coverage') {
    const {counts,eligible,verdict,threshold}=result;
    output.append(table(['判定','实测','缺测','遮罩','应测','门限'],[[verdict==='masked' ? '全遮罩' : statuses[verdict],counts.measured,counts.unknown,counts.masked,eligible,`${threshold}%`]]));
  } else if (operation === 'compare') {
    const {counts,worst,examples,area}=result;
    output.append(node('p',`交集 (${area.x}, ${area.y}) 起，${area.w} × ${area.h} 点。最大差 ${worst ? `${worst.delta} 微米，位于 (${worst.x}, ${worst.y})` : '无共有实测'}。`));
    output.append(table(['共有实测','超差','状态变化','同为未读'],[[counts.both_measured,counts.over_limit,counts.changed_state,counts.same_unread]]));
    if (examples.length) output.append(table(['异常示例','差值或状态'],examples.map(e=>[`(${e.x}, ${e.y})`,e.delta ?? `${statuses[e.before]} → ${statuses[e.after]}`])));
  } else if (operation === 'publish') {
    const {receipt,repeated}=result;
    output.append(table(['结果','修订','摘要'],[[repeated?'原回执':'已确认',receipt.revision,receipt.digest]]));
  }
}

export function showHistory(result, output, load, more) {
  output.replaceChildren(node('p',result.current === null ? '尚无确认记录。' : `现行修订 ${result.current}`));
  if (result.records.length) {
    const rows = result.records.map(record => {
      const button=node('button','取回原件');
      button.className='outline';
      button.onclick=()=>load(record.digest);
      return [record.revision,record.bytes,record.digest.slice(0,12),button];
    });
    output.append(table(['修订','字节','摘要前缀','操作'],rows));
  }
  if (result.next_before !== null) {
    const button=node('button','下一页');
    button.className='outline';
    button.onclick=()=>more(result.next_before);
    output.append(button);
  }
}
