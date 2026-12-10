#!/usr/bin/env bash
# check_video.sh —— 成品的“过关检查”。
# 用法：bash check_video.sh 你的片子.mp4
# 检查什么：
#   1. 片子能不能打开，告诉你它的时长和尺寸。
#   2. 黑帧：片子里有多少全黑的帧（必须是 0）。
#   3. 响度：听起来有多响（目标大约 -16 LUFS），
#      以及最响的那一瞬间（“真峰值”，必须低于 -1 dB）。
# 需要：安装 ffmpeg 和 ffprobe（都是免费的）。
# 哪项检查不过，就去修片子——修好之前不要分享。
set -e
FILE="$1"
if [ -z "$FILE" ]; then
  echo "用法：bash check_video.sh 你的片子.mp4"
  exit 1
fi
echo "== 文件 =="
ffprobe -v error -show_entries format=duration,size \
  -show_entries stream=codec_name,width,height,r_frame_rate \
  -of default=noprint_wrappers=1 "$FILE"
echo "== 黑帧（必须是 0）=="
ffmpeg -v info -i "$FILE" -vf "blackdetect=d=0.1:pic_th=0.98:pix_th=0.10" \
  -an -f null - 2>&1 | grep -c black_start || true
echo "（如果上面这个数字是 0，说明没有黑帧，很好。）"
echo "== 响度（目标：大约 -16 LUFS，真峰值低于 -1 dB）=="
ffmpeg -i "$FILE" -vn -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json \
  -f null - 2>&1 | tail -12
