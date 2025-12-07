/**
 * 初始化：应用背景、无其他功能
 * 目标：严格贴合“背景1.jpg”基础上叠加文字牌与白字说明
 */
function initPage(){
  applyBackground();
  initCubePaging();
  initBgm();
}

/**
 * 设置封面背景图
 * 说明：图片来自同级目录，命名为“背景1.jpg”
 */
function applyBackground(){
  var sec=document.querySelector('.cover');
  if(!sec) return;
  var bg=sec.getAttribute('data-bg');
  if(bg) sec.style.backgroundImage="url('"+bg+"')";
}

/**
 * 顺序弹出文字：从上到下逐个出现，结束后保持静止
 * 实现：收集 .pop-target，按固定间隔依次添加 .pop-in
 */
/**
 * 为特定容器内的元素执行顺序弹出
 * 行为：每次页面激活都重新播放；logo不参与（未标记 pop-target）
 */
function runSequentialPopFor(container){
  if(!container) return;
  // 如果存在流程项，按项作为“组”一次性弹出（序号+名字一起）
  var groups=[].slice.call(container.querySelectorAll('.flow-item'));
  if(groups.length>0){
    var delay=180;
    groups.forEach(function(li){
      var pair = li.querySelector('.pair.pop-target');
      if(pair){
        pair.classList.remove('pop-in');
        pair.style.opacity = 0;
        pair.style.transform = 'scale(.92) translateY(8px)';
      }
    });
    groups.forEach(function(li,idx){
      setTimeout(function(){
        var pair = li.querySelector('.pair.pop-target');
        if(pair){
          void pair.offsetWidth; // 强制重绘
          pair.classList.add('pop-in');
        }
      }, idx*delay);
    });
    return;
  }
  // 普通模式：逐个元素弹出
  var targets=[].slice.call(container.querySelectorAll('.pop-target'));
  if(targets.length===0) return;
  targets.forEach(function(el){ el.classList.remove('pop-in'); el.style.opacity=0; el.style.transform='scale(.92) translateY(8px)'; });
  var delay2=160;
  targets.forEach(function(el,idx){ setTimeout(function(){ el.classList.add('pop-in'); }, idx*delay2); });
}

/**
 * 立方体翻页（上下滑动触发）
 * 效果：当前页以立方体方式翻出，下一页翻入
 */
function initCubePaging(){
  var pages=[].slice.call(document.querySelectorAll('.page'));
  if(pages.length<=1) return;
  var idx=0;
  var anim=false;
  pages[idx].classList.add('active');
  runSequentialPopFor(pages[idx]);
  setRotorSpin(pages[idx], true);

  function goto(next){
    if(next===idx || next<0 || next>=pages.length || anim) return;
    anim=true;
    var dir = next>idx ? 'up' : 'down';
    var outCls = dir==='up' ? 'anim-out-up' : 'anim-out-down';
    var inCls = dir==='up' ? 'anim-in-up' : 'anim-in-down';

    var cur=pages[idx];
    var nxt=pages[next];
    nxt.classList.add('active');
    setRotorSpin(cur, false);
    setRotorSpin(nxt, true);
    cur.classList.add(outCls);
    nxt.classList.add(inCls);

    var doneCount=0;
    function done(){
      doneCount++;
      if(doneCount<2) return;
      cur.classList.remove(outCls,'active');
      nxt.classList.remove(inCls);
      idx=next;
      anim=false;
      runSequentialPopFor(pages[idx]);
    }
    cur.addEventListener('animationend',done,{once:true});
    nxt.addEventListener('animationend',done,{once:true});
  }

  // 鼠标滚轮（PC）
  window.addEventListener('wheel',function(e){
    if(Math.abs(e.deltaY)<10) return;
    goto(e.deltaY>0?idx+1:idx-1);
  },{passive:true});

  // 触控（手机）
  var startY=0, dy=0;
  window.addEventListener('touchstart',function(e){startY=e.touches[0].clientY; dy=0;},{passive:true});
  window.addEventListener('touchmove',function(e){dy=e.touches[0].clientY-startY;},{passive:true});
  window.addEventListener('touchend',function(){
    var th=50;
    if(dy<-th) goto(idx+1); else if(dy>th) goto(idx-1);
  },{passive:true});
}

/**
 * 控制序号图标旋转：页面激活时添加旋转，离开时取消
 */
