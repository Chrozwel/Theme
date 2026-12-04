无极.zip 纯文本分段包 使用说明
================================

一、这是什么
  将 无极.zip（二进制）用 Base64 编码成纯文本（每 76 字符折行），
  再按约 100 万字符/段切分为 wuji.zip.b64.001、wuji.zip.b64.002 ……
  以便通过聊天/邮件等纯文本渠道分段传输；
  接收方把全部分段按编号顺序拼接、去空白、Base64 解码，
  即可还原出与原文件逐字节一致的 无极.zip（用 SHA256 校验）。

二、本目录文件
  wuji.zip.b64.001 ~ wuji.zip.b64.0NN   分段纯文本（必须按编号顺序传输、不可漏段）
  manifest.txt                         原文件信息、各段清单与 SHA256
  restore.ps1                          重组脚本（PowerShell，Windows 自带）
  restore.py                           重组脚本（Python 3）
  encode-split.ps1                     编码切分工具（想改每段大小等时使用）

三、如何重组为 无极.zip
  方法 A（PowerShell，推荐，Windows 自带）：
    把本目录（含全部分段与 restore.ps1）整体拷贝到目标机器，
    在该目录打开 PowerShell / 终端，执行：
        pwsh -NoProfile -ExecutionPolicy Bypass -File restore.ps1
    若无 pwsh，可用系统自带 Windows PowerShell：
        powershell -NoProfile -ExecutionPolicy Bypass -File restore.ps1
    完成后当前目录会生成 无极.zip，并自动与 manifest.txt 比对哈希。

  方法 B（Python 3）：
        python restore.py
    默认也在当前目录生成 无极.zip。

  手动校验：
        Get-FileHash 无极.zip -Algorithm SHA256
    与 manifest.txt 中的 SHA256 一致即为完整无误。

四、传输注意事项
  1. 严格按编号顺序传输全部分段，不可漏段、不可颠倒顺序；
     传完后按 manifest.txt 核对段数与每段字符数，是最快的完整性检查。
  2. 分段内容不能做任何“字符级”改动（删字、改字、插入非空白字符），
     否则解码会失败或 SHA256 不一致。
  3. 空白（空格、制表符、回车、换行）是安全的：解码时自动忽略，
     即使聊天工具改写/折叠了换行也不影响还原。
  4. 若某个渠道单条长度有限，可用 encode-split.ps1 换成更小的每段
     字符数重新切分，例如每段 20 万字符：
        pwsh -NoProfile -ExecutionPolicy Bypass -File encode-split.ps1 `
             -ZipPath ..\无极.zip -OutDir .\新分段 -SegmentChars 200000

五、原理（可选了解）
  Base64 把任意二进制映射为 A-Z a-z 0-9 + / = 这 64 个可见字符，
  文本体积约为原文件的 4/3（无极.zip 约 7.3 MB → 文本约 10.5 MB）；
  还原 = 顺序拼接各段 → 去空白 → Base64 解码 → 得到原始字节。
