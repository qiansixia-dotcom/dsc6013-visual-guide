'use strict';

const course = window.COURSE;
const questions = course.questions;
const palette = ['#2c75ab', '#d48a42', '#438a68', '#a781b3', '#bd6d62'];
const main = document.getElementById('main');
let currentId = '';
let readIds = new Set();
try { readIds = new Set(JSON.parse(localStorage.getItem('dsc6013-visual-read-v1') || '[]')); } catch {}
const escapeHtml = value => String(value).replace(/[&<>"']/g, letter => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[letter]));
const number = (value, digits = 2) => Number(value).toLocaleString('en-US', {minimumFractionDigits:digits, maximumFractionDigits:digits});
const money = value => '$' + number(value);
const svgText = (x, y, content, options = '') => `<text x="${x}" y="${y}" ${options}>${escapeHtml(content)}</text>`;

function axisNumber(value) {
  if (Math.abs(value) >= 1000000) return `${number(value/1000000, 2)}m`;
  if (Math.abs(value) >= 10000) return `${number(value/1000, 1)}k`;
  if (Math.abs(value) >= 100) return number(value, 0);
  if (Math.abs(value) >= 1) return number(value, 2);
  return number(value, 3);
}

function chartSvg(chart) {
  const diagram = semanticDiagram(chart);
  if (diagram) return diagram;
  const width = 760, height = 370;
  const left = 83, right = 33, top = 35, bottom = 77;
  const plotWidth = width-left-right, plotHeight = height-top-bottom;
  let shapes = '';
  if (chart.type === 'flow') {
    const count = chart.nodes.length;
    const cardWidth = Math.min(150, (width-65-(count-1)*25)/count);
    const total = count*cardWidth+(count-1)*25;
    const start = (width-total)/2;
    shapes += `<defs><marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10" fill="#8ca87a"/></marker></defs>`;
    chart.nodes.forEach((node,index) => {
      const x = start+index*(cardWidth+25);
      shapes += `<rect x="${x}" y="102" width="${cardWidth}" height="140" rx="12" fill="${index%2 ? '#eef3e6':'#edf4f7'}" stroke="${index%2 ? '#d6e1c7':'#d6e2e9'}"/>`;
      shapes += svgText(x+17,127,`0${index+1}`, 'fill="#93a680" font-size="12"');
      const lines = node.split('\n');
      lines.forEach((text,line) => { shapes += svgText(x+cardWidth/2,158+line*23,text,'text-anchor="middle" font-size="13" fill="#426043"'); });
      if (index<count-1) shapes += `<path d="M${x+cardWidth+4},172 L${x+cardWidth+21},172" stroke="#8ca87a" stroke-width="1.6" marker-end="url(#arrow)"/>`;
    });
    shapes += svgText(width/2,305,'概念关系示意 · 非实测数据或概率估计','text-anchor="middle" fill="#93a087" font-size="11"');
  } else {
    const values = chart.type === 'line' ? chart.series.flatMap(series => series.values) : chart.values;
    const minimum = Math.min(...values), maximum = Math.max(...values);
    let yMin = chart.type === 'bars' ? Math.min(0,minimum) : minimum;
    let yMax = chart.type === 'bars' ? Math.max(0,maximum) : maximum;
    const span = yMax-yMin || Math.max(Math.abs(yMax),1);
    if (chart.type === 'line') { yMin -= span*.12; yMax += span*.13; }
    else { yMax += span*.17; if (yMin<0) yMin-=span*.1; }
    if (chart.tail || chart.floorZero) yMin=0;
    const y = value => top+plotHeight*(1-(value-yMin)/(yMax-yMin));
    for (let tick=0;tick<=4;tick++) {
      const value = yMin+(yMax-yMin)*tick/4;
      shapes += `<line x1="${left}" x2="${width-right}" y1="${y(value)}" y2="${y(value)}" stroke="#e7ece3" stroke-dasharray="3 5"/>`;
      shapes += svgText(left-12,y(value)+4,axisNumber(value),'text-anchor="end" fill="#87917f" font-size="11"');
    }
    shapes += `<line x1="${left}" x2="${width-right}" y1="${top+plotHeight}" y2="${top+plotHeight}" stroke="#cbd6c1"/>`;
    shapes += svgText(left,18,chart.ylabel || chart.unit,'fill="#809174" font-size="11"');
    if (chart.type === 'line') {
      const xMin = Math.min(...chart.x), xMax = Math.max(...chart.x);
      const x = value => left+plotWidth*(value-xMin)/(xMax-xMin || 1);
      if (chart.tail) {
        const series = chart.series[0], boundary = chart.tail.threshold;
        const after = chart.x.findIndex(value => value >= boundary), before = Math.max(0, after-1);
        const fraction = (boundary-chart.x[before])/(chart.x[after]-chart.x[before] || 1);
        const boundaryValue = series.values[before]+fraction*(series.values[after]-series.values[before]);
        let points = chart.x.map((value,index) => [value,series.values[index]]).filter(point => chart.tail.side==='left'?point[0]<boundary:point[0]>boundary);
        points = chart.tail.side==='left'?[...points,[boundary,boundaryValue]]:[[boundary,boundaryValue],...points];
        const path = `M${x(points[0][0])},${y(0)} `+points.map(point=>`L${x(point[0])},${y(point[1])}`).join(' ')+` L${x(points[points.length-1][0])},${y(0)} Z`;
        shapes += `<path class="tail-area" d="${path}" fill="#bd6d62" fill-opacity=".42"/>`;
        shapes += svgText(left, height-38, chart.tail.label, 'fill="#a76754" font-size="11"');
      }
      if (chart.shadeBetween && chart.series.length>=2) {
        const upper=chart.x.map((value,index)=>`${x(value)},${y(chart.series[0].values[index])}`);
        const lower=chart.x.map((value,index)=>`${x(value)},${y(chart.series[1].values[index])}`).reverse();
        shapes+=`<polygon points="${upper.concat(lower).join(' ')}" fill="#8dbb8d" opacity=".16"/>`;
      }
      for (let tick=0;tick<=5;tick++) {
        const value = xMin+(xMax-xMin)*tick/5;
        shapes += svgText(x(value),height-bottom+23,number(value,Math.abs(xMax-xMin)<2?2:1),'text-anchor="middle" fill="#87917f" font-size="11"');
      }
      chart.series.forEach((series,index) => {
        const path = series.values.map((value,position) => `${position?'L':'M'}${x(chart.x[position]).toFixed(2)},${y(value).toFixed(2)}`).join(' ');
        shapes += `<path d="${path}" fill="none" stroke="${palette[index%palette.length]}" stroke-width="${index===0?3.4:2.4}" ${index===1?'stroke-dasharray="8 6"':index===2?'stroke-dasharray="3 4"':''}/>`;
        const stride = Math.max(1,Math.floor(series.values.length/50));
        series.values.forEach((value,position) => {
          if (position%stride===0 || position===series.values.length-1) shapes += `<circle cx="${x(chart.x[position])}" cy="${y(value)}" r="${series.values.length<8?4:5}" fill="${palette[index%palette.length]}" fill-opacity="${series.values.length<8?1:0}"><title>${escapeHtml(series.name)}：${chart.x[position].toFixed(4)}, ${value.toFixed(6)}</title></circle>`;
        });
      });
      (chart.markers || []).forEach((marker,index)=>{
        const position=x(marker.x);
        const align=position>left+plotWidth*.6?'end':'start';
        shapes+=`<line x1="${position}" x2="${position}" y1="${top}" y2="${top+plotHeight}" stroke="#b46857" stroke-width="1.3" stroke-dasharray="3 4"/>`;
        shapes+=svgText(position+(align==='end'?-7:7),top+14+index*16,marker.label,`text-anchor="${align}" font-size="10" fill="#a76754"`);
      });
      shapes += svgText(left+plotWidth/2,height-15,chart.xlabel,'text-anchor="middle" fill="#809174" font-size="11"');
    } else {
      const column = plotWidth/chart.values.length;
      chart.values.forEach((value,index) => {
        const x = left+column*(index+.5);
        const yZero = y(0);
        const barY = Math.min(y(value), yZero);
        const barHeight = Math.max(1,Math.abs(y(value)-yZero));
        const color = chart.colors?.[index] || palette[index%palette.length];
        shapes += `<rect x="${x-column*.23}" y="${barY}" width="${column*.46}" height="${barHeight}" rx="4" fill="${color}" opacity=".87"><title>${escapeHtml(chart.labels[index])}：${number(value,6)}</title></rect>`;
        const precise = Math.abs(value)>=10000 ? number(value,0) : number(value,Math.abs(value)<1 ? 6 : 4);
        shapes += svgText(x,value<0?y(value)+18:y(value)-10,precise,'text-anchor="middle" fill="#496445" font-size="11" font-weight="500"');
        const label = chart.labels[index];
        const lines = label.length>12 ? [label.slice(0,12),label.slice(12)] : [label];
        lines.forEach((text,line) => { shapes+=svgText(x,height-bottom+22+line*16,text,'text-anchor="middle" fill="#7c8872" font-size="10"'); });
      });
      if (minimum<0) shapes += `<line x1="${left}" x2="${width-right}" y1="${y(0)}" y2="${y(0)}" stroke="#aebfa1"/>`;
    }
  }
  return `<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="${escapeHtml(chart.title)}"><title>${escapeHtml(chart.title)}</title>${shapes}</svg>`;
}

function chartLegend(chart) {
  if (chart.type !== 'line') return '';
  return `<div class="legend">${chart.series.map((series,index) => `<span><i style="background:${palette[index%palette.length]}"></i>${escapeHtml(series.name)}</span>`).join('')}</div>`;
}

function buildNavigation() {
  const query = document.getElementById('search').value.trim().toLowerCase();
  document.getElementById('navigation').innerHTML = course.groups.map((group,index) => {
    const entries = questions.filter(question => question.group===index+1 && `${question.id} ${question.title} ${question.prompt} ${question.formula} ${question.intuition} ${JSON.stringify(question.knowledge)}`.toLowerCase().includes(query));
    if (!entries.length) return '';
    return `<section class="nav-group"><button class="nav-heading" data-group="${index+1}"><b>0${index+1}</b>${escapeHtml(group[0])}<span style="margin-left:auto;font-size:9px;color:#809b85">${entries.length}</span></button>${entries.map(question => `<a href="#${question.id}" class="nav-item ${question.id===currentId?'active':''}" ${question.id===currentId?'aria-current="page"':''}><span>${question.id}</span><span>${escapeHtml(question.title)}</span>${readIds.has(question.id)?'<span class="dot">✓</span>':''}</a>`).join('')}</section>`;
  }).join('') || '<p class="empty-search">没有匹配的题目，试试“久期”或“VaR”。</p>';
  document.querySelectorAll('[data-group]').forEach(button => button.addEventListener('click',() => { location.hash = `Q${button.dataset.group}-1`; }));
  const count = questions.filter(question => readIds.has(question.id)).length;
  document.getElementById('progress-text').textContent = `${count} / 36`;
  document.getElementById('progress-bar').style.width = `${count/36*100}%`;
}

function sectionLabel(numberText,text) {
  return `<div class="section-label"><span class="number">${numberText}</span>${text}</div>`;
}

function knowledgePanel(knowledge) {
  return `<aside class="chart-note knowledge"><span class="tiny">CONCEPTS & FORMULAS</span><h3>概念与公式速查</h3><dl>${knowledge.concepts.map(([term,definition])=>`<dt>${escapeHtml(term)}</dt><dd>${escapeHtml(definition)}</dd>`).join('')}</dl><h4>公式与解释</h4>${knowledge.formulas.map(formula=>`<div class="knowledge-formula"><b>${escapeHtml(formula.label)}</b><p class="plain-formula">${escapeHtml(formula.plain)}</p>${formulaMarkup(formula.tex)}<small>什么时候用：${escapeHtml(formula.condition)}</small></div>`).join('')}<details open><summary>字母分别代表什么？</summary><dl>${knowledge.symbols.map(([symbol,meaning])=>`<dt>${escapeHtml(symbol)}</dt><dd>${escapeHtml(meaning)}</dd>`).join('')}</dl></details><h4>复习迁移提示</h4><p>${escapeHtml(knowledge.transfer)}</p><small class="exam-notice">${escapeHtml(knowledge.notice)}</small></aside>`;
}

function workedSolution(question) {
  return `<section class="worked-solution"><h2>计算流程与答案</h2><section class="solve-setup"><details class="setup-details"><summary>查看已知条件</summary><dl>${question.knowns.map(([label,value])=>`<dt>${escapeHtml(label)}</dt><dd>${escapeHtml(value)}</dd>`).join('')}</dl></details><p><b>求什么：</b>${escapeHtml(question.prompt)}</p><p><b>第一步：</b>${escapeHtml(question.firstMove)}</p></section><details class="why-method"><summary>为什么从这一步开始？</summary><p>${escapeHtml(question.whyMethod)}</p></details><button type="button" class="toggle-solution" aria-expanded="true">遮住计算与答案，自己试一次</button>${question.sharedBackground?`<details class="shared-background"><summary>查看本组共同已知条件</summary><p>${escapeHtml(question.sharedBackground)}</p></details>`:''}<ol class="calculation-flow">${question.calculationFlow.map((step,index)=>`<li><div class="flow-step-head"><span>${index+1}</span><h3>${escapeHtml(step.title)}</h3></div><code>${escapeHtml(step.calculation)}</code><p>${escapeHtml(step.reason)}</p></li>`).join('')}</ol>${question.expandedCalculation?`<details class="expanded-calculation"><summary>查看逐项核算与完整精度</summary>${question.expandedCalculation.map(step=>`<div class="detail-row"><b>${escapeHtml(step.title)}</b><code>${escapeHtml(step.calculation)}</code><p>${escapeHtml(step.reason)}</p></div>`).join('')}</details>`:''}<div class="result"><small>答案 · 独立推导，非官方答案</small>${escapeHtml(question.result)}</div><p class="pitfall"><b>容易出错的地方</b>${escapeHtml(question.pitfall)}</p>${question.assumption?`<aside class="assumption"><strong>计算口径与假设</strong>${escapeHtml(question.assumption)}</aside>`:''}${question.table?`<div class="table-wrap"><table><thead><tr>${question.table[0].map(cell=>`<th>${escapeHtml(cell)}</th>`).join('')}</tr></thead><tbody>${question.table.slice(1).map(row=>`<tr>${row.map(cell=>`<td>${escapeHtml(cell)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`:''}<details class="inline-original"><summary>对照英文原文</summary><div class="original">${escapeHtml(question.original)}</div></details></section>`;
}

function showQuestion(question) {
  currentId = question.id;
  const group = course.groups[question.group-1];
  const index = questions.indexOf(question);
  main.innerHTML = `<div class="eyebrow">CHAPTER 0${question.group} <span>${escapeHtml(group[0])}</span><button class="source-button" id="source-question">原题 p.${question.pages.join(' / ')} ↗</button></div>
    <div class="heading-row"><h1>${escapeHtml(question.title)}</h1><span class="question-index">${question.id}</span></div>
    <section class="translated-question"><b>原题中文翻译 · ${question.id} · 第${question.pages.join('、')}页</b><p>${escapeHtml(question.translation)}</p></section>
    <p class="lead">${escapeHtml(question.intuition)}</p>
    ${sectionLabel('01','先看图，把逻辑看见')}
    <section class="visual-card"><div class="visual-header"><h2>${escapeHtml(question.chart.title)}</h2><span>VISUAL EXPLANATION</span></div><div class="visual-body"><div class="chart-column"><div class="chart">${chartSvg(question.chart)}</div>${chartLegend(question.chart)}<div class="reading-guide"><b>怎么看这张图</b><p>${escapeHtml(question.read)}</p></div>${workedSolution(question)}</div>${knowledgePanel(question.knowledge)}</div></section>
    ${question.companion?`<section class="visual-card" style="margin-top:16px"><div class="visual-header"><h2>${escapeHtml(question.companion.title)}</h2><span>单独显示差额 · 没有夸大原价格曲率</span></div><div class="visual-body"><div><div class="chart">${chartSvg(question.companion)}</div>${chartLegend(question.companion)}</div><aside class="chart-note"><span class="tiny">ZOOM INTO THE GAP</span><h3>原图太直？<br>那就只看“漏算的部分”。</h3><p>这次纵轴不是价格，而是蓝线减切线的差额。零冲击时差额为0；向左降息、向右升息，差额都为正，形成清楚的U形。蓝色是真实差额，橙色是二阶凸性修正，远离基准点仍有高阶误差。</p></aside></div></section>`:''}
    ${sectionLabel('02','动一下参数，观察为什么')}
    <section class="lab" id="lab"></section>
    <details class="self-check"><summary><strong>想一想：${escapeHtml(question.check)}</strong><span>先想一想，再展开解释 ＋</span></summary><p>${escapeHtml(question.answer)}</p></details>
    <details class="source-disclosure"><summary>对照英文原题与来源 · PDF第 ${question.pages.join('、')} 页</summary><div class="original">${escapeHtml(question.original)}</div><button id="source-bottom">查看原始页图（含完整公式、上下文）↗</button></details>
    <div class="bottom-navigation"><button id="previous" ${index===0?'disabled':''}>← ${index?questions[index-1].id:'第一题'}</button><button class="read-button" id="mark-read">${readIds.has(question.id)?'✓ 已标记看过 · 点击撤销':'标记本题已看过 ✓'}</button><button id="next" ${index===questions.length-1?'disabled':''}>${index<questions.length-1?questions[index+1].id:'最后一题'} →</button></div>`;
  document.getElementById('previous').addEventListener('click',() => { if (index>0) location.hash=questions[index-1].id; });
  document.getElementById('next').addEventListener('click',() => { if (index<questions.length-1) location.hash=questions[index+1].id; });
  document.getElementById('mark-read').addEventListener('click',() => {
    if (readIds.has(question.id)) readIds.delete(question.id); else readIds.add(question.id);
    try { localStorage.setItem('dsc6013-visual-read-v1',JSON.stringify([...readIds])); } catch { toast('浏览器未允许保存；本次会话中仍可标记。'); }
    document.getElementById('mark-read').textContent=readIds.has(question.id)?'✓ 已标记看过 · 点击撤销':'标记本题已看过 ✓';
    buildNavigation();
  });
  ['source-question','source-bottom'].forEach(identifier => document.getElementById(identifier).addEventListener('click',() => openSource(question)));
  buildLab(question);
  document.title=`${question.id} ${question.title} · 看见金融`;
  buildNavigation();
  enhanceStudyView(question);
}

function bondPrice(yieldRate, face=100, coupon=.06, frequency=2) {
  let price=0;
  for (let period=1;period<=3*frequency;period++) price+=(face*coupon/frequency+(period===3*frequency?face:0))/(1+yieldRate/frequency)**period;
  return price;
}

function labHead(title,description) {
  return `<div class="lab-top"><h2>${title}</h2><span class="tag">交互实验 · 不改写原题答案</span></div><p>${description}</p>`;
}

function slider(identifier,label,min,max,step,value,unit) {
  return `<div class="lab-controls"><label for="${identifier}">${label}</label><input id="${identifier}" type="range" min="${min}" max="${max}" step="${step}" value="${value}"><output for="${identifier}" id="${identifier}-value">${value}${unit}</output></div>`;
}

function buildLab(question) {
  const lab=document.getElementById('lab');
  const focused=focusedLab(question,lab);
  if (focused) {
    lab.dataset.mode='focused';
  } else if (question.group<=2) {
    lab.innerHTML=labHead('调一调收益率，看价格怎么变','保持本题现金流不变，只改变折现收益率。此处为实验，不替代上面的原题固定结果。')+slider('yield','年化YTM',1,15,.1,question.group===1?8:5,'%')+'<div class="lab-result" id="lab-result"></div>';
    const update=()=>{
      const rate=Number(document.getElementById('yield').value)/100;
      document.getElementById('yield-value').textContent=`${number(rate*100,1)}%`;
      let price;
      if (question.group===2) price=bondPrice(rate);
      else if (question.id==='Q1-2') price=1000/(1+rate)**3;
      else if (question.id==='Q1-3') price=bondPrice(rate,1000,.10,4);
      else if (question.id==='Q1-4') price=[100,100,1100].reduce((sum,amount,index)=>sum+amount*Math.exp(-rate*(index+1)),0);
      else if (question.id==='Q1-5') price=[60,80,1120].reduce((sum,amount,index)=>sum+amount/(1+rate)**(index+1),0);
      else price=bondPrice(rate,1000,question.id==='Q1-6'?.06:.10,1);
      let extra='收益率越高，同一组正现金流的现值越低。';
      if (question.group===2) {
        const mac=[3,3,3,3,3,103].reduce((sum,amount,index)=>sum+(index+1)/2*amount/(1+rate/2)**(index+1),0)/price;
        extra=`Macaulay久期 ${number(mac,6)} 年 · 修正久期 ${number(mac/(1+rate/2),6)}。久期也随收益率改变，并非固定常数。`;
      }
      document.getElementById('lab-result').innerHTML=`实验价格 <b>${money(price)}</b><br>${extra}`;
    };
    document.getElementById('yield').addEventListener('input',update);update();
  } else if (question.group===3) {
    lab.innerHTML=labHead('你来决定升息还是降息','从基准YTM 5%出发。拖动冲击，比较直线近似、二阶修正和真实重新定价。')+slider('shock','利率变化',-300,300,10,200,'bp')+'<div class="lab-result" id="lab-result"></div><div class="chart" id="lab-chart"></div>';
    const update=()=>{
      const bp=Number(document.getElementById('shock').value),dy=bp/10000;
      const {price,duration,convexity}=course.metrics;
      const linear=-duration*dy,quadratic=linear+.5*convexity*dy*dy,actual=bondPrice(.05+dy)/price-1;
      document.getElementById('shock-value').textContent=`${bp>0?'+':''}${bp}bp`;
      document.getElementById('lab-result').innerHTML=`新YTM <b>${number((.05+dy)*100,2)}%</b> · 久期 <b>${number(linear*100,4)}%</b> · 久期＋凸性 <b>${number(quadratic*100,4)}%</b> · 真实 <b>${number(actual*100,4)}%</b><br>凸性修正为 +${number(.5*convexity*dy*dy*100,6)} 个百分点；${dy===0?'在基准点修正为零。':'无论冲击正负，本题正凸性的二阶修正都向上。'}`;
      document.getElementById('lab-chart').innerHTML=chartSvg({type:'bars',title:'当前冲击下的三种价格变化',labels:['久期','久期＋凸性','真实重估'],values:[linear*100,quadratic*100,actual*100],unit:'价格变化（%）'});
    };
    document.getElementById('shock').addEventListener('input',update);update();
  } else if (question.group===4) {
    const stress=['Q4-8','Q4-9'].includes(question.id);
    lab.innerHTML=labHead('改变相关性与波动，观察风险共振','A、B持仓与负债固定；B日波动保持2%；继续使用正态与√10近似。')+slider('rho','相关系数ρ',-.9,1,.05,stress?.9:.4,'')+slider('sigma-a','A日波动',.5,6,.1,stress?4:1.5,'%')+'<div class="lab-result" id="lab-result"></div>';
    const update=()=>{
      const rho=Number(document.getElementById('rho').value),sa=Number(document.getElementById('sigma-a').value)/100;
      const wa=17/41,wb=24/41;
      const sigma=Math.sqrt(wa*wa*sa*sa+wb*wb*.02*.02+2*wa*wb*rho*sa*.02);
      const value=2.3263478740408408*4100000*sigma*Math.sqrt(10);
      document.getElementById('rho-value').textContent=number(rho,2);
      document.getElementById('sigma-a-value').textContent=number(sa*100,1)+'%';
      document.getElementById('lab-result').innerHTML=`组合日波动 <b>${number(sigma*100,4)}%</b> · 99%十日VaR <b>${money(value)}</b><br>VaR / 权益 = ${number(value/1100000*100,2)}% · ${value>220000?'超过20%警戒线':'未超过20%警戒线'}。这不是破产概率。`;
    };
    ['rho','sigma-a'].forEach(identifier=>document.getElementById(identifier).addEventListener('input',update));update();
  } else if (question.id==='Q5-4') {
    lab.innerHTML=labHead('新增税前收入多少，才能刚好过关？','LGD固定50%、久期固定4年、资本固定576万美元；只改变权证首年税前收入。')+slider('extra-income','新增税前收入',0,100000,100,0,'美元')+'<button type="button" id="income-target">代入刚好达标的收入</button><div class="lab-result" id="lab-result" aria-live="polite"></div>';
    const update=()=>{
      const extra=Number(document.getElementById('extra-income').value),retained=extra*.78,net=819000+retained,ratio=net/5760000;
      document.getElementById('extra-income-value').textContent=money(extra);
      document.getElementById('lab-result').innerHTML=`税前新增 ${money(extra)} × 78% = 税后留下 <b>${money(retained)}</b><br>原有税后819,000 + ${number(retained)} = <b>${money(net)}</b><br>RAROC = ${number(net)}/5,760,000 = <b>${number(ratio*100,6)}%</b> · ${ratio>=.15-1e-12?'达到15%门槛':'未达标，税后还差 '+money(864000-net)}`;
    };
    document.getElementById('extra-income').addEventListener('input',update);
    document.getElementById('income-target').addEventListener('click',()=>{const input=document.getElementById('extra-income');input.step='any';input.value=String(45000/.78);update();});
    update();
  } else if (question.group===5) {
    lab.innerHTML=labHead('两条审批杠杆：减损失，降资本','只改变LGD与久期，其他参数和首年收入确认方式维持题设；不含权证额外收入。')+slider('lgd','违约损失率LGD',10,70,.1,50,'%')+slider('duration','久期',1,6,.01,4,'年')+'<div class="lab-result" id="lab-result"></div>';
    const update=()=>{
      const lgd=Number(document.getElementById('lgd').value)/100,duration=Number(document.getElementById('duration').value);
      const loss=.011*lgd*60000000,net=(1380000-loss)*.78,capital=60000000*duration*.024,ratio=net/capital;
      document.getElementById('lgd-value').textContent=number(lgd*100,1)+'%';
      document.getElementById('duration-value').textContent=number(duration,2)+'年';
      document.getElementById('lab-result').innerHTML=`EL <b>${money(loss)}</b> · 税后NI <b>${money(net)}</b> · CaR <b>${money(capital)}</b><br>RAROC <b>${number(ratio*100,4)}%</b> → ${ratio>=.15?'达到15%门槛':'未达15%门槛'}。LGD动分子，久期动分母。`;
    };
    if(question.id==='Q5-2'){
      document.getElementById('duration').disabled=true;
      lab.querySelector('h2').textContent='只降低LGD，久期固定4年';
      lab.querySelector('.lab-top + p').textContent='本题只允许担保改善LGD；久期固定4年，其他参数不变。观察利润上升如何让RAROC达标。';
    }
    if(question.id==='Q5-3'){
      document.getElementById('lgd').disabled=true;
      lab.querySelector('h2').textContent='只缩短久期，LGD固定50%';
      lab.querySelector('.lab-top + p').textContent='本题没有额外担保，LGD固定50%；只缩短久期，观察风险资本下降如何让RAROC达标。';
    }
    ['lgd','duration'].forEach(identifier=>document.getElementById(identifier).addEventListener('input',update));update();
  } else if (['Q6-4','Q6-5'].includes(question.id)) {
    lab.innerHTML=labHead('选一个评级，重新走一遍定价','采用原题的情景远期曲线约定；价格不包括刚付出的第1年票息。')+'<label for="rating">年末评级 </label><select id="rating"><option>A</option><option selected>BBB</option><option>BB</option><option>B</option></select><div class="lab-result" id="lab-result"></div>';
    const update=()=>{
      const rating=document.getElementById('rating').value;
      const [s1,s2,s3]=course.simulator.curves[rating];
      const f12=(1+s2)**2/(1+s1)-1,f13=Math.sqrt((1+s3)**3/(1+s1))-1;
      const pv1=6.5/(1+f12),pv2=106.5/(1+f13)**2;
      document.getElementById('lab-result').innerHTML=`f₁,₂ <b>${number(f12*100,6)}%</b> · f₁,₃ <b>${number(f13*100,6)}%</b><br>剩余票息PV ${number(pv1,6)} ＋ 末笔CF现值 ${number(pv2,6)} ＝ 年末除息价值 <b>${money(pv1+pv2)}</b>`;
    };
    document.getElementById('rating').addEventListener('change',update);update();
  } else if (['Q6-6','Q6-7'].includes(question.id)) {
    lab.innerHTML=labHead('先选任务，再选概率的世界','这不是数值校准；点击任务，区分现实风险预测与市场定价。')+'<button data-measure="P">估计现实违约频率</button> <button data-measure="Q">复现市场债券价格</button><div class="lab-result" id="lab-result">请选择一个任务。</div>';
    lab.querySelectorAll('[data-measure]').forEach(button=>button.addEventListener('click',()=>{
      document.getElementById('lab-result').textContent=button.dataset.measure==='P'?'现实频率 → 使用P测度框架，考虑历史样本、前瞻信息和风险预测校准。不能直接把风险溢价当作违约频率。':'市场价格 → 使用一致的Q测度定价框架，同时明确回收、利差成分与完整迁移动态；不是只替换D列。';
    }));
  } else {
    lab.innerHTML=labHead('假设回收率变了，隐含PD会怎么变？','保持零息价格固定，采用违约当年末立即回收面值的口径；这只是简化反推模型。')+slider('recovery','回收率',0,80,1,40,'%')+'<div class="lab-result" id="lab-result"></div>';
    const update=()=>{
      const recovery=Number(document.getElementById('recovery').value)/100;
      const d1=1/1.022,d2=1/1.028**2,b1=1/1.039,b2=1/1.051**2;
      const cp1=(1-b1/d1)/(1-recovery);
      const cp2=(d2+recovery*cp1*(d1-d2)-b2)/((1-recovery)*d2);
      document.getElementById('recovery-value').textContent=number(recovery*100,0)+'%';
      document.getElementById('lab-result').innerHTML=`cp(1) <b>${number(cp1*100,5)}%</b> · cp(2) <b>${number(cp2*100,5)}%</b> · p(1,2) <b>${number((cp2-cp1)/(1-cp1)*100,5)}%</b><br>固定市场价格：假设违约回收更高，就需要反推更高PD，才能解释相同信用折价。`;
    };
    document.getElementById('recovery').addEventListener('input',update);update();
  }
  const reset=document.createElement('button');
  reset.className='reset-lab';
  reset.type='button';
  reset.textContent='↺ 恢复实验初始参数';
  reset.addEventListener('click',()=>{
    buildLab(question);
    document.querySelector('.reset-lab').focus({preventScroll:true});
  });
  lab.append(reset);
}

function showOverview() {
  currentId='';
  document.title='看见金融 · DSC6013 逐题可视化';
  main.innerHTML=`<div class="overview-hero"><div class="eyebrow">DSC6013 / VISUAL STUDY GUIDE</div><h1 style="margin-top:15px">金融不只是一串公式。<br><span style="color:#63874d">让每一道题，都有一张解释图。</span></h1><p>6组主题 · 36道小题 · 原题页图对照 · 可拖动参数实验<br>从现金流的时间轴，到利率曲线的弯曲，再到风险资本与评级迁移。</p></div><div class="overview-notice">使用方法：选一道题 → 先读图 → 跟着步骤算 → 拖动参数观察 → 最后自检。<br>本网页是独立推导，不是官方答案。Q1-3的复利口径、Q4-5的边际VaR单位、Q6的回收时点与P/Q混用均已特别标注。</div><div class="overview-grid">${course.groups.map((group,index)=>`<section class="overview-card"><span class="overview-number">0${index+1}</span><h2>${escapeHtml(group[0])}</h2><p>${escapeHtml(group[1])}</p>${questions.filter(question=>question.group===index+1).map(question=>`<a class="nav-item" href="#${question.id}"><span>${question.id}</span><span>${escapeHtml(question.title)}</span>${readIds.has(question.id)?'<span class="dot">✓</span>':''}</a>`).join('')}</section>`).join('')}</div>`;
  buildNavigation();
}

function openSource(question) {
  const pages=question?.pages || [1,2,3,4,5,6,7];
  document.getElementById('source-title').textContent=question?`${question.id} · 原始PDF第 ${pages.join('、')} 页`:'DSC6013 · 原始参考资料（7页）';
  document.getElementById('source-pages').innerHTML=pages.map(page=>`<img src="assets/pages/page-${page}.png" alt="原始参考资料第${page}页" loading="lazy">`).join('')+'<a href="assets/reference.pdf" target="_blank" rel="noopener">打开完整PDF（新窗口）↗</a>';
  document.getElementById('source-dialog').showModal();
}

let toastTimer;
function toast(text) { const element=document.getElementById('toast');element.textContent=text;element.classList.add('visible');clearTimeout(toastTimer);toastTimer=setTimeout(()=>element.classList.remove('visible'),2500); }
function route() {
  let identifier=location.hash.slice(1);
  try { identifier=decodeURIComponent(identifier); } catch { identifier='overview'; }
  const question=questions.find(entry=>entry.id===identifier);
  if (question) showQuestion(question); else showOverview();
  document.getElementById('sidebar').classList.remove('open');
  window.scrollTo(0,0);
}
document.getElementById('search').addEventListener('input',buildNavigation);
document.getElementById('overview').addEventListener('click',()=>{location.hash='overview';});
document.getElementById('source-top').addEventListener('click',()=>openSource());
document.getElementById('close-source').addEventListener('click',()=>document.getElementById('source-dialog').close());
document.getElementById('menu').addEventListener('click',()=>document.getElementById('sidebar').classList.toggle('open'));
document.getElementById('print').addEventListener('click',()=>window.print());
window.addEventListener('hashchange',route);
document.addEventListener('keydown',event=>{
  if (['INPUT','SELECT','TEXTAREA'].includes(event.target.tagName) || document.getElementById('source-dialog').open) return;
  const index=questions.findIndex(question=>question.id===currentId);
  if (event.key==='ArrowRight' && index>=0 && index<35) location.hash=questions[index+1].id;
  if (event.key==='ArrowLeft' && index>0) location.hash=questions[index-1].id;
});
route();
