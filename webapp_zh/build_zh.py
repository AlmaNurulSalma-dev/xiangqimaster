"""Build the Chinese demo page from the English one.

    python webapp_zh/build_zh.py

reads   webapp/index.html      (the English page, the source of truth)
writes  webapp_zh/index.html   (generated: do not edit it by hand)

Only the words change. Every replacement below names an exact piece of the
English page and says how many times it must occur there; if the English page
has changed so that a piece no longer matches, the build stops and names it,
instead of quietly leaving that piece in English. So after any edit to the
English page, rerun this script: it either rebuilds the Chinese page or says
which line needs a new translation.

Internal values the code compares against ('Red', 'level', preset keys, agent
ids) are left alone; only what reaches the screen is translated.
"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "webapp", "index.html")
OUT = os.path.join(HERE, "index.html")

# (english, chinese, times it must occur in the English page)
R: list[tuple[str, str, int]] = []


def r(old: str, new: str, n: int = 1) -> None:
    R.append((old, new, n))


# ───────── head, fonts ─────────
r('<html lang="en">', '<html lang="zh-CN">')
r("<title>XIANGQIMASTER</title>", "<title>象棋大师</title>")
# Press Start 2P and Pixelify Sans have no Chinese glyphs. Latin letters and
# digits keep the pixel faces; Chinese falls through to the next family in the
# stack. ZCOOL QingKe HuangYou is a blocky display face that sits well beside
# a pixel font; Noto Sans SC is the reading face.
r('<link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Pixelify+Sans:wght@400;600;700&display=swap" rel="stylesheet">',
  '<link href="https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Pixelify+Sans:wght@400;600;700&display=swap" rel="stylesheet">\n'
  '<link href="https://fonts.googleapis.com/css2?family=ZCOOL+QingKe+HuangYou&family=Noto+Sans+SC:wght@400;700&display=swap" rel="stylesheet">')
r('--pix:"Press Start 2P",monospace;',
  '--pix:"Press Start 2P","ZCOOL QingKe HuangYou","Microsoft YaHei",monospace;')
r('--mono:"Pixelify Sans",ui-monospace,monospace;',
  '--mono:"Pixelify Sans","Noto Sans SC","Microsoft YaHei",ui-monospace,monospace;')
r(".lastmove .movenote:empty::before{content:'No move graded yet.'}",
  ".lastmove .movenote:empty::before{content:'还没有评过分的着法。'}")
r(".fighter.thinking::after{content:'THINKING…';",
  ".fighter.thinking::after{content:'思考中…';")
# No CSS is changed: sizes, spacing and layout are the English page's own.

# ───────── the name of the demo ─────────
r('<h1 class="pix-title">XIANGQI<br><span class="gpt">MASTER</span></h1>',
  '<h1 class="pix-title">象棋<br><span class="gpt">大师</span></h1>')
r('<h1>XIANGQI<span class="gpt">MASTER</span></h1>', '<h1>象棋<span class="gpt">大师</span></h1>')
r('<div class="vsmark">VS</div>', '<div class="vsmark">对</div>')

# ───────── landing and loading ─────────
r('<p class="pix-body">I hooked a <mark>neural net</mark> up to a <mark>Xiangqi board</mark>. It learned from human games, and search taught it to pick better moves. See if it can beat you.</p>',
  '<p class="pix-body">我把一个<mark>神经网络</mark>接到了<mark>象棋棋盘</mark>上。它从人类对局中学会下棋，搜索又教会它挑选更好的着法。看看它能不能赢你。</p>')
r('<button id="startBtn" class="pix-cta">Oh yeah? Game on</button>',
  '<button id="startBtn" class="pix-cta">是吗？来一局</button>')
r('<div class="land-foot">象棋 · a thesis demo: five ways to learn the game, and what search adds</div>',
  '<div class="land-foot">象棋 · 毕业论文演示：学棋的五种方法，以及搜索带来了什么</div>')
r('<h2 class="pix-title sm">LOADING<span class="blink">_</span></h2>',
  '<h2 class="pix-title sm">加载中<span class="blink">_</span></h2>')
r('<div class="pix-body sm" id="loadLine">Booting the engines...</div>',
  '<div class="pix-body sm" id="loadLine">正在启动引擎...</div>')
r("""const LOAD_MSGS=['Booting the engines...','Loading the neural nets...','Warming up Pikafish...',
  'Reticulating splines...','Teaching the AI some manners...','Almost there...'];""",
  """const LOAD_MSGS=['正在启动引擎...','正在加载神经网络...','正在预热皮卡鱼...',
  '正在整理棋谱...','正在教电脑讲礼貌...','马上就好...'];""")
r("line.textContent='Ready. Fight!';", "line.textContent='准备就绪，开战！';")

# ───────── header ─────────
r('<div class="modebar" role="tablist" aria-label="Mode">',
  '<div class="modebar" role="tablist" aria-label="模式">')
r('title="Play a game yourself against one of the agents">You vs AI</button>',
  'title="亲自与其中一位智能体对弈">你 对 电脑</button>')
r('title="Watch two agents play each other">AI vs AI</button>',
  'title="观看两位智能体互相对弈">电脑 对 电脑</button>')
r('<button class="hbtn" id="helpBtn" title="How to play, and what the marks mean (press ?)">?<span class="lg"> help</span></button>',
  '<button class="hbtn" id="helpBtn" title="怎么下棋，以及各种标记的含义（按 ?）">?<span class="lg"> 帮助</span></button>')
r('<button class="back" id="backBtn" title="Back to the start screen">&#9664;<span class="lg"> menu</span></button>',
  '<button class="back" id="backBtn" title="返回开始画面">&#9664;<span class="lg"> 菜单</span></button>')
r("""if(b){ b.innerHTML=`<span class="lg">sound </span>${m?'off':'on'}`; b.setAttribute('aria-label',m?'Sound off':'Sound on'); b.setAttribute('aria-pressed',String(m));
    b.title=m?'Sound is off. Click or press M to turn it on.':'Sound is on. Click or press M to turn it off.'; }""",
  """if(b){ b.innerHTML=`<span class="lg">声音 </span>${m?'关':'开'}`; b.setAttribute('aria-label',m?'声音已关':'声音已开'); b.setAttribute('aria-pressed',String(m));
    b.title=m?'声音已关闭。点击或按 M 打开。':'声音已打开。点击或按 M 关闭。'; }""")

# ───────── left column, board column ─────────
r('<p class="ptitle">THE MATCHUP</p>', '<p class="ptitle">对阵</p>')
r('<p class="ptitle">MOVES</p>', '<p class="ptitle">着法</p>')
r('<div class="movelist" id="moveList"><span class="hd"></span><span class="hd r">RED</span><span class="hd b">BLACK</span><span class="empty">No moves yet.</span></div>',
  '<div class="movelist" id="moveList"><span class="hd"></span><span class="hd r">红方</span><span class="hd b">黑方</span><span class="empty">还没有着法。</span></div>')
r("""const MOVE_HEAD='<span class="hd"></span><span class="hd r">RED</span><span class="hd b">BLACK</span>';
function moveListClear(){ $('moveList').innerHTML=MOVE_HEAD+'<span class="empty">No moves yet.</span>'; }""",
  """const MOVE_HEAD='<span class="hd"></span><span class="hd r">红方</span><span class="hd b">黑方</span>';
