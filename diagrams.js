'use strict';

function semanticDiagram(chart) {
  const text = (horizontal, vertical, content, extra = '') => svgText(horizontal, vertical, content, `${extra.includes('font-size=')?'':'font-size="12"'} ${extra.includes('fill=')?'':'fill="#426043"'} ${extra}`);
  let shapes = '';
  if (chart.type === 'timeline') {
    const end = Math.max(...chart.times), count = chart.times.length;
    shapes += '<path d="M65 165H710" stroke="#8ca87a" stroke-width="2"/>';
    shapes += text(65, 190, '今天', 'text-anchor="middle"');
    chart.times.forEach((time, index) => {
      const horizontal = 65+625*time/end, stagger = count>8 && index%2 ? 28:0;
      shapes += `<g data-period="${index}"><title>t=${time}年：现金流${chart.cash[index]}；现值${chart.present[index]}</title><path d="M${horizontal} 160V110m-5 8 5-8 5 8" fill="none" stroke="#2c75ab" stroke-width="2"/>`;
      shapes += text(horizontal, 97-stagger, `$${number(chart.cash[index],0)}`, 'text-anchor="middle" font-size="11"');
      shapes += text(horizontal, 192, `${time}年`, 'text-anchor="middle" font-size="10"');
      shapes += text(horizontal, 230+stagger, number(chart.present[index]), 'text-anchor="middle" font-size="11"')+'</g>';
    });
    shapes += text(65, 282, '下方为逐笔现值（美元）；箭头等长，仅示意收款');
    shapes += text(380, 328, `Σ 现值 = ${money(chart.present.reduce((total,value)=>total+value,0))}`, 'text-anchor="middle" font-size="19"');
  } else if (chart.type === 'centroid') {
    const position = time => 80+time/3*590;
    shapes += '<path d="M80 225H690" stroke="#8ca87a" stroke-width="3"/>';
    chart.times.forEach((time,index)=>{
      shapes += `<circle data-period="${index}" cx="${position(time)}" cy="145" r="${Math.sqrt(chart.weights[index])*65}" fill="#2c75ab" fill-opacity=".28" stroke="#2c75ab"/>`;
      shapes += text(position(time),65,`${number(chart.weights[index]*100)}%`,'text-anchor="middle"');
      shapes += text(position(time),247,`${time}年`,'text-anchor="middle"');
    });
    const center = position(chart.center);
    shapes += `<path d="M${center} 225l-12 25h24z" fill="#d48a42"/><path d="M${center} 85V225" stroke="#d48a42" stroke-dasharray="4 4"/>`;
    shapes += text(380,300,`现值重心 D = Σ(t × w) = ${number(chart.center,6)} 年`,'text-anchor="middle" font-size="19"');
    shapes += text(380,333,'圆的面积编码权重；横坐标编码收款时间','text-anchor="middle"');
  } else if (chart.type === 'stack') {
    chart.rows.forEach((row,rowIndex)=>{
      const total=row.values.reduce((sum,value)=>sum+value,0), vertical=92+rowIndex*120;
      shapes += text(65,vertical-15,row.label);
      let horizontal=65;
      row.values.forEach((value,index)=>{
        const segment=625*value/total;
        shapes += `<rect x="${horizontal}" y="${vertical}" width="${segment}" height="50" fill="${palette[index]}"/>`;
        shapes += text(horizontal+segment/2,vertical+30,row.labels[index],'text-anchor="middle" fill="white"');
        horizontal += segment;
      });
    });
    shapes += text(380,325,chart.unit,'text-anchor="middle"');
  } else if (chart.type === 'gauge') {
    const position=value=>70+620*value/100;
    shapes += `<rect x="70" y="135" width="620" height="45" rx="8" fill="#edf1e7"/><rect x="70" y="135" width="${620*chart.value/100}" height="45" rx="8" fill="#d48a42"/>`;
    [0,chart.threshold,100].forEach(value=>{
      shapes += `<path d="M${position(value)} 120V195" stroke="#426043" stroke-dasharray="3 3"/>`;
      shapes += text(position(value),218,`${value}%`,'text-anchor="middle"');
    });
    shapes += text(position(chart.value),100,`VaR / 权益 = ${number(chart.value)}%`,'text-anchor="middle"');
    shapes += text(380,290,'20%警戒线 ≠ 100%权益耗尽线','text-anchor="middle" font-size="18"');
    shapes += text(380,324,'横轴为金额占权益比例，不是发生概率','text-anchor="middle"');
  } else if (chart.type === 'waterfall') {
    let balance=0;
    const endpoints=chart.changes.map(change=>{balance+=change;return balance;});
    const maximum=Math.max(...endpoints,chart.target)*1.2;
    const position=value=>285-value/maximum*220;
    const values=[...chart.changes,balance],stride=620/values.length;
    values.forEach((value,index)=>{
      const final=index===values.length-1;
      const before=final||index===0?0:endpoints[index-1],after=final?value:endpoints[index];
      const horizontal=75+index*stride;
      shapes += `<rect x="${horizontal}" y="${position(Math.max(before,after))}" width="${stride*.62}" height="${Math.abs(position(before)-position(after))}" fill="${final?'#438a68':value<0?'#bd6d62':'#2c75ab'}"/>`;
      shapes += text(horizontal+stride*.31,position(Math.max(before,after))-12,`${value<0?'−':''}${money(Math.abs(value))}`,'text-anchor="middle" font-size="11"');
      shapes += text(horizontal+stride*.31,310,chart.labels[index],'text-anchor="middle"');
      if(!final) shapes += `<path d="M${horizontal+stride*.62} ${position(after)}h${stride*.38}" stroke="#8ca87a" stroke-dasharray="3 3"/>`;
    });
    shapes += `<path d="M60 ${position(chart.target)}H720" stroke="#a781b3" stroke-dasharray="5 4"/>`;
    shapes += text(380,348,`虚线：目标税后收益 ${money(chart.target)} · 纵向金额线性映射，基线为0`,'text-anchor="middle"');
  } else if(chart.type==='heatmap') {
    chart.columns.forEach((label,index)=>{shapes+=text(220+index*100,60,label,'text-anchor="middle"');});
    chart.values.forEach((row,rowIndex)=>{
      shapes+=text(110,100+rowIndex*52,chart.rows[rowIndex],'text-anchor="middle"');
      row.forEach((value,index)=>{
        shapes+=`<rect x="${172+index*100}" y="${73+rowIndex*52}" width="96" height="48" fill="#2c75ab" fill-opacity="${.06+.9*value/100}"/>`;
        shapes+=text(220+index*100,102+rowIndex*52,`${number(value)}%`,`text-anchor="middle" fill="${value>60?'white':'#426043'}"`);
      });
      if(rowIndex===chart.highlight)shapes+=`<rect x="168" y="${70+rowIndex*52}" width="505" height="54" fill="none" stroke="#d48a42" stroke-width="3"/>`;
    });
    shapes+=text(380,325,chart.unit,'text-anchor="middle"');
    shapes+=text(380,350,'行：起点 → 列：年末状态；框线：待填BBB行','text-anchor="middle"');
  } else if(chart.type==='tree') {
    const count=chart.branches.length;
    shapes+='<rect x="25" y="145" width="205" height="60" rx="10" fill="#edf4f7"/>';
    shapes+=text(128,179,chart.root,'text-anchor="middle"');
    chart.branches.forEach((branch,index)=>{
      const vertical=48+(index+.5)*260/count;
      shapes+=`<path d="M230 175L300 ${vertical}" stroke="#8ca87a" fill="none"/><rect x="300" y="${vertical-23}" width="420" height="${count>3?43:94}" rx="8" fill="#f0f4e9"/>`;
      shapes+=text(315,vertical-5,branch.label);
      branch.children.forEach((child,childIndex)=>{shapes+=text(count>3?410:315,count>3?vertical-5:vertical+22+childIndex*22,child);});
    });
    shapes+=text(380,355,'分支结构示意；连线长度与宽度不代表概率','text-anchor="middle"');
  } else return null;
  return `<svg viewBox="0 0 760 370" role="img" aria-label="${escapeHtml(chart.title)}"><title>${escapeHtml(chart.title)}</title>${shapes}</svg>`;
}
