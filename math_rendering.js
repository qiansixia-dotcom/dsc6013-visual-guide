'use strict';

function formulaMarkup(tex) {
  return `<div class="math-formula">${katex.renderToString(tex,{displayMode:true,throwOnError:true,trust:false,strict:false,output:'htmlAndMathml'})}</div>`;
}

function calculationTex(value) {
  const superscripts={'⁰':'0','¹':'1','²':'2','³':'3','⁴':'4','⁵':'5','⁶':'6','⁷':'7','⁸':'8','⁹':'9','⁻':'-','⁺':'+','ᵏ':'k','ⁿ':'n','ʳ':'r','ᵗ':'t','ᵐ':'m','ᵀ':'T','⁽':'(','⁾':')','·':'.'};
  const subscripts={'₀':'0','₁':'1','₂':'2','₃':'3','₄':'4','₅':'5','₆':'6','₇':'7','₈':'8','₉':'9','₋':'-','₊':'+','ₖ':'k','ₜ':'t','ᵢ':'i','ⱼ':'j','ₐ':'a','ₚ':'p'};
  const expression=String(value).replace(/([⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺ᵏⁿʳᵗᵐᵀ⁽⁾]+(?:·[⁰¹²³⁴⁵⁶⁷⁸⁹]+)?)/g,match=>'^{'+[...match].map(letter=>superscripts[letter]||letter).join('')+'}')
    .replace(/[₀₁₂₃₄₅₆₇₈₉₋₊ₖₜᵢⱼₐₚ]+/g,match=>'_{'+[...match].map(letter=>subscripts[letter]).join('')+'}')
    .replace(/_([A-Za-z]+)/g,'_{$1}');
  let result='';
  for(let index=0;index<expression.length;index++){
    const letter=expression[index];
    if(/[\u3400-\u9fff]/.test(letter)){
      let phrase=letter;
      while(index+1<expression.length&&/[\u3400-\u9fff]/.test(expression[index+1]))phrase+=expression[++index];
      result+='\\text{'+phrase+'}';
    } else if(letter==='√'){
      if(expression[index+1]==='('){
        let depth=1,inner='';index+=2;
        while(index<expression.length&&depth){const next=expression[index];if(next==='(')depth++;if(next===')')depth--;if(depth)inner+=next;index++;}
        index--;result+='\\sqrt{'+calculationTex(inner)+'}';
      } else {
        let term='';while(index+1<expression.length&&/[0-9A-Za-z.]/.test(expression[index+1]))term+=expression[++index];
        result+='\\sqrt{'+term+'}';
      }
    } else {
      result+=({'/':'\\div ','÷':'\\div ','×':'\\times ','−':'-','→':'\\longrightarrow ','≈':'\\approx ','≥':'\\ge ','≤':'\\le ','Σ':'\\sum ','∂':'\\partial ','½':'\\frac12 ','%':'\\%','$':'\\$','&':'\\&','…':'\\ldots ','；':'\\quad ','：':':','，':',','（':'(','）':')','Φ':'\\Phi '}[letter]||letter);
    }
  }
  return result;
}

function renderCalculation(element) {
  const original=element.textContent;
  element.dataset.originalCalculation=original;
  const tex=calculationTex(original);
  try {
    element.innerHTML=katex.renderToString(tex,{displayMode:true,throwOnError:true,trust:false,strict:false,output:'htmlAndMathml'});
    element.classList.add('rendered-calculation');
  } catch {
    element.textContent=original;
    element.dataset.mathFallback='true';
  }
}