function moveListClear(){ $('moveList').innerHTML=MOVE_HEAD+'<span class="empty">还没有着法。</span>'; }""")
r("""list.insertAdjacentHTML('beforeend','<span class="empty">No moves yet.</span>');""",
  """list.insertAdjacentHTML('beforeend','<span class="empty">还没有着法。</span>');""")
r('<button class="gosec cmpbtn" id="compareBtn">&#9878; Compare this position</button>',
  '<button class="gosec cmpbtn" id="compareBtn">&#9878; 比较这个局面</button>')
r('<span class="ttl">WHO IS AHEAD</span>', '<span class="ttl">谁占优</span>')
r('aria-valuemax="100" aria-valuenow="50" aria-label="Advantage"\n             title="Advantage — red fills from the bottom as Red takes over">',
  'aria-valuemax="100" aria-valuenow="50" aria-label="优势"\n             title="优势：红方占优时，红色从底部向上填充">')
r("bar.title='Advantage — red fills from the '+(on?'top':'bottom')+' as Red takes over';",
  "bar.title='优势：红方占优时，红色从'+(on?'顶部向下':'底部向上')+'填充';")
r('<div class="txt" id="loadTxt">The players are playing the game out…</div>',
  '<div class="txt" id="loadTxt">棋手们正在下这盘棋…</div>')
r('<div class="goban" id="goBanner">DRAW</div>', '<div class="goban" id="goBanner">和棋</div>')
r('<button class="playbtn" id="goAgain">&#8635; REMATCH</button>',
  '<button class="playbtn" id="goAgain">&#8635; 再来一局</button>')
r('<button class="gosec" id="goClose">Review the game</button>',
  '<button class="gosec" id="goClose">复盘这盘棋</button>')
r('<div class="plyline" id="plyLine" role="status" aria-live="polite">Pick two players and press Play.</div>',
  '<div class="plyline" id="plyLine" role="status" aria-live="polite">选好两位棋手，然后按“开始对局”。</div>')

# ───────── right column ─────────
r('<button class="playbtn" id="playBtn">&#9654; PLAY GAME</button>',
  '<button class="playbtn" id="playBtn">&#9654; 开始对局</button>')
r('<button id="ppBtn" disabled>&#9208; Pause</button>', '<button id="ppBtn" disabled>&#9208; 暂停</button>')
r('<button id="restartBtn" disabled>&#8635; Restart</button>', '<button id="restartBtn" disabled>&#8635; 重新开始</button>')
r('<label class="fld" for="speed">Speed <span id="speedTxt"', '<label class="fld" for="speed">速度 <span id="speedTxt"')
r('<div class="keyhint">&#8592; &#8594; to step</div>', '<div class="keyhint">&#8592; &#8594; 逐步查看</div>')
r("""const SPEED_WORDS=['Slow','Slow','Steady','Steady','Steady','Brisk','Brisk',
                   'Brisk','Fast','Fast','Skip ahead'];""",
  """const SPEED_WORDS=['慢','慢','平稳','平稳','平稳','较快','较快',
                   '较快','快','快','直接跳到结尾'];""")
r("playing=true;$('ppBtn').textContent='⏸ Pause';", "playing=true;$('ppBtn').textContent='⏸ 暂停';")
r("$('ppBtn').textContent='▶ Resume';", "$('ppBtn').textContent='▶ 继续';")
r('<label class="fld" for="sideSel">Your side</label>', '<label class="fld" for="sideSel">你执哪一方</label>')
r('<select id="sideSel"><option value="red">Red (you move first)</option><option value="black">Black</option></select>',
  '<select id="sideSel"><option value="red">红方（你先走）</option><option value="black">黑方</option></select>')
r('<label class="fld" for="oppSel">Your opponent</label>', '<label class="fld" for="oppSel">你的对手</label>')
r('<div class="oppgrid" id="oppGrid" role="radiogroup" aria-label="Your opponent"></div>',
  '<div class="oppgrid" id="oppGrid" role="radiogroup" aria-label="你的对手"></div>')
r('<button class="playbtn" id="humanStartBtn">&#9654; START GAME</button>',
  '<button class="playbtn" id="humanStartBtn">&#9654; 开始对局</button>')
r('<button id="undoBtn">&#8630; Take back</button>', '<button id="undoBtn">&#8630; 悔棋</button>')
r('<button id="resignBtn">&#9872; Resign</button>', '<button id="resignBtn">&#9872; 认输</button>')
r('title="Network players choose among their likely moves by chance and minimax breaks exact ties by chance, so each game differs; network players can play a little weaker">\n        <input type="checkbox" id="varyChk" /> Vary play — a different game each run',
  'title="网络棋手按概率在可能的着法中选择，极小化极大搜索遇到评分完全相同时随机取舍，因此每盘棋都不一样；网络棋手可能会下得稍弱一些">\n        <input type="checkbox" id="varyChk" /> 变化走法：每次都是不同的一盘棋')
r('<p class="ptitle">LAST MOVE</p>', '<p class="ptitle">上一步</p>')
r('<p class="gradekey" id="gradeKey" aria-label="What the move marks mean"></p>',
  '<p class="gradekey" id="gradeKey" aria-label="着法标记的含义"></p>')
r('title="Height = size of the lead, read by the engine after every move. Click or drag to jump the board to a moment.">',
  'title="高度表示优势大小，由引擎在每一步之后判断。点击或拖动可让棋盘跳到那一刻。">')
r('<span class="title">WHO IS AHEAD</span>', '<span class="title">谁占优</span>')
r('<span class="ghint">the lead, after every move</span>', '<span class="ghint">每一步之后的优势</span>')
r("$('srcTxt').textContent='eval: '+JSON.parse(e.data).source;", "{const s=JSON.parse(e.data).source; $('srcTxt').textContent='评估：'+({'Pikafish':'皮卡鱼','Value head':'价值头','n/a':'无'}[s]||s);}")

# ───────── dialogs ─────────
r('<h2 id="leaveTtl">Leave this game?</h2>', '<h2 id="leaveTtl">离开这盘棋？</h2>')
r('<p id="leaveTxt">The game in progress will be lost.</p>', '<p id="leaveTxt">正在进行的这盘棋将会丢失。</p>')
r('<div class="row"><button id="leaveStay" class="primary">Stay</button><button id="leaveGo">Leave</button></div>',
  '<div class="row"><button id="leaveStay" class="primary">留下</button><button id="leaveGo">离开</button></div>')
r("$('leaveTxt').textContent=`Your game against ${c.name||opp||'the AI'} will be lost.`;",
  "$('leaveTxt').textContent=`你与${c.name||opp||'电脑'}的这盘棋将会丢失。`;")
r('<h2 id="youTtl">You at the board</h2>', '<h2 id="youTtl">棋盘前的你</h2>')
r('<label class="fld" for="youName">Your name</label>', '<label class="fld" for="youName">你的名字</label>')
r('placeholder="You" autocomplete="off" />', 'placeholder="你" autocomplete="off" />')
r('<p style="margin-top:12px" class="fld">Your picture</p>', '<p style="margin-top:12px" class="fld">你的头像</p>')
r('<div class="pics" id="youPics" role="radiogroup" aria-label="Your picture"></div>',
  '<div class="pics" id="youPics" role="radiogroup" aria-label="你的头像"></div>')
r('<button type="button" class="youup" id="youUpload">&#8679; Upload your own picture</button></div>',
  '<button type="button" class="youup" id="youUpload">&#8679; 上传你自己的图片</button></div>')
r("""const ME_TXT={lion:'Lion dance',cat:'Cat',farmer:'Farmer',winter:'Winter coat',
  artist:'Artist',auntie:'Dancing auntie',panda:'Panda hoodie',
  birdman:'Bird walker',cook:'Pancake cook',dog:'Dog',
  own:'Your own picture',
  upload:'&#8679; Upload your own picture',reupload:'&#8679; Upload a different picture',
  bad:'That file could not be read as a picture.',
  full:'That picture could not be kept in this browser. Try a smaller one.',
  tile:'Change your name and picture'};""",
  """const ME_TXT={lion:'舞狮',cat:'猫',farmer:'农民',winter:'冬装',
  artist:'画家',auntie:'跳舞的阿姨',panda:'熊猫卫衣',
  birdman:'遛鸟大爷',cook:'煎饼师傅',dog:'狗',
  own:'你自己的图片',
  upload:'&#8679; 上传你自己的图片',reupload:'&#8679; 换一张图片',
  bad:'这个文件无法作为图片读取。',
  full:'这张图片无法保存在这个浏览器里，请换一张小一点的。',
  tile:'修改你的名字和头像'};""")
r('<div class="row"><button id="youCancel">Cancel</button><button id="youSave" class="primary">Save</button></div>',
  '<div class="row"><button id="youCancel">取消</button><button id="youSave" class="primary">保存</button></div>')
r("const myName=()=>(me.name||'').trim()||'You';", "const myName=()=>(me.name||'').trim()||'你';")
r('<button class="cmpx" id="helpClose" aria-label="Close">&#10005;</button>',
  '<button class="cmpx" id="helpClose" aria-label="关闭">&#10005;</button>')
r('<button class="cmpx" id="cmpClose" aria-label="Close">&#10005;</button>',
  '<button class="cmpx" id="cmpClose" aria-label="关闭">&#10005;</button>')
r('<button class="rosterx" id="rosterClose" aria-label="Close">&#10005;</button>',
  '<button class="rosterx" id="rosterClose" aria-label="关闭">&#10005;</button>')

# the help dialog, whole: from its title to its last line
HELP_START = '<h2 id="helpTtl">How this works</h2>'
HELP_END = '<p style="color:var(--muted);font-size:13px">Keys: M sound on or off · ? this help · Esc close.</p>'
HELP_ZH = """<h2 id="helpTtl">使用说明</h2>
  <h3>下棋</h3>
  <p>点击你的一个棋子：它能走到的每个位置上都会出现一个圆点。点击圆点即可走子。
     “悔棋”撤回你的上一步；“认输”结束这盘棋。在“电脑 对 电脑”模式中，选好两位棋手后按“开始对局”；
     用方向键可以逐步查看对局。</p>
  <table aria-label="棋子">
    <tr><td class="pc">帥 將</td><td><b>帅 / 将</b>：每次走一步，不能离开九宫（画有斜线交叉的方框）。</td></tr>
    <tr><td class="pc">仕 士</td><td><b>仕 / 士</b>：在九宫内斜走一步。</td></tr>
    <tr><td class="pc">相 象</td><td><b>相 / 象</b>：斜走两步，不能过河。</td></tr>
    <tr><td class="pc">傌 馬</td><td><b>马</b>：先直走一步再斜走一步；紧挨着它的棋子会绊住马腿。</td></tr>
    <tr><td class="pc">俥 車</td><td><b>车</b>：沿直线走，距离不限。</td></tr>
    <tr><td class="pc">炮 砲</td><td><b>炮</b>：走法和车一样，但吃子时必须正好隔着一个棋子。</td></tr>
    <tr><td class="pc">兵 卒</td><td><b>兵 / 卒</b>：每次向前一步；过河以后也可以横走。</td></tr>
  </table>
  <h3>谁占优</h3>
  <p>棋盘旁边的竖条和上方的那行字，是皮卡鱼对局面的判断：红方占优时，红色从底部向上填充。
     优势的大小用兵来计算：“+1.1”表示大约相当于一个兵。右侧的曲线显示每一步之后的优势；点击曲线可以跳到那一刻。</p>
  <h3>着法上的标记</h3>
  <div class="keyrow" id="helpKey"></div>
  <p style="margin-top:6px">皮卡鱼会把每一步和它能找到的最佳着法相比较。把鼠标停在棋盘上的标记上，或点一下标记，就能看到评语。</p>
  <h3>棋力</h3>
  <p>五个方块和一个词（入门、稳健、敏锐、强手、大师）表示一位棋手有多强。等级分是它在本项目联赛中的分数，
     联赛中随机棋手固定为 1500。“~1829”表示演示中给它的思考时间比联赛少，所以在这里大约就是这个水平；
     “2485+”表示演示中它比联赛中更强，所以至少有这么强。“未评级”表示它从未在联赛中下过棋。</p>
  <h3>搜索实验</h3>
  <p>“搜索实验”下的五位棋手都使用同一个网络，也就是从人类对局中学会下棋的那个网络，并在它上面加上搜索。
     书生使用完整的搜索；其余每一位都被拿掉了一部分：只看网络的首选（犟人）、不判断谁占优（梦想家）、
     随机判断（赌徒），或者没有好棋的候选列表（游荡者）。依次和他们下棋，就能看出搜索需要哪些东西才能发挥作用。</p>
  <h3>变化走法</h3>
  <p>关闭时，每位棋手总是走自己的首选着法，所以同样的对阵总会下出同样的一盘棋。打开后，网络棋手会按照对各个着法的
     偏好程度随机选择，极小化极大搜索遇到评分完全相同的着法时随机取舍，因此每盘棋都不一样。这样网络棋手可能会下得稍弱一些。</p>
  <p style="color:var(--muted);font-size:13px">快捷键：M 开关声音 · ? 打开本说明 · Esc 关闭。</p>"""

r('<p class="ptitle" id="cmpTitle">SAME POSITION, DIFFERENT ANSWERS</p>',
  '<p class="ptitle" id="cmpTitle">同一个局面，不同的回答</p>')
r('<h2 class="rtitle" id="rosterTitle">Choose Red</h2>', '<h2 class="rtitle" id="rosterTitle">选择红方</h2>')

# ───────── scale words, score readouts ─────────
r("const soldierWord=cp=>soldiersOf(cp)==='1.0'?'soldier':'soldiers';",
  "const soldierWord=cp=>'个兵';")
r("""  if(mate) return 'The engine sees a forced mate from here.';
  if(!cp) return 'The engine rates the position dead level.';
  return `Engine score ${cp>0?'+':'−'}${Math.abs(cp)} centipawns, counted from `
    + `Red's side — worth about ${soldiersOf(cp)} ${soldierWord(cp)}.`;""",
  """  if(mate) return '引擎在这里看到了一步不可避免的杀棋。';
  if(!cp) return '引擎认为局面完全均势。';
  return `引擎评分 ${cp>0?'+':'−'}${Math.abs(cp)} 厘兵（从红方角度计算），`
    + `大约相当于 ${soldiersOf(cp)} ${soldierWord(cp)}。`;""")
# aheadOf keeps its English words, which other code compares against; only
# the sentence built from them is translated
r("""  if(!a.side) return 'The game is level';
  return a.word==='has a forced mate'?`${a.side} has a forced mate`:`${a.side} is ${a.word}`;""",
  """  if(!a.side) return '局面均势';
  const s=a.side==='Red'?'红方':'黑方';
  return s+({'has a forced mate':'有杀棋','a little better':'稍优','winning':'占优','decisive':'胜势已定'}[a.word]||a.word);""")
r("""    aheadLine(cp,f.mate)+(f.mate?'':`, about ${soldiersOf(cp)} ${soldierWord(cp)} `
      +`${cp>0?'to Red':cp<0?'to Black':'either way'}`)); }""",
  """    aheadLine(cp,f.mate)+(f.mate?'':`，${cp>0?'红方领先':cp<0?'黑方领先':'双方相差'}约 ${soldiersOf(cp)} ${soldierWord(cp)}`)); }""")
r("cx.fillText(game?'WAITING FOR THE FIRST MOVE':'ONCE A GAME IS RUNNING',W/2,mid+4);",
  "cx.fillText(game?'等待第一步':'对局开始后显示',W/2,mid+4);")
r("cx.fillText('STARTING POSITION',W/2,mid+4);", "cx.fillText('初始局面',W/2,mid+4);")
r("cx.fillText('SWING',Math.min(x+5,W-48),H-14);", "cx.fillText('转折',Math.min(x+5,W-48),H-14);")
r("""  const verdict=Math.abs(cp)>=25000?(cp>0?'Red mates':'Black mates')
    :cp>0?`Red +${cp}`:cp<0?`Black +${-cp}`:'level';""",
  """  const verdict=Math.abs(cp)>=25000?(cp>0?'红方杀棋':'黑方杀棋')
    :cp>0?`红方 +${cp}`:cp<0?`黑方 +${-cp}`:'均势';""")
r("if(f.capture) bits.push('capture');", "if(f.capture) bits.push('吃子');")
r("if(f.check) bits.push('check');", "if(f.check) bits.push('将军');")
r("tip.innerHTML=`<b>MOVE ${hoverIdx}</b>${bits.join(' · ')}`;", "tip.innerHTML=`<b>第 ${hoverIdx} 步</b>${bits.join(' · ')}`;")
r("if(frame.check && announce){ flashToast('CHECK!'); soundCheck(); }",
  "if(frame.check && announce){ flashToast('将军！'); soundCheck(); }")

# ───────── game over ─────────
r("""  ban.textContent=winner==='draw' ? 'DRAW'
    : humanMode ? (mine?'YOU WIN':'YOU LOSE')
    : (winner==='red'?'RED WINS':'BLACK WINS');""",
  """  ban.textContent=winner==='draw' ? '和棋'
    : humanMode ? (mine?'你赢了':'你输了')
    : (winner==='red'?'红方胜':'黑方胜');""")
r("""    checkmate:'by checkmate',
    stalemate:'by stalemate — no legal move left',
    resigned:'you resigned',
    'move limit':`drawn at the ${game.plies}-move limit`,""",
  """    checkmate:'将死',
    stalemate:'困毙：已无合法着法',
    resigned:'你认输了',
    'move limit':`达到 ${game.plies} 步上限，判和`,""")
r("+ `<span>${ch.name?ch.name+' · ':''}${ch.persona?ch.persona+' · ':''}${name}</span>`",
  "+ `<span>${ch.name?ch.name+' · ':''}${ch.persona?ch.persona+' · ':''}${AG(name)}</span>`")
r("""  $('goStats').innerHTML=`${game.plies} moves`
    + (lastDurationS?` · played in ${lastDurationS}s`:'')
    + (sw?`<br>biggest swing at move ${sw.at} — worth about `
        +`${soldiersOf(sw.delta)} ${soldierWord(sw.delta)}`:'');""",
  """  $('goStats').innerHTML=`共 ${game.plies} 步`
    + (lastDurationS?` · 用时 ${lastDurationS} 秒`:'')
    + (sw?`<br>最大转折在第 ${sw.at} 步，约 `
        +`${soldiersOf(sw.delta)} ${soldierWord(sw.delta)}`:'');""")

# ───────── pieces and the move list ─────────
r("""const PIECE_EN={'帥':'General','將':'General','仕':'Advisor','士':'Advisor',
  '相':'Elephant','象':'Elephant','傌':'Horse','馬':'Horse','俥':'Chariot','車':'Chariot',
  '炮':'Cannon','砲':'Cannon','兵':'Soldier','卒':'Soldier'};""",
  """const PIECE_EN={'帥':'帅','將':'将','仕':'仕','士':'士',
  '相':'相','象':'象','傌':'马','馬':'马','俥':'车','車':'车',
  '炮':'炮','砲':'炮','兵':'兵','卒':'卒'};
