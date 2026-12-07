'use strict';

(() => {
  const buddy=document.querySelector('.study-buddy');
  const bubble=document.getElementById('buddy-bubble');
  const character=document.getElementById('buddy-character');
  const message=document.getElementById('buddy-message');
  const speak=document.getElementById('buddy-speak');
  let tipIndex=0;
  const speechAvailable='speechSynthesis' in window&&'SpeechSynthesisUtterance' in window;
  document.getElementById('close-sidebar').addEventListener('click',()=>{
    document.getElementById('sidebar').classList.remove('open');
    document.getElementById('menu').focus();
  });
  if(!speechAvailable){speak.disabled=true;speak.title='当前浏览器不支持朗读，文字提示仍可使用';}
  function stopSpeech(){if(speechAvailable)window.speechSynthesis.cancel();}
  function setExpanded(expanded){
    buddy.classList.toggle('is-collapsed',!expanded);
    character.setAttribute('aria-expanded',String(expanded));
    bubble.hidden=!expanded;
    if(!expanded)stopSpeech();
  }
  function nextTip(){
    stopSpeech();
    const question=window.COURSE.questions.find(item=>'#'+item.id===location.hash);
    const tips=question?[
      '先别急着套公式。这题先做这一步：'+question.firstMove,
      '读图时，先看坐标轴和单位，再看曲线或现金流表示什么。',
      '卡住了就展开“为什么从这一步开始”，把方法想明白再算。',
      '长小数不用背。主流程看逻辑，需要核对时再展开完整数值。',
    ]:['先选一道题吧，我们从图开始看。','一次弄懂一道题就好，不用急着刷完36题。'];
    message.textContent=tips[tipIndex%tips.length];
    tipIndex++;
    setExpanded(true);
  }
  document.getElementById('buddy-next').addEventListener('click',nextTip);
  character.addEventListener('click',nextTip);
  document.getElementById('buddy-hide').addEventListener('click',()=>{setExpanded(false);character.focus();});
  speak.addEventListener('click',()=>{
    if(!speechAvailable)return;
    stopSpeech();
    const utterance=new SpeechSynthesisUtterance(message.textContent);
    utterance.lang='zh-CN';
    utterance.rate=.95;
    const voice=window.speechSynthesis.getVoices().find(item=>item.lang.startsWith('zh')&&item.localService);
    if(voice)utterance.voice=voice;
    window.speechSynthesis.speak(utterance);
  });
  window.addEventListener('hashchange',()=>{tipIndex=0;stopSpeech();message.textContent='换到新题啦。先读题，再看图，需要提示就点我。';});
  window.addEventListener('pagehide',stopSpeech);
})();
