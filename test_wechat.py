#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速测试脚本 —— 验证微信自动化是否正常工作。
只会发送一条测试消息到"依依"，不会发送完整试卷。
"""

import uiautomation as auto
import pyperclip
import time
import sys

CONTACT_NAME = "依依"
TEST_MSG = "🧪 微信自动化测试消息 —— 如果你看到这条消息说明脚本运行正常！每日试卷系统即将上线。"


def main():
    print("正在查找微信窗口...")
    wx = auto.WindowControl(Name="微信", ClassName="WeChatMainWndForPC")
    if not wx.Exists(5):
        # 尝试其他匹配
        wx = auto.WindowControl(Name="微信")
        if not wx.Exists(3):
            print("❌ 未找到微信窗口！")
            print("   请确认：")
            print("   1. 微信已打开并登录")
            print("   2. 微信窗口没有被最小化到系统托盘")
            return 1

    print("✅ 找到微信窗口，正在激活...")
    wx.SetActive()
    wx.SetFocus()
    time.sleep(1)

    # 搜索联系人
    print(f"正在搜索联系人: {CONTACT_NAME}")
    wx.SendKeys("{Ctrl}f")
    time.sleep(0.8)
    wx.SendKeys(CONTACT_NAME)
    time.sleep(1.5)
    wx.SendKeys("{Enter}")
    time.sleep(1.5)

    # 发送测试消息
    print("正在发送测试消息...")
    pyperclip.copy(TEST_MSG)
    time.sleep(0.3)
    wx.SendKeys("{Ctrl}v")
    time.sleep(0.8)
    wx.SendKeys("{Enter}")

    print("✅ 测试消息已发送！请检查微信中'依依'的聊天窗口。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
