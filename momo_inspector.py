#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
墨墨背单词 UI 诊断工具
用于查看当前页面的UI结构，帮助定位元素
使用方法：先手动打开APP进入云词本，然后运行此脚本
"""

import uiautomator2 as u2
import json
import sys
import time
from datetime import datetime

def connect_device():
    """连接设备，支持USB和WiFi"""
    print("[1/3] Checking ADB connection...")
    try:
        import subprocess
        result = subprocess.run(["adb", "devices"], capture_output=True, text=True, timeout=10)
        print(result.stdout.strip())
        if "device" not in result.stdout:
            print("❌ No device found via ADB. Please check USB connection and USB debugging.")
            sys.exit(1)
    except Exception as e:
        print(f"⚠️ adb devices check failed: {e}")

    print("[2/3] Connecting via uiautomator2 (this may take 10-20s)...")
    print("    If this hangs, please run init_uiautomator2.cmd first.")
    try:
        d = u2.connect()
        info = d.device_info
        print(f"✅ 设备已连接: {info.get('model', 'Unknown')} ({info.get('serial', 'Unknown')})")
        return d
    except Exception as e:
        print(f"❌ 连接设备失败: {e}")
        print("")
        print("请检查：")
        print("  1. 手机是否通过USB连接电脑")
        print("  2. 是否已开启USB调试")
        print("  3. 是否已允许USB调试授权弹窗")
        print("  4. 是否已运行 init_uiautomator2.cmd 安装手机守护进程")
        print("")
        print("解决步骤：")
        print("  1. 确保手机连接并开启USB调试")
        print("  2. 双击运行 init_uiautomator2.cmd")
        print("  3. 等待手机上弹出安装ATX代理，点击允许")
        print("  4. 然后再运行本脚本")
        sys.exit(1)

def dump_ui(d, save_screenshot=True):
    """获取当前页面所有UI元素并打印"""
    print("\n" + "="*60)
    print(f"📱 当前页面UI结构 - {datetime.now().strftime('%H:%M:%S')}")
    print("="*60)

    if save_screenshot:
        screenshot_path = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        d.screenshot(screenshot_path)
        print(f"📸 截图已保存: {screenshot_path}")

    # 获取页面层次结构
    hierarchy = d.dump_hierarchy()
    with open(f"ui_dump_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xml", "w", encoding="utf-8") as f:
        f.write(hierarchy)
    print(f"📄 UI结构已保存到XML文件")

    # 打印关键信息：所有可点击的文本元素
    print("\n🔍 当前页面所有文本元素:")
    print("-"*60)

    # 使用uiautomator2的查询获取所有元素
    for elem in d(clickable=True):
        text = elem.get_text()
        if text:
            info = elem.info
            print(f"文本: '{text}'")
            print(f"  包名: {info.get('packageName')}")
            print(f"  类名: {info.get('className')}")
            print(f"  可用(enabled): {info.get('enabled')}")
            print(f"  可点击(clickable): {info.get('clickable')}")
            print(f"  位置: {info.get('bounds')}")
            print("-"*40)

    # 特别查找包含"编"、"词"、"云"等关键字的元素
    print("\n🎯 包含关键词的元素:")
    keywords = ["编", "词", "云", "未收", "灰", "提交", "词本"]
    for keyword in keywords:
        elems = d(textContains=keyword)
        if elems.count > 0:
            for e in elems:
                print(f"  关键词'{keyword}' -> '{e.get_text()}' (enabled={e.info.get('enabled')}, bounds={e.info.get('bounds')})")

def main():
    d = connect_device()
    print("\n📋 请先手动打开墨墨背单词APP，进入【云词本】页面")
    print("然后按回车键开始分析当前页面UI...")
    input()

    while True:
        dump_ui(d)
        print("\n" + "="*60)
        print("操作选项:")
        print("  [Enter] - 刷新并重新分析当前页面")
        print("  q - 退出")
        print("="*60)
        choice = input("> ").strip().lower()
        if choice == 'q':
            break

if __name__ == "__main__":
    main()