/* the agent id the thesis uses, said in Chinese where the server gives one */
const AG=n=>(agentChars[n]&&agentChars[n].label)||n;""")
r("el.title=`${p.red?'Red':'Black'} ${PIECE_EN[p.t]||''} (${p.t})`;",
  "el.title=`${p.red?'红方':'黑方'} ${PIECE_EN[p.t]||''}（${p.t}）`;")
r("""  if(pc) b.title=`${isRed?'Red':'Black'} ${PIECE_EN[pc.t]||''}, `
    +`${FILES[f.move.fc]}${f.move.fr} to ${FILES[f.move.tc]}${f.move.tr}`
    +(f.capture?', capturing':'')+(f.over?', mate':f.check?', check':'');""",
  """  if(pc) b.title=`${isRed?'红方':'黑方'}，${notate(f.move,f)}`
    +(f.capture?'，吃子':'')+(f.over?'，将死':f.check?'，将军':'');""")

# Chinese notation (炮二平五) in place of the letter coordinates (H2-E2). Red
# counts files 一 to 九 from its own right, Black １ to ９ from its own right;
# 进 forward, 退 back, 平 sideways; a horse, elephant or advisor names the file
# it lands on, the others the number of steps. Two of a kind on one file are
# 前 and 后. The server does the same for Compare (webapp_zh/server.py), so
# both halves of the page write a move the same way.
r("""function notate(m,f){
  return FILES[m.fc]+m.fr+(f.capture?'x':'-')+FILES[m.tc]+m.tr
    +(f.over?'#':f.check?'+':'');
}""",
  """const ZH_SIMPLE={'帥':'帅','將':'将','仕':'仕','士':'士','相':'相','象':'象','傌':'马','馬':'马',
  '俥':'车','車':'车','炮':'炮','砲':'炮','兵':'兵','卒':'卒'};
