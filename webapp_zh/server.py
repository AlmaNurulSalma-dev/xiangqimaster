"""The Chinese-language demo: the same game, its own port.

    python webapp_zh/server.py            # http://127.0.0.1:8503
    set PORT=8600 & python webapp_zh/server.py

This runs the English demo's server (webapp/server.py) unchanged, in its own
process, and changes only the words:

* ``/`` serves webapp_zh/index.html, the Chinese page built by build_zh.py;
* the character cards (name, nickname, story, paradigm, "why") are Chinese;
* error messages the server sends back are Chinese.

Everything else (the agents, the engine, the review, the piece sprites and
portraits under webapp/assets/) is the English demo's own code and files, so
the two versions cannot drift apart in behaviour. Elo and level are NOT copied
here: they are read from webapp/server.py at start-up, so when the English
cards' ratings change, the Chinese cards follow on the next restart.

The English demo is not touched and can run beside this one on port 8502.
"""

from __future__ import annotations

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "webapp"))

import server as base  # noqa: E402  (webapp/server.py)

# Chinese words for each card. Keys are the agent ids, as in base._CHARACTERS.
# "label" is the agent id itself said in Chinese, shown where the English page
# prints the raw id ("Minimax d2", "IL + search, top move only").
_ZH = {
    "Random": {
        "label": "随机",
        "name": "外甥", "nick": "人字拖",
        "blurb": "一个穿人字拖的少年，一只手下棋，另一只手刷手机。他一次都没看过棋盘。",
        "persona": "随机走子",
        "why": "什么也不学。其他所有智能体都以它为基准来衡量。",
    },
    "Minimax d1": {
        "label": "极小化极大搜索，一层",
        "name": "快递员", "nick": "快手",
        "blurb": "一个送货骑手，头盔还戴着，车也没熄火。他把棋子一拍就走，看一眼就是他这一天能给的全部时间。",
        "persona": "经典搜索",
        "why": "经典的 α-β 剪枝搜索，只往前看一层。没有任何学习。",
    },
    "Minimax d2": {
        "label": "极小化极大搜索，两层",
        "name": "店主", "nick": "三思",
        "blurb": "一个系着围裙的店主，把凳子搬到了人行道上。他拿起棋子，又放回去，再拿起来，一只眼睛始终盯着自己的店。",
        "persona": "经典搜索",
        "why": "经典的 α-β 剪枝搜索，配上人工编写的评估函数，往前看两层。",
    },
    "Minimax d3": {
        "label": "极小化极大搜索，三层",
        "name": "退休老人", "nick": "凉茶",
        "blurb": "一位退休老人，带着大保温杯，哪儿也不用去。他已经五分钟没动了；茶早就凉了，他也不在乎。",
        "persona": "经典搜索",
        "why": "同样的经典搜索，往前看三层：更慢，也更难打败。",
    },
    "IL (human)": {
        "label": "模仿学习（人类棋谱）",
        "name": "抄谱人", "nick": "笔记本",
        "blurb": "一个拿着破旧笔记本的人，本子里记满了别人的棋局。他下的每一步，都是他曾经看别人下过的。",
        "persona": "模仿学习",
        "why": "用 141,356 盘人类对局训练，预测一个人会走哪一步。",
    },
    "MCTS v2": {
        "label": "蒙特卡洛树搜索，第二版",
        "name": "先知", "nick": "卧龙",
        "blurb": "每个公园都有这么一位，人人都知道他的外号。折扇合着，双眼微闭，他已经比你多想了六步。",
        "persona": "自我对弈 + 搜索",
        "why": "仿照阿尔法零的做法：在网络的引导下往前搜索。",
    },
    "Distill (Pikafish)": {
        "label": "蒸馏（皮卡鱼）",
        "name": "替身", "nick": "影子",
        "blurb": "那个天天坐在高手身后、学他一举一动的少年。他下得像那位老爷子，但还不像他自己。",
        "persona": "引擎蒸馏",
        "why": "由引擎而不是由人来教，用来检验机器老师是否更胜一筹。",
    },
    "Pikafish MAX": {
        "label": "皮卡鱼，最强",
        "name": "老爷子", "nick": "石像",
        "blurb": "那位从不说话、从不动弹、也从不输棋的老人。人们早忘了他的名字，只会指指他。",
        "persona": "外部引擎",
        "why": "不属于四种范式中的任何一种，而是一个外部引擎，作为上限放在这里。",
    },
    "IL + search": {
        "label": "模仿学习 + 搜索",
        "name": "书生", "nick": "再看一眼",
        "blurb": "他拿着抄谱人的笔记本，但每走一步之前，都会停下来把每个想法往后多读几步，然后才落子。",
        "persona": "搜索实验",
        "why": "模仿网络加上搜索。在实验中，皮卡鱼认可了它 75.5% 的着法，而只用网络时是 68.3%。",
    },
    "IL + search, top move only": {
        "label": "模仿学习 + 搜索，只看首选",
        "name": "犟人", "nick": "一根筋",
        "blurb": "他心里只有一步棋，别的都听不进去。他想得很用力，但永远只想那一步。",
        "persona": "搜索实验",
        "why": "搜索只能沿着网络的首选走。搜索带来的提升消失了：认可率 69.1%。",
    },
    "IL + search, no move list": {
        "label": "模仿学习 + 搜索，没有候选列表",
        "name": "游荡者", "nick": "门门都敲",
        "blurb": "他对每一步都一视同仁，蠢棋和好棋花一样的心思，结果哪一边都没时间想清楚。",
        "persona": "搜索实验",
        "why": "没有网络好棋列表的搜索。比完全不搜索还差：认可率 51.9%。",
    },
    "IL + search, no judgement": {
        "label": "模仿学习 + 搜索，没有局面判断",
        "name": "梦想家", "nick": "分不清",
        "blurb": "他能把棋路读得很远，却分不清走到尽头时谁占优，所以只好下他的第一直觉。",
        "persona": "搜索实验",
        "why": "关掉价值头的搜索。它只是重复网络的首选：认可率 68.4%。",
    },
    "IL + search, random judgement": {
        "label": "模仿学习 + 搜索，随机判断",
        "name": "赌徒", "nick": "抛硬币",
        "blurb": "他像书生一样往后读棋，然后抛硬币来决定谁占优。",
        "persona": "搜索实验",
        "why": "价值头返回随机数的搜索。比不搜索还差：认可率 63.1%。",
    },
}


