'use strict';

function focusedLab(question, lab) {
  if(question.id==='Q1-6') {
    lab.innerHTML=labHead('已知价格，反求收益率','固定面值1000、年票息60、3年期。改变买入价格，反求使收款现值等于价格的YTM。')+slider('market-price','市场价格',700,1200,1,950,'美元')+'<div class="lab-result" id="lab-result" aria-live="polite"></div>';
    const update=()=>{
      const target=Number(document.getElementById('market-price').value);
      let lower=-.2,upper=1;
      for(let iteration=0;iteration<90;iteration++){
        const middle=(lower+upper)/2;
        if(bondPrice(middle,1000,.06,1)>target)lower=middle;else upper=middle;
      }
      const rate=(lower+upper)/2;
      document.getElementById('market-price-value').textContent=money(target);
      document.getElementById('lab-result').innerHTML=`反求YTM = <b>${number(rate*100,6)}%</b><br>核对：60/(1+y)+60/(1+y)²+1060/(1+y)³ = <b>${money(bondPrice(rate,1000,.06,1))}</b>，与输入价格${money(target)}相同。<br>买入价越低，同一组未来收款对应的收益率越高。`;
    };
    document.getElementById('market-price').addEventListener('input',update);update();return true;
  }
  if(['Q2-5','Q3-2'].includes(question.id)){
    const convex=question.id==='Q3-2';
    lab.innerHTML=labHead(convex?'改变步长，看差分凸性的误差':'改变步长，看差分久期的误差','固定基准YTM为5%，左右对称改变收益率。实验不改写上方原题要求的10bp或100bp。')+slider('difference-step','左右各移动',.1,200,.1,convex?100:10,'bp')+'<div class="lab-result" id="lab-result" aria-live="polite"></div><div class="chart" id="lab-chart"></div>';
    const update=()=>{
      const basis=Number(document.getElementById('difference-step').value),step=basis/10000;
      const base=bondPrice(.05),below=bondPrice(.05-step),above=bondPrice(.05+step);
      const estimate=convex?(below+above-2*base)/(base*step*step):(below-above)/(2*base*step);
      const exact=convex?course.metrics.convexity:course.metrics.duration;
      const numerator=convex?below+above-2*base:below-above;
      const denominator=convex?base*step*step:2*base*step;
      document.getElementById('difference-step-value').textContent=number(basis,1)+'bp';
      document.getElementById('lab-result').innerHTML=`Δy=${number(step,6)}；P₋(${number((.05-step)*100,3)}%)=${number(below,6)}；P₊(${number((.05+step)*100,3)}%)=${number(above,6)}<br>${convex?'P₋+P₊−2P₀':'P₋−P₊'} = ${number(numerator,9)}；分母=${number(denominator,9)}<br>近似值 <b>${number(estimate,6)}</b>；精确值 <b>${number(exact,6)}</b>；差额 <b>${number(estimate-exact,9)}</b><br>此实验范围内可观察到步长误差；更小步长也可能受到浮点相减误差影响，不是无限缩小就永远更好。`;
      document.getElementById('lab-chart').innerHTML=chartSvg({type:'line',title:'当前差分所用的三个价格点',x:[(.05-step)*100,5,(.05+step)*100],series:[{name:'重新折现价格',values:[below,base,above]}],xlabel:'YTM（%）· 局部放大',ylabel:'价格（美元）'});
    };
    document.getElementById('difference-step').addEventListener('input',update);update();return true;
  }
  return false;
}