function zhMove(pieces,m){
  const p=pieces.find(q=>q.r===m.fr&&q.c===m.fc); if(!p) return '';
  const red=p.red, num=red?'一二三四五六七八九':'１２３４５６７８９';
  const file=c=>red?num[8-c]:num[c];
  const name=ZH_SIMPLE[p.t]||p.t;
  const fwd=red?m.tr-m.fr:m.fr-m.tr;
  const twins=pieces.filter(q=>q.t===p.t&&q.c===m.fc).sort((a,b)=>red?b.r-a.r:a.r-b.r);
  const i=twins.indexOf(p);
  const head=twins.length===2?['前','后'][i]+name
    :twins.length===3?['前','中','后'][i]+name
    :twins.length>3?num[i]+name
    :name+file(m.fc);
  if(!fwd) return head+'平'+file(m.tc);
  return head+(fwd>0?'进':'退')+('马相象仕士'.includes(name)?file(m.tc):num[Math.abs(fwd)-1]);
}
function notate(m,f){
  const k=game&&game.frames?game.frames.indexOf(f):-1;
  return k>0?zhMove(game.frames[k-1].pieces,m):'';
}""")
r("b.textContent=(pc?pc.t+' ':'')+notate(f.move,f);", "b.textContent=notate(f.move,f);")
r("const o=document.createElement('option');o.value=a;o.textContent=a;",
  "const o=document.createElement('option');o.value=a;o.textContent=((d.characters||{})[a]||{}).label||a;")
r("e.className='f'; e.textContent=FILES[c];", "e.className='f'; e.textContent='九八七六五四三二一'[c];")
r("""function engineLine(r){
  return r && r.best ? `${sq(r.best[0],r.best[1])}-${sq(r.best[2],r.best[3])}` : null;
}""",
  """function engineLine(r,k){
  const before=game&&game.frames[k-1];
  return r && r.best && before
    ? zhMove(before.pieces,{fr:r.best[0],fc:r.best[1],tr:r.best[2],tc:r.best[3]}) : null;
}""")
r("const line=engineLine(r);", "const line=engineLine(r,k);")

# ───────── grades and the review ─────────
r("""  brilliant:{tag:'!!',word:'BRILLIANT',say:'Brilliant: gives material away and it works',ink:'#3fd0d0'},
  best:     {tag:'!', word:'BEST',     say:'Best: the move the engine would play',ink:'#5fd07a'},
  good:     {tag:'\\u2713',word:'GOOD',  say:'Good: close to the best move',ink:'#a6cf6f'},
  inaccuracy:{tag:'?!',word:'INACCURACY',say:'Inaccuracy: playable, but gives a little away',ink:'#e8c25a'},
  mistake:  {tag:'?', word:'MISTAKE',  say:'Mistake: gives a clear amount away',ink:'#f0a55a'},
  blunder:  {tag:'??',word:'BLUNDER',  say:'Blunder: throws the position away',ink:'#ff7a6e'},""",
  """  brilliant:{tag:'!!',word:'妙着',say:'妙着：弃子而且成功了',ink:'#3fd0d0'},
  best:     {tag:'!', word:'最佳',     say:'最佳：引擎自己也会走这一步',ink:'#5fd07a'},
  good:     {tag:'\\u2713',word:'好棋',  say:'好棋：接近最佳着法',ink:'#a6cf6f'},
  inaccuracy:{tag:'?!',word:'欠佳',say:'欠佳：能走，但让出了一点优势',ink:'#e8c25a'},
  mistake:  {tag:'?', word:'失误',  say:'失误：明显让出了优势',ink:'#f0a55a'},
  blunder:  {tag:'??',word:'败着',  say:'败着：把局面葬送了',ink:'#ff7a6e'},""")
r("""  const side=((k%2)===1)?'Red':'Black';
  const other=((k%2)===1)?'Black':'Red';""",
  """  const side=((k%2)===1)?'红方':'黑方';
  const other=((k%2)===1)?'黑方':'红方';""", 2)
r("facts.push(`the piece it moved can be taken for nothing — no one covers that square`);",
  "facts.push(`刚走的这个棋子可以被白吃，那个位置没有任何保护`);")
r("if(r.check) facts.push(`it puts the General in check`);", "if(r.check) facts.push(`它将了对方的军`);")
r("facts.push(`it cuts ${other} from ${r.oppMovesBefore} replies to ${r.oppMovesAfter}`);",
  "facts.push(`它把${other}的应着从 ${r.oppMovesBefore} 种减少到 ${r.oppMovesAfter} 种`);")
r("facts.push(`it frees ${other}, from ${r.oppMovesBefore} replies to ${r.oppMovesAfter}`);",
  "facts.push(`它放开了${other}，应着从 ${r.oppMovesBefore} 种增加到 ${r.oppMovesAfter} 种`);")
r("""      ? `${other}'s General is left without a square to step to`
      : `${other}'s General loses ${gen===1?'a square':gen+' squares'}`);""",
  """      ? `${other}的将帅已经无处可走`
      : `${other}的将帅少了 ${gen} 个可走的位置`);""")
r("if(mine>=8) facts.push(`it ties ${side} down, from ${r.myMovesBefore} moves to ${r.myMovesAfter}`);",
  "if(mine>=8) facts.push(`它让${side}自己受了束缚，着法从 ${r.myMovesBefore} 种减少到 ${r.myMovesAfter} 种`);")
r("else if(mine<=-6) facts.push(`it opens ${side}'s own game up, ${r.myMovesBefore} moves to ${r.myMovesAfter}`);",
  "else if(mine<=-6) facts.push(`它打开了${side}自己的局面，着法从 ${r.myMovesBefore} 种增加到 ${r.myMovesAfter} 种`);")
r("""      ? 'The engine would have played it too.'
      : line
        ? (g.key==='best'||g.key==='brilliant'
            ? `The engine's own pick was ${line}, worth the same.`
            : `The engine wanted ${line}.`)""",
  """      ? '引擎也会走这一步。'
      : line
        ? (g.key==='best'||g.key==='brilliant'
            ? `引擎自己的选择是 ${line}，价值相同。`
            : `引擎想走 ${line}。`)""")
r("""      brilliant:'Gives material away and the position holds:',
      best:'Nothing better was on the board:',
      good:'Sound:',
      inaccuracy:'Playable, but loose:',
      mistake:'This goes wrong because',
      blunder:'This goes badly wrong because',""",
  """      brilliant:'弃了子，局面依然站得住：',
      best:'棋盘上没有更好的走法：',
      good:'稳健：',
      inaccuracy:'能走，但有些松散：',
      mistake:'这一步走错了，因为',
      blunder:'这一步错得很严重，因为',""")
r("? `${lead} ${facts.slice(0,2).join(' — and ')}.`",
  "? `${lead}${facts.slice(0,2).join('；而且')}。`")
r("""          best:'Nothing better was on the board.',
          brilliant:'The position holds even so.',
          good:'It keeps everything where it should be.',
          inaccuracy:'It gives up a little of the initiative.',
          mistake:'It gives up the initiative.',
          blunder:'It gives up the initiative entirely.',""",
  """          best:'棋盘上没有更好的走法。',
          brilliant:'即便如此，局面依然站得住。',
          good:'一切都保持在应有的位置。',
          inaccuracy:'它让出了一点主动权。',
          mistake:'它让出了主动权。',
          blunder:'它完全让出了主动权。',""")
r("const over=g.decided?' The game was decided before this move.':'';",
  "const over=g.decided?' 在这一步之前，胜负已经决定了。':'';")
r("return `Gives up ${g.sacrificed} points of material and the lead holds anyway. ${standing}`;",
  "return `弃掉 ${g.sacrificed} 分的子力，优势依然保持。${standing}`;")
r("return `Nothing on the board was better — the engine's score did not move. ${standing}`;",
  "return `棋盘上没有更好的走法，引擎的评分没有变化。${standing}`;")
r("return `Sound. It costs about ${cp} soldiers against the engine's choice. ${standing}`;",
  "return `稳健。和引擎的选择相比，损失约 ${cp} 个兵。${standing}`;")
r("return `Playable, but it hands over about ${cp} soldiers. ${standing}`;",
  "return `能走，但送出了约 ${cp} 个兵的优势。${standing}`;")
r("return `This costs about ${cp} soldiers. ${standing}`;",
  "return `这一步损失约 ${cp} 个兵。${standing}`;")
r("return `This hands ${other} about ${cp} soldiers. ${standing}`;",
  "return `这一步送给${other}约 ${cp} 个兵的优势。${standing}`;")
r("const standing=aheadLine(g.afterCp,g.afterMate)+'.';", "const standing=aheadLine(g.afterCp,g.afterMate)+'。';")
r("reviewing=true; $('reviewLine').textContent='Reading the game back through the engine…';",
  "reviewing=true; $('reviewLine').textContent='引擎正在复盘这盘棋…';")
r("""        ? 'Review failed: '+d.error
        : 'No engine on this machine — the verdicts stay as they are.';""",
  """        ? '复盘失败：'+d.error
        : '这台机器上没有引擎，评语保持不变。';""")
r("}catch(e){ $('reviewLine').textContent='Review failed: '+e; }",
  "}catch(e){ $('reviewLine').textContent='复盘失败：'+e; }")
r("""const row=side=>`<span class="rvwho ${side}" title="${label(side)}"><b>${side.toUpperCase()}</b>${label(side)}</span>`""",
  """const row=side=>`<span class="rvwho ${side}" title="${label(side)}"><b>${side==='red'?'红方':'黑方'}</b>${label(side)}</span>`""")
r("return `<span class=\"rvttl\">ENGINE REVIEW · depth ${review.depth}</span>`",
  "return `<span class=\"rvttl\">引擎复盘 · 深度 ${review.depth}</span>`")
r("const who=`<span class=\"nwho\">${by}${(k%2)===1?'Red':'Black'}, ${pc?pc.t+' ':''}${notate(fr.move,fr)}</span>`;",
  "const who=`<span class=\"nwho\">${by}${(k%2)===1?'红方':'黑方'}，${notate(fr.move,fr)}</span>`;")

# ───────── compare ─────────
r("""`<button type="button" class="cmppre" data-pre="${k}">${k}</button>`).join('');""",
  """`<button type="button" class="cmppre" data-pre="${k}">${({'Learning methods':'学习方法','Search experiments':'搜索实验'})[k]||k}</button>`).join('');""")
r("""  $('comparePick').innerHTML=`<div class="cmppres"><span>Ask:</span>${presets}</div>`
    +`<div class="cmpcks">${boxes}</div>`
    +`<button type="button" class="playbtn cmpgo" id="cmpGo">Compare this position</button>`;""",
  """  $('comparePick').innerHTML=`<div class="cmppres"><span>询问：</span>${presets}</div>`
    +`<div class="cmpcks">${boxes}</div>`
    +`<button type="button" class="playbtn cmpgo" id="cmpGo">比较这个局面</button>`;""")
r("""  body.innerHTML=`<p class="cmphead">${d.agents.length} players · `
    +`${d.distinct} different move${d.distinct===1?'':'s'} · `
    +`${redToMove?'Red':'Black'} to move · move ${idx}</p>`
    +`<p class="cmphead">The score is Pikafish's reading after each move: `
    +`"Red +1.0" means Red is about one soldier better.</p>`;""",
  """  body.innerHTML=`<p class="cmphead">${d.agents.length} 位棋手 · `
    +`${d.distinct} 种不同的着法 · `
    +`${redToMove?'红方':'黑方'}走 · 第 ${idx} 步</p>`
    +`<p class="cmphead">分数是皮卡鱼在每步之后的判断：`
    +`“红方 +1.0”表示红方大约多一个兵。</p>`;""")
r("""    const cpOf=v=>Math.abs(v)>=25000?(v>0?'Red mates':'Black mates')
      :!v?'level':`${v>0?'Red':'Black'} +${soldiersOf(v)}`;""",
  """    const cpOf=v=>Math.abs(v)>=25000?(v>0?'红方杀棋':'黑方杀棋')
      :!v?'均势':`${v>0?'红方':'黑方'} +${soldiersOf(v)}`;""")
r("""    if(!op) note=a.agent==='Random'?'picks a legal move at random'
      :a.agent==='Pikafish MAX'?'the engine, no network of ours'
      :'no network: looks ahead by search alone';
    else if(!SEARCH_AGENTS(a.agent)) note=`plays its network's first choice (${pct(op.top[0])} sure)`;
    else if(a.followedInstinct) note=`its network's first choice (${pct(op.top[0])}); search kept it`;
    else note=`its network preferred ${op.top[0].notation} (${pct(op.top[0])}); after searching it chose differently`;""",
  """    if(!op) note=a.agent==='Random'?'随机选一个合法着法'
      :a.agent==='Pikafish MAX'?'外部引擎，不是我们的网络'
      :'没有网络：只靠搜索往前看';
    else if(!SEARCH_AGENTS(a.agent)) note=`走它的网络的首选（把握 ${pct(op.top[0])}）`;
    else if(a.followedInstinct) note=`它的网络的首选（${pct(op.top[0])}）；搜索保留了它`;
    else note=`它的网络更想走 ${op.top[0].notation}（${pct(op.top[0])}）；搜索之后改了主意`;""")
r("+(t.notation===a.notation?' \\u2190 search':'')+'</span>').join('')",
  "+(t.notation===a.notation?' \\u2190 搜索':'')+'</span>').join('')")
r("+(op.top.some(t=>t.notation===a.notation)?'':`<span class=\"pick\">search: ${a.notation}, outside the top ${op.top.length}</span>`)",
  "+(op.top.some(t=>t.notation===a.notation)?'':`<span class=\"pick\">搜索：${a.notation}，不在前 ${op.top.length} 名之内</span>`)")
r("+(isBest?'<span class=\"tag\">BEST</span>':'')+'</span>'", "+(isBest?'<span class=\"tag\">最佳</span>':'')+'</span>'")
r("+`<span class=\"ag\">${a.agent}</span>`", "+`<span class=\"ag\">${AG(a.agent)}</span>`")
r("if(!game||idx<0){ say('Play a game first, then compare any position in it.'); return; }",
  "if(!game||idx<0){ say('先下一盘棋，然后就可以比较其中任何一个局面。'); return; }", 2)
r("""    '<p class="cmphead">Pick who to ask, then press Compare.</p>';""",
  """    '<p class="cmphead">选好要询问的棋手，然后按“比较”。</p>';""")
r("""if(!comparableAgents().length){ $('compareBody').innerHTML='<p class="cmphead">Tick at least one player.</p>'; return; }""",
  """if(!comparableAgents().length){ $('compareBody').innerHTML='<p class="cmphead">至少勾选一位棋手。</p>'; return; }""")
r("if(humanMode && awaitingMove){ say(aiName()+' is thinking — compare once the reply is in.'); return; }",
  "if(humanMode && awaitingMove){ say(aiName()+'正在思考，等它走完再比较。'); return; }")
r("btn.disabled=true; btn.textContent='Asking the players…';", "btn.disabled=true; btn.textContent='正在询问棋手…';")
r("""$('compareBody').innerHTML='<p class="cmphead">Asking the players… the search players take a few seconds each.</p>';""",
  """$('compareBody').innerHTML='<p class="cmphead">正在询问棋手…会搜索的棋手每位需要几秒钟。</p>';""")
r("if(d.error){ say('Compare failed: '+d.error,true); return; }", "if(d.error){ say('比较失败：'+d.error,true); return; }")
r("}catch(e){ say('Compare failed: '+e,true); }", "}catch(e){ say('比较失败：'+e,true); }")
r("finally{ btn.disabled=false; btn.textContent='Compare this position'; }",
  "finally{ btn.disabled=false; btn.textContent='比较这个局面'; }")

# ───────── characters, cards, roster ─────────
# SIGILS is keyed by the persona the server sends, which is now Chinese
r("  'Random play':         {blocks:", "  '随机走子':         {blocks:")
r("  'Classical search':    {blocks:", "  '经典搜索':    {blocks:")
r("  'Imitation learning':  {blocks:", "  '模仿学习':  {blocks:")
r("  'Self-play + search':  {blocks:", "  '自我对弈 + 搜索':  {blocks:")
r("  'Engine distillation': {blocks:", "  '引擎蒸馏': {blocks:")
r("  'Search experiment':   {blocks:", "  '搜索实验':   {blocks:")
r("  'Outside engine':      {blocks:", "  '外部引擎':      {blocks:")
# the portrait file is named after the English name, which the server sends as `slug`
r("const slug=(c.name||'').replace(/^The /,'').toLowerCase().replace(/[^a-z]/g,'');",
  "const slug=c.slug||'';")
r("""      + `<div class="who">${isRedSide?'RED':'BLACK'}</div>`
      + '<div class="persona">Nobody yet</div>'
      + '<div class="model">click to choose</div></div>';""",
  """      + `<div class="who">${isRedSide?'红方':'黑方'}</div>`
      + '<div class="persona">还没有人</div>'
      + '<div class="model">点击选择</div></div>';""")
r("""    + `<div class="who">${isRedSide?'RED':'BLACK'}</div>`
    + `<div class="persona">${isYou?myName():(c.name||c.persona||agentName)}</div>`""",
  """    + `<div class="who">${isRedSide?'红方':'黑方'}</div>`
    + `<div class="persona">${isYou?myName():(c.name||c.persona||agentName)}</div>`""")
r("+ (isYou?'<span class=\"editme\">'+PEN_SVG+' Edit name &amp; picture</span>':'')",
  "+ (isYou?'<span class=\"editme\">'+PEN_SVG+' 修改名字和头像</span>':'')")
r("+ `<div class=\"para\">${isYou?'Human player':(c.group==='experiment'?agentName:(c.persona||agentName))}</div>`",
  "+ `<div class=\"para\">${isYou?'人类棋手':(c.group==='experiment'?AG(agentName):(c.persona||AG(agentName)))}</div>`")
r("""const TIERS=[[1550,1,'LEARNING'],[1700,2,'STEADY'],[1800,3,'SHARP'],
             [2000,4,'STRONG'],[Infinity,5,'MASTER']];""",
  """const TIERS=[[1550,1,'入门'],[1700,2,'稳健'],[1800,3,'敏锐'],
             [2000,4,'强手'],[Infinity,5,'大师']];""")
r("""  return `<div class="str" title="${n?'Elo '+elo:'Elo not rated'}">`
    + `<div class="pips" role="img" aria-label="strength ${lit} of 5">${pips}</div>`
    + `<div class="strtx"><b>${label}</b><span>${n?'ELO '+elo:'ELO NOT RATED'}</span></div></div>`;""",
  """  return `<div class="str" title="${n?'等级分 '+elo:'未评级'}">`
    + `<div class="pips" role="img" aria-label="棋力 ${lit} / 5">${pips}</div>`
    + `<div class="strtx"><b>${label}</b><span>${n?'等级分 '+elo:'未评级'}</span></div></div>`;""")
r("+`<span class=\"el\">${name}${c.elo?(' · '+c.elo):''}</span>`",
  "+`<span class=\"el\">${AG(name)}${c.elo?(' · '+c.elo):''}</span>`")
r("const LEVEL_WORD={1:'Easiest',2:'Easy',3:'Tough',4:'Hard',5:'Hardest'};",
  "const LEVEL_WORD={1:'最容易',2:'容易',3:'有难度',4:'困难',5:'最难'};")
r("""const ROSTER_SUB='Eight players, from a distracted teenager to a master nobody beats, '
  +'then five players from the search experiments. Pick one to start the game.';""",
  """const ROSTER_SUB='八位棋手，从心不在焉的少年到无人能敌的大师，'
  +'再加上五位来自搜索实验的棋手。选一位开始对局。';""")
r("""  return `<span class="lvl" title="${LEVEL_WORD[n]||''}" aria-label="Difficulty `
    +`${n} of 5, ${LEVEL_WORD[n]||''}">${pips}</span>`;""",
  """  return `<span class="lvl" title="${LEVEL_WORD[n]||''}" aria-label="难度 `
    +`${n} / 5，${LEVEL_WORD[n]||''}">${pips}</span>`;""")
r("""    $('oppWhy').innerHTML='<b>Choose your opponent.</b><span class="story">'
      +'Eight of them, from a teenager who is not looking at the board to the '
      +'engine nobody beats, and five players from the search experiments. '
      +'Point at one to read who they are.</span>';""",
  """    $('oppWhy').innerHTML='<b>选择你的对手。</b><span class="story">'
      +'一共八位，从一眼都不看棋盘的少年到无人能敌的引擎，'
      +'再加上五位来自搜索实验的棋手。'
      +'把鼠标指向其中一位，就能看到他是谁。</span>';""")
r("""    ? `Approximate rating from this project's own matches. The ratings come `
      +`from separate experiments, so treat them as good to about ±100.`
    : `This agent has not been in a rated run yet, so it has no rating to `
      +`show. Its difficulty band is set from how it plays.`;""",
  """    ? `来自本项目自己对局的大致等级分。这些等级分来自不同的实验，`
      +`所以误差大约在 ±100 以内。`
    : `这位棋手还没有参加过评级对局，所以没有等级分可以显示。`
      +`它的难度档次是根据它的下法设定的。`;""")
r("openRoster('oppSel','Choose your opponent',ROSTER_SUB);", "openRoster('oppSel','选择你的对手',ROSTER_SUB);", 4)
r("""      side==='red'?'Choose Red':'Choose Black',
      'Pick the player for this side. You are watching, not playing.');""",
  """      side==='red'?'选择红方':'选择黑方',
      '为这一方选一位棋手。你只是观战，不下棋。');""")
r("if(setupLocked){ b.className='playbtn'; b.innerHTML='&#8635; NEW GAME'; b.title=''; return; }",
  "if(setupLocked){ b.className='playbtn'; b.innerHTML='&#8635; 新的一局'; b.title=''; return; }")
r("""    b.className='playbtn'; b.innerHTML='&#9654; CHOOSE AN OPPONENT';
    b.title='Pick who you are playing against'; return;""",
  """    b.className='playbtn'; b.innerHTML='&#9654; 选择对手';
    b.title='选择你要和谁下棋'; return;""")
r("if(!c.name){ b.className='playbtn'; b.innerHTML='&#9654; START GAME'; b.title=''; return; }",
  "if(!c.name){ b.className='playbtn'; b.innerHTML='&#9654; 开始对局'; b.title=''; return; }")
r("+`<span class=\"who\">&#9654; PLAY ${who.replace(/^The /,'').toUpperCase()}`",
  "+`<span class=\"who\">&#9654; 挑战${who}`")

# ───────── the status line ─────────
r("""    say(humanSide==='red'?'Click one of your pieces to start, or press Play.'
                         :'Press Play: Red moves first.'); });""",
  """    say(humanSide==='red'?'点击你的一个棋子开始，或者按“开始对局”。'
                         :'按“开始对局”：红方先走。'); });""")
r("say('That piece has no legal move right now.');", "say('这个棋子现在没有合法的走法。');")
r("say('Choose who you are playing against.');", "say('选择你要和谁下棋。');", 2)
r("say('Pick two players and press Play.');", "say('选好两位棋手，然后按“开始对局”。');")
r("game={red:humanSide==='red'?'You':aiAgent, black:humanSide==='black'?'You':aiAgent, frames:[], plies:0};",
  "game={red:humanSide==='red'?'你':aiAgent, black:humanSide==='black'?'你':aiAgent, frames:[], plies:0};")
r("say(humanSide==='black'?aiName()+' opens…':'Starting…');", "say(humanSide==='black'?aiName()+'先走…':'正在开始…');")
r("if(d.error){ say('Error: '+d.error,true); return; }", "if(d.error){ say('出错了：'+d.error,true); return; }")
r("say('No move hints from the server — restart webapp/server.py to get them.',true);",
  "say('服务器没有返回走法提示，请重启 webapp_zh/server.py。',true);")
r("say(d.gameOver?'Game over.':'Your move — click a piece, then where to move it.');",
  "say(d.gameOver?'对局结束。':'轮到你了：先点一个棋子，再点要走到的位置。');")
r("}catch(e){ say('Request failed: '+e,true); }", "}catch(e){ say('请求失败：'+e,true); }", 2)
r("say(idx===0?'Back to the opening — your move.':'Took that one back — your move.');",
  "say(idx===0?'回到开局，轮到你了。':'已悔棋，轮到你了。');")
r("say('Press Resign again to give this game up.',true);", "say('再按一次“认输”就放弃这盘棋。',true);")
r("say('You resigned.');", "say('你认输了。');")
r("else if(mine) say('That is your opponent — click one of your own pieces to begin.');",
  "else if(mine) say('那是对手的棋子，点击你自己的棋子开始。');")
r("else say('Click one of your pieces to begin.');", "else say('点击你的一个棋子开始。');")
r("say('Back to the live position — your move.');", "say('回到当前局面，轮到你了。');")
r("if(humanMode && awaitingMove){ say(aiName()+' is still thinking…'); return; }",
  "if(humanMode && awaitingMove){ say(aiName()+'还在思考…'); return; }")
r("say('That piece cannot go there — the dots show where it can.'); return; }",
  "say('这个棋子不能走到那里，圆点表示它能去的位置。'); return; }")
r("say(aiName()+' is thinking…');", "say(aiName()+'正在思考…');")
r("say(fin.gameOver?'Game over.':'Your move.');", "say(fin.gameOver?'对局结束。':'轮到你了。');")
r("}catch(err){ say('Request failed: '+err,true); humanTurn=true; setMyTurn(true); }",
  "}catch(err){ say('请求失败：'+err,true); humanTurn=true; setMyTurn(true); }")
r("return c.name||c.persona||n||'The AI'; }", "return c.name||c.persona||n||'电脑'; }")
r("$('loadTxt').textContent=`${red} vs ${black} — the players are playing the game out…`;",
  "$('loadTxt').textContent=`${AG(red)} 对 ${AG(black)}：棋手们正在下这盘棋…`;")
r("$('elapsed').textContent=((Date.now()-t0)/1000).toFixed(1)+'s  ·  MCTS/Pikafish are really searching';",
  "$('elapsed').textContent=((Date.now()-t0)/1000).toFixed(1)+' 秒  ·  蒙特卡洛树搜索和皮卡鱼正在认真搜索';")
r("if(streaming) say('live');", "if(streaming) say('对局进行中');")
r("say(`${d.plies} moves played in ${lastDurationS}s.`);", "say(`${lastDurationS} 秒内下完了 ${d.plies} 步。`);")
r("say('Error: '+JSON.parse(e.data).error,true);", "say('出错了：'+JSON.parse(e.data).error,true);")
r("say('The stream stopped unexpectedly.',true);", "say('对局数据流意外中断。',true);")
r("""  note.innerHTML='<b>The piece sprites did not load.</b>'
    + '<span>assets/pieces/pieces.svg &rarr; ' + err.message + '</span>'
    + '<span>If the server was already running before this page changed, '
    + 'restart it: stop it with Ctrl+C and run <code>python webapp/server.py</code> again.</span>';""",
  """  note.innerHTML='<b>棋子图片没有加载出来。</b>'
    + '<span>assets/pieces/pieces.svg &rarr; ' + err.message + '</span>'
    + '<span>如果服务器在这个页面修改之前就已经在运行，'
    + '请重启它：按 Ctrl+C 停止，再运行 <code>python webapp_zh/server.py</code>。</span>';""")


def build() -> int:
    with open(SRC, encoding="utf-8") as fh:
        page = fh.read()
    missing = []
    # the help dialog is replaced whole, between two markers
    a, b = page.find(HELP_START), page.find(HELP_END)
    if page.count(HELP_START) != 1 or page.count(HELP_END) != 1 or b < a:
        missing.append(("help dialog markers", 1, page.count(HELP_START)))
    else:
        page = page[:a] + HELP_ZH + page[b + len(HELP_END):]
    for old, new, n in R:
        found = page.count(old)
        if found != n:
            missing.append((old, n, found))
            continue
        page = page.replace(old, new)
    if missing:
        for old, n, found in missing:
            first = old.strip().splitlines()[0][:110]
            print(f"NOT APPLIED (expected {n}, found {found}): {first}")
        print(f"\n{len(missing)} of {len(R) + 1} translations did not match; "
              "webapp_zh/index.html was NOT written.")
        return 1
    banner = ("<!-- GENERATED by webapp_zh/build_zh.py from webapp/index.html. "
              "Do not edit: change the English page or the translation table, then rebuild. -->\n")
    # after the doctype, not before it: anything ahead of <!doctype> puts the
    # browser in quirks mode
    head, rest = page.split("\n", 1)
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(head + "\n" + banner + rest)
    print(f"wrote {os.path.relpath(OUT)}: {len(R) + 1} translations applied")
    return 0


if __name__ == "__main__":
    sys.exit(build())
