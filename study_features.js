'use strict';

function enhanceStudyView(question) {
  const flow=document.querySelector('.calculation-flow');
  const preciseSteps=[];
  flow.querySelectorAll('code').forEach((element,index)=>{
    const original=element.textContent;
    const compact=original.replace(/\d[\d,]*\.\d{7,}/g,value=>{
      const numeric=Number(value.replace(/,/g,''));
      return numeric.toLocaleString('en-US',numeric>=1?{maximumFractionDigits:6}:{maximumSignificantDigits:6});
    });
    if(compact===original)return;
    preciseSteps.push(question.calculationFlow[index]);
    element.textContent=compact.replace(/=/g,'≈');
  });
  if(preciseSteps.length){
    let details=document.querySelector('.expanded-calculation');
    if(!details){
      details=document.createElement('details');
      details.className='expanded-calculation';
      const summary=document.createElement('summary');
      summary.textContent='查看完整精度计算';
      details.append(summary);
      flow.after(details);
    }
    const note=document.createElement('p');
    note.className='precision-note';
    note.textContent='主流程的长小数已简写，并用约等号提示；答案仍按未舍入数据计算。完整数值见下方展开项。';
    flow.after(note);
    const heading=document.createElement('h3');
    heading.textContent='流程中的完整数值';
    details.append(heading);
    preciseSteps.forEach(step=>{
      const row=document.createElement('div');
      row.className='detail-row precision-row';
      const title=document.createElement('b');
      title.textContent=step.title;
      const calculation=document.createElement('code');
      calculation.textContent=step.calculation;
      row.append(title,calculation);
      details.append(row);
    });
  }
  document.querySelectorAll('.calculation-flow code,.detail-row code').forEach(renderCalculation);
  const solution=document.querySelector('.worked-solution');
  const toggle=solution.querySelector('.toggle-solution');
  toggle.addEventListener('click',()=>{
    const show=toggle.getAttribute('aria-expanded')!=='true';
    toggle.setAttribute('aria-expanded',String(show));
    toggle.textContent=show?'遮住计算与答案，自己试一次':'显示计算与答案';
    solution.querySelectorAll('.calculation-flow,.expanded-calculation,.result,.table-wrap,.pitfall').forEach(element=>{element.hidden=!show;});
  });
  const chart=document.querySelector('.chart-column > .chart');
  if(['timeline','centroid'].includes(question.chart.type)){
    const controls=document.createElement('div');controls.className='chart-link-controls';
    controls.innerHTML='<b>逐笔对照图与计算</b><div>'+question.chart.times.map((time,index)=>`<button type="button" data-select-period="${index}" aria-pressed="false">${time}年</button>`).join('')+'</div><p class="period-explanation" aria-live="polite">点击时间，查看这笔钱的完整计算。</p>';
    chart.after(controls);
    controls.querySelectorAll('button').forEach(button=>button.addEventListener('click',()=>{
      const index=Number(button.dataset.selectPeriod),time=question.chart.times[index];
      controls.querySelectorAll('button').forEach(item=>item.setAttribute('aria-pressed',String(item===button)));
      chart.querySelectorAll('[data-period]').forEach(item=>item.classList.toggle('selected-period',Number(item.dataset.period)===index));
      document.querySelectorAll('.expanded-calculation .detail-row').forEach((row,rowIndex)=>row.classList.toggle('selected-detail',rowIndex===index));
      const details=document.querySelector('.expanded-calculation');
      if(details)details.open=true;
      let message;
      if(question.chart.type==='timeline'){
        const cash=question.chart.cash[index],present=question.chart.present[index];
        const rule=question.id==='Q1-4'?`e^(−0.08×${time})`:question.id==='Q1-3'?`1/1.02^${index+1}`:question.id==='Q2-1'?`1/1.025^${index+1}`:`1/1.08^${time}`;
        message=`${time}年收${money(cash)}；现值 = ${cash} × ${rule} = ${money(present)}（精确值 ${number(present,9)}）。`;
      } else {
        const weight=question.chart.weights[index];
        message=`${time}年这笔的现值权重=${number(weight*100,6)}%；对久期贡献=${time}×${number(weight,9)}=${number(time*weight,9)}年。六笔贡献相加才是总久期。`;
      }
      controls.querySelector('p').textContent=message;
    }));
  }
  if(question.group===3){
    const button=document.createElement('button');button.type='button';button.className='convexity-focus';button.textContent='突出曲线与切线的差额';button.setAttribute('aria-pressed','false');
    button.addEventListener('click',()=>{const active=button.getAttribute('aria-pressed')!=='true';button.setAttribute('aria-pressed',String(active));document.querySelectorAll('.visual-card').forEach(card=>card.classList.toggle('focus-convexity',active));button.textContent=active?'取消差额高亮':'突出曲线与切线的差额';});
    chart.after(button);
  }
}