def _slug(english_name: str) -> str:
    """The portrait file name, made from the English name exactly as the
    English page makes it: "The Stubborn One" -> "stubbornone"."""
    name = english_name[4:] if english_name.startswith("The ") else english_name
    return "".join(ch for ch in name.lower() if "a" <= ch <= "z")


def _localise_characters() -> None:
    missing = [k for k in base._CHARACTERS if k not in _ZH]
    if missing:
        # a card added to the English server without a translation: say so at
        # start-up rather than showing one English card among Chinese ones
        print(f"warning: no Chinese text for {missing}; those cards stay in English")
    for key, card in base._CHARACTERS.items():
        card["slug"] = _slug(card.get("name", ""))
        card.update(_ZH.get(key, {}))


_ERRORS = {
    "this position is already over — nothing to compare": "这个局面已经结束，没有可以比较的。",
    "humanSide must be 'red' or 'black'": "执子方必须是红方或黑方。",
    "unknown or expired session": "对局不存在或已经过期，请重新开始。",
    "it is not the human's turn": "现在还没轮到你走。",
    "not a move this action space can encode": "这一步无法被编码。",
    "illegal move": "不合法的着法。",
    "nothing to take back yet": "还没有可以悔的棋。",
    "no moves to review": "没有可以复盘的着法。",
    "no agents to compare": "没有可以比较的棋手。",
    "action must be 'start', 'move', 'reply', 'undo' or 'resign'": "未知的操作。",
    "it is not the AI's turn": "现在还没轮到电脑走。",
}