function setRotorSpin(container, on){
  if(!container) return;
  var rotors=[].slice.call(container.querySelectorAll('.rotor'));
  rotors.forEach(function(r){ r.classList.toggle('spin', !!on); });
}

/**
 * 移动端适配优化
 */
function initMobileOptimization(){
  // 防止双击缩放（iOS Safari）
  var lastTouchEnd = 0;
  document.addEventListener('touchend', function(event) {
    var now = Date.now();
    if (now - lastTouchEnd <= 300) {
      event.preventDefault();
    }
    lastTouchEnd = now;
  }, false);
  
  // 处理横竖屏切换
  window.addEventListener('orientationchange', function() {
    setTimeout(function() {
      // 强制重新计算视口
      var viewport = document.querySelector('meta[name="viewport"]');
      if (viewport) {
        viewport.setAttribute('content', 
          'width=device-width, initial-scale=1.0, maximum-scale=5.0, minimum-scale=0.5, user-scalable=yes, viewport-fit=cover');
      }
      // 触发resize事件，让页面重新布局
      window.dispatchEvent(new Event('resize'));
    }, 100);
  });
  
  // 处理窗口大小变化（折叠屏等）
  var resizeTimer;
  window.addEventListener('resize', function() {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(function() {
      window.dispatchEvent(new Event('resize'));
    }, 150);
  });
  
  // iOS Safari 地址栏隐藏/显示时的处理
  var vh = window.innerHeight * 0.01;
  document.documentElement.style.setProperty('--vh', vh + 'px');
  
  window.addEventListener('resize', function() {
    var vh = window.innerHeight * 0.01;
    document.documentElement.style.setProperty('--vh', vh + 'px');
  });
  
  // 防止iOS Safari橡皮筋效果（可选，如果不需要可以注释掉）
  // document.body.addEventListener('touchmove', function(e) {
  //   if (e.target.closest('.cube')) {
  //     e.preventDefault();
  //   }
  // }, { passive: false });
}

document.addEventListener('DOMContentLoaded', function() {
  initPage();
  initMobileOptimization();
});
/**
 * 初始化背景音乐：按钮控制，首次手势触发播放
 */
function initBgm(){
  var audio = document.getElementById('bgm');
  var btn = document.getElementById('audio-toggle');
  if(!audio || !btn) return;
  resolveBgm(audio, btn);
  function play(){ audio.play().then(function(){ btn.classList.add('playing'); }).catch(function(){}); }
  function pause(){ audio.pause(); btn.classList.remove('playing'); }
  btn.addEventListener('click', function(){ if(audio.paused) play(); else pause(); });
  audio.addEventListener('playing', function(){ btn.classList.add('playing'); });
  audio.addEventListener('pause', function(){ btn.classList.remove('playing'); });
  audio.addEventListener('error', function(){ btn.classList.add('disabled'); alert('未找到音乐文件（优先 1.MP3），请将音频放到同目录或通过 ?bgm=指定。'); });
  audio.addEventListener('canplay', function(){
    // 自动播放（若浏览器限制则忽略），用户点击按钮可停止
    play();
  }, { once:true });
  // 若自动播放被拦截，则在首次手势后触发
  var once=false; function kickoff(){ if(!once){ once=true; play(); document.removeEventListener('touchend',kickoff); document.removeEventListener('click',kickoff);} }
  document.addEventListener('touchend', kickoff, { passive:true });
  document.addEventListener('click', kickoff);
}

/**
 * 解析并设置 BGM 源：支持 URL 参数与常见文件名回退
 */
async function resolveBgm(audio, btn){
  var params = new URLSearchParams(location.search);
  var override = params.get('bgm');
  var candidates = [];
  if(override){ candidates.push(override); }
  candidates.push(
    '1.MP3','1.mp3',
    '2.MP3','2.mp3',
    '最新.MP3','最新.mp3',
    'new.mp3','new_bgm.mp3',
    'bgm.mp3','bgm.m4a','bgm.ogg','音乐.mp3','music.mp3','audio.mp3'
  );
  for(const name of candidates){
    try{
      const res = await fetch(name, { method:'HEAD' });
      if(res.ok){ audio.src = name; btn.classList.remove('disabled'); return; }
    }catch(e){ /* ignore */ }
  }
  btn.classList.add('disabled');
}
