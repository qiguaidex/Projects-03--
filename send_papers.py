#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
每日微信发送试卷脚本
通过 uiautomation 控制 Windows 桌面微信，向指定联系人发送试卷内容。
配合 Windows 任务计划程序每日 9:00 自动执行。
"""

import uiautomation as auto
import pyperclip
import time
import os
import sys
import logging
from datetime import datetime

# ---------- 配置 ----------
CONTACT_NAME = "依依"                    # 微信联系人昵称（必须精确匹配）
PAPERS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "papers")
SUBJECTS = ["语文", "数学", "英语"]      # 发送顺序
TITLE = "保定市2025年四年级期末真题试卷"
WE_CHUNK_SIZE = 3500                     # 微信单条消息约4000字符上限，留余量
OP_DELAY = 0.8                           # 操作间等待秒数（根据电脑速度调整）

# ---------- 日志 ----------
LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "send.log")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger(__name__)


def find_wechat_window(timeout: float = 10.0):
    """查找微信主窗口，尝试多种可能的窗口标识"""
    candidates = [
        lambda: auto.WindowControl(Name="微信", ClassName="WeChatMainWndForPC"),
        lambda: auto.WindowControl(Name="微信"),
        lambda: auto.WindowControl(ClassName="WeChatMainWndForPC"),
    ]
    start = time.time()
    while time.time() - start < timeout:
        for fn in candidates:
            try:
                w = fn()
                if w.Exists(0.5):
                    return w
            except Exception:
                continue
        time.sleep(1)
    return None


def focus_wechat(wx):
    """将微信窗口置前并确保输入焦点正确"""
    # 如果最小化则先恢复
    try:
        if wx.GetWindowPattern().WindowVisualState == 1:  # Minimized
            wx.Restore()
    except Exception:
        pass
    wx.SetActive()
    wx.SetFocus()
    time.sleep(OP_DELAY)
    # 点击一下窗口确保焦点
    try:
        rect = wx.BoundingRectangle
        auto.Click(rect.left + rect.width() // 2, rect.top + 30)
    except Exception:
        pass
    time.sleep(OP_DELAY * 0.5)


def search_contact(name: str, wx):
    """在微信中搜索联系人并打开聊天窗口"""
    # Ctrl+F 打开搜索
    wx.SendKeys("{Ctrl}f")
    time.sleep(OP_DELAY)
    # 清除旧搜索内容
    wx.SendKeys("{Ctrl}a")
    time.sleep(0.3)
    # 输入联系人名称
    wx.SendKeys(name)
    time.sleep(OP_DELAY * 1.5)  # 等待搜索结果出现
    # Enter 进入聊天
    wx.SendKeys("{Enter}")
    time.sleep(OP_DELAY * 1.5)  # 等待聊天窗口加载


def send_message(text: str, wx):
    """通过剪贴板粘贴文本并发送"""
    pyperclip.copy(text)
    time.sleep(0.3)
    wx.SendKeys("{Ctrl}v")
    time.sleep(OP_DELAY)
    wx.SendKeys("{Enter}")
    time.sleep(OP_DELAY)


def load_paper(subject: str) -> str | None:
    """加载指定科目的试卷文本"""
    filepath = os.path.join(PAPERS_DIR, f"{subject}.txt")
    if not os.path.exists(filepath):
        log.warning("未找到试卷文件: %s", filepath)
        return None
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read().strip()
    if not content:
        log.warning("试卷文件为空: %s", filepath)
        return None
    return content


def chunk_text(text: str, size: int = WE_CHUNK_SIZE) -> list[str]:
    """将长文本按 size 拆分，尽量在换行处断开"""
    if len(text) <= size:
        return [text]
    chunks = []
    while len(text) > size:
        split_at = text.rfind("\n", 0, size)
        if split_at == -1:
            split_at = size
        chunks.append(text[:split_at].rstrip())
        text = text[split_at:].lstrip()
    if text:
        chunks.append(text)
    return chunks


def main():
    log.info("========== 开始执行每日试卷发送 ==========")
    log.info("目标联系人: %s", CONTACT_NAME)
    log.info("当前时间: %s", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    # 1. 加载所有试卷
    papers = {}
    for subj in SUBJECTS:
        content = load_paper(subj)
        if content:
            papers[subj] = content
        else:
            log.error("缺少 %s 试卷，终止发送", subj)
            return 1

    log.info("成功加载试卷: %s", "、".join(papers.keys()))

    # 2. 查找微信窗口
    wx = find_wechat_window()
    if wx is None:
        log.error("未找到微信窗口，请确认微信已登录并运行")
        return 1
    log.info("找到微信窗口")

    # 3. 激活微信并搜索联系人
    focus_wechat(wx)
    search_contact(CONTACT_NAME, wx)

    # 4. 构建并发送消息
    # 先发送标题
    title_msg = f"📋 {TITLE}\n{'─' * 24}\n📅 {datetime.now().strftime('%Y年%m月%d日')}"
    send_message(title_msg, wx)

    for i, subj in enumerate(SUBJECTS, 1):
        content = papers[subj]
        # 每个科目加标题
        full_msg = f"\n{'─' * 24}\n📝 {subj}试卷（{i}/{len(SUBJECTS)}）\n{'─' * 24}\n\n{content}"

        chunks = chunk_text(full_msg)
        log.info("发送 %s 试卷，共 %d 段", subj, len(chunks))
        for ci, chunk in enumerate(chunks, 1):
            send_message(chunk, wx)
            log.info("  %s 第 %d/%d 段已发送", subj, ci, len(chunks))

    # 5. 发送结束语
    send_message("✅ 以上为今日全部试卷，加油！", wx)
    log.info("========== 发送完成 ==========")
    return 0


if __name__ == "__main__":
    sys.exit(main())