def _zh_error(msg: str) -> str:
    if msg in _ERRORS:
        return _ERRORS[msg]
    if msg.startswith("unknown agent:"):
        return "未知的棋手：" + msg.split(":", 1)[1].strip()
    if msg.startswith("bad request:"):
        return "请求有误：" + msg.split(":", 1)[1].strip()
    return msg


# ───────── Chinese notation for Compare ─────────
# The same rules as zhMove() in the page: Red counts files 一 to 九 from its
# own right, Black １ to ９; 进 / 退 / 平; horse, elephant and advisor name the
# file they land on, the rest the number of steps; two of a kind on one file
# are 前 and 后.
_SIMPLE = {"帥": "帅", "將": "将", "仕": "仕", "士": "士", "相": "相", "象": "象",
           "傌": "马", "馬": "马", "俥": "车", "車": "车", "炮": "炮", "砲": "炮",
           "兵": "兵", "卒": "卒"}
_RED_PIECES = set("帥仕相傌俥炮兵")


def zh_move(board, move) -> str:
    fr, fc, tr, tc = (int(v) for v in move)
    t = base._piece_at(board, fr, fc)
    if t is None:
        return ""
    red = t in _RED_PIECES
    num = "一二三四五六七八九" if red else "１２３４５６７８９"

    def file(c: int) -> str:
        return num[8 - c] if red else num[c]

    name = _SIMPLE.get(t, t)
    fwd = (tr - fr) if red else (fr - tr)
    rows = [r for r in range(10) if base._piece_at(board, r, fc) == t]
    rows.sort(reverse=red)                    # front first
    i = rows.index(fr)
    if len(rows) == 2:
        head = "前后"[i] + name
    elif len(rows) == 3:
        head = "前中后"[i] + name
    elif len(rows) > 3:
        head = num[i] + name
    else:
        head = name + file(fc)
    if fwd == 0:
        return head + "平" + file(tc)
    step = file(tc) if name in "马相象仕士" else num[abs(fwd) - 1]
    return head + ("进" if fwd > 0 else "退") + step


_compare_position_en = base.compare_position


def _compare_position_zh(moves, names):
    out = _compare_position_en(moves, names)
    board = base.Board()
    for mv in moves:
        board.apply_move(*mv)
    for a in out["agents"]:
        m = a["move"]
        a["notation"] = zh_move(board, (m["fr"], m["fc"], m["tr"], m["tc"]))
        for t in (a.get("opinion") or {}).get("top", []):
            t["notation"] = zh_move(board, t["move"])
    return out


base.compare_position = _compare_position_zh


class Handler(base.Handler):
    def do_GET(self) -> None:  # noqa: N802
        route = base.urlsplit(self.path).path
        if route in ("/", "/index.html"):
            try:
                with open(os.path.join(_HERE, "index.html"), "rb") as fh:
                    self._send(200, fh.read(), "text/html; charset=utf-8")
            except OSError:
                self._send(404, "没有找到 index.html：先运行 webapp_zh/build_zh.py".encode(),
                           "text/plain; charset=utf-8")
            return
        super().do_GET()

    def _json(self, obj, code: int = 200) -> None:
        if isinstance(obj, dict) and isinstance(obj.get("error"), str):
            obj = {**obj, "error": _zh_error(obj["error"])}
        super()._json(obj, code)

    def _sse(self, event: str, payload) -> None:
        if event == "fail" and isinstance(payload, dict) and isinstance(payload.get("error"), str):
            payload = {**payload, "error": _zh_error(payload["error"])}
        super()._sse(event, payload)


def main() -> None:
    _localise_characters()
    port = int(os.environ.get("PORT", "8503"))
    server = base.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"XiangqiMaster 中文演示 on http://127.0.0.1:{port}  (agents: {len(base.AGENT_NAMES)})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()


if __name__ == "__main__":
    main()
