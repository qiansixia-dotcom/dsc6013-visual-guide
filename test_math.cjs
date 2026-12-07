const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const katex=require('./assets/katex/katex.min.js');
const context={window:{},katex};
vm.createContext(context);
vm.runInContext(fs.readFileSync(path.join(__dirname,'data.js'),'utf8'),context);
vm.runInContext(fs.readFileSync(path.join(__dirname,'math_rendering.js'),'utf8'),context);
let formulas=0,calculations=0;
for(const question of context.window.COURSE.questions){
  for(const formula of question.knowledge.formulas){
    assert.ok(katex.renderToString(formula.tex,{throwOnError:true,strict:false}).includes('katex'));
    formulas++;
  }
  for(const step of [...question.calculationFlow,...(question.expandedCalculation||[])]){
    assert.ok(katex.renderToString(context.calculationTex(step.calculation),{throwOnError:true,strict:false}).includes('katex'));
    calculations++;
  }
}
const derivative=context.window.COURSE.questions.find(question=>question.id==='Q2-3').knowledge.formulas[1];
assert.equal(derivative.tex,String.raw`D_{\mathrm{mod}}=-\frac1P\frac{\partial P}{\partial y}`);
console.log(`PASS: ${formulas} mathematical formulas and ${calculations} calculation expressions render offline without parse errors.`);
