#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把 Base64 分段文本按编号顺序拼接并解码，重组回原 zip 文件，
自动与同目录 manifest.txt 记录的 SHA256 比对。

用法（在分段文件所在目录执行）:
    python restore.py
或指定参数:
    python restore.py [分段目录] [输出zip]
"""
import base64
import glob
import hashlib
import os
import re
import sys


def main():
    seg_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    out_zip = sys.argv[2] if len(sys.argv) > 2 else "无极.zip"

    # 1) 按编号顺序收集分段文件
    pattern = os.path.join(seg_dir, "*.b64.*")
    files = [p for p in glob.glob(pattern) if re.search(r"\.b64\.\d+$", p)]
    if not files:
        sys.exit("错误: 在 %s 中未找到 *.b64.NNN 分段文件" % seg_dir)
    files.sort(key=lambda p: int(p.rsplit(".", 1)[1]))
    print("找到 %d 个分段: %s ... %s" % (len(files), os.path.basename(files[0]),
                                        os.path.basename(files[-1])))

    # 2) 按顺序拼接全文；3) 去掉所有空白后 Base64 解码
    def read(p):
        with open(p, "r", encoding="utf-8") as f:
            return f.read()

    text = "".join(read(p) for p in files)
    clean = re.sub(r"\s+", "", text)
    try:
        data = base64.b64decode(clean, validate=False)
    except Exception as e:
        sys.exit("Base64 解码失败: 分段内容可能被漏段、改字或损坏。 " + str(e))

    # 4) 写出还原的 zip
    with open(out_zip, "wb") as f:
        f.write(data)
    h = hashlib.sha256(data).hexdigest().upper()

    print()
    print("已重组: %s" % out_zip)
    print("大小:   %d 字节" % len(data))
    print("SHA256: %s" % h)

    # 5) 与 manifest.txt 自动比对
    manifest = os.path.join(seg_dir, "manifest.txt")
    expected = None
    if os.path.isfile(manifest):
        with open(manifest, "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("SHA256:"):
                    expected = line.split(":", 1)[1].strip().upper()
                    break
        if expected and expected == h:
            print("校验结果: 与 manifest.txt 记录一致，还原完整。")
        elif expected:
            print("警告: SHA256 不一致! 期望 %s 实际 %s，请检查分段是否齐全/被改动。"
                  % (expected, h))
    else:
        print("未找到 manifest.txt，请手动与源包 SHA256 比对以确认完整。")


if __name__ == "__main__":
    main()
