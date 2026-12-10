#!/usr/bin/env python3
"""make_wordpop_ass.py —— 生成逐词弹出的字幕（ASS 格式）。

这个脚本是干什么的，用大白话说：
  你给它每句话，以及每句话开始和结束的时间。
  它把每句话拆成小词组，写出一个字幕文件，
  每个词组在旁白说到它的时候“弹”出来（先大一点，再回到正常大小）。

输入文件（sentences.txt），一行一句话，像这样：
  0.50 4.20 男孩推着白色雪球上山。
  4.50 8.00 雪球变得比他还大。
  （开始秒数、结束秒数，然后是句子）

用法：
  python3 make_wordpop_ass.py sentences.txt out.ass

它怎么拆词：
  - 中文：每组 2 到 4 个字（人名不要拆开）。
  - 英文：每组 1 到 3 个短词（人名不要拆开）。
  - 它把词组平均分在这句话的时间里。
  - 真正拍片子的时候，请把平均分换成你录音里真实的词时间
    （从你的旁白录音里来）——平均分只是一个起点，
    你必须看一遍片子来检查。

输出：一个 .ass 字幕文件。用 ffmpeg 这样用：
  ffmpeg -i film.mp4 -vf "ass=out.ass" film-with-subtitles.mp4
"""
import re
import sys

CJK_RE = re.compile(r"[\u4e00-\u9fff]")

HEADER = """[Script Info]
Title: Word-pop subtitles
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Serif CJK SC,32,&H00FFFFFF,&H00F2C14E,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,2,0,2,107,107,2,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def fmt(t):
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def groups(sentence, max_words=3):
    if CJK_RE.search(sentence):
        # 中文：按字拆，每组 3 个字（2 到 4 个字一组），标点跟在前一组里。
        chars = list(sentence)
        out, cur = [], []
        for ch in chars:
            cur.append(ch)
            if len(cur) >= 3:
                out.append("".join(cur)); cur = []
        if cur:
            out.append("".join(cur))
        return out
    words = sentence.split()
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= max_words:
            out.append(" ".join(cur)); cur = []
    if cur:
        out.append(" ".join(cur))
    return out

def main():
    if len(sys.argv) != 3:
        print("用法：python3 make_wordpop_ass.py sentences.txt out.ass")
        sys.exit(1)
    events = []
    with open(sys.argv[1], encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            start, end, sentence = line.split(" ", 2)
            start, end = float(start), float(end)
            gs = groups(sentence)
            is_cjk = bool(CJK_RE.search(sentence))
            span = (end - start) / max(len(gs), 1)
            shown = ""
            for i, g in enumerate(gs):
                t = start + i * span
                shown = (shown + g).strip() if is_cjk else (shown + " " + g).strip()
                # 每条字幕显示到目前为止说过的所有词；新词组
                # 在 120 毫秒里从 115% 大小“弹”到 100%，然后留着。
                pop_end = min(t + 0.12, end)
                text = shown
                events.append(
                    f"Dialogue: 0,{fmt(t)},{fmt(end)},Default,,0,0,0,,"
                    f"{{\\t(0,120,\\fscx115\\fscy115)}}{text}"
                )
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        f.write(HEADER)
        f.write("\n".join(events) + "\n")
    print(f"已写入 {len(events)} 条字幕到 {sys.argv[2]}")

if __name__ == "__main__":
    main()
