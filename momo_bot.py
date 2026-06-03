#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
墨墨背单词 - 云词本自动化收编脚本
功能：自动为云词本中未被收编的置灰词组点击"自编此单词"并提交
使用方法：
    1. 手机连接电脑，开启USB调试
    2. 手动打开墨墨背单词APP，进入【云词本】页面
    3. 运行: python momo_bot.py
    4. 脚本会自动处理当前页面所有置灰词组

如果UI结构不匹配，请先运行 momo_inspector.py 查看当前页面结构，
然后修改本脚本中的 TEXT_ADD_WORD 等常量。
"""

import uiautomator2 as u2
import time
import sys
import os
from datetime import datetime

# ==================== 配置区域 ====================
# 根据你的APP实际UI，可能需要修改以下文字识别常量
# 运行 momo_inspector.py 可以查看实际文本

TEXT_ADD_WORD = "自编此单词"       # 右侧按钮文字
TEXT_SUBMIT = "提交"               # 提交按钮文字
TEXT_CONFIRM = "确定"              # 可能的确认按钮文字
TEXT_WORD_BOOK = "云词本"          # 用于确认页面

# 墨墨背单词包名（常见值，如不正确请修改）
PACKAGE_NAME = "com.maimemo.android.momo"

# 每次操作间隔（秒），防止操作过快导致异常
OPERATION_DELAY = 1.5

# 滚动策略
SCROLL_STRATEGY = "swipe"          # "swipe" 或 "scroll"

# ==================== 日志工具 ====================
class Logger:
    def __init__(self):
        self.log_file = f"momo_bot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

    def log(self, msg, level="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        line = f"[{timestamp}] [{level}] {msg}"
        print(line)
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(line + "\n")

    def info(self, msg):
        self.log(msg, "INFO")

    def success(self, msg):
        self.log(msg, "SUCCESS")

    def warning(self, msg):
        self.log(msg, "WARNING")

    def error(self, msg):
        self.log(msg, "ERROR")

logger = Logger()

# ==================== 核心逻辑 ====================

def connect_device():
    """连接Android设备"""
    logger.info("[1/3] Checking ADB connection...")
    try:
        import subprocess
        result = subprocess.run(["adb", "devices"], capture_output=True, text=True, timeout=10)
        if "device" not in result.stdout:
            logger.error("No device found via ADB. Please check USB connection and USB debugging.")
            sys.exit(1)
    except Exception as e:
        logger.warning(f"adb devices check failed: {e}")

    logger.info("[2/3] Connecting via uiautomator2 (this may take 10-20s)...")
    logger.info("    If this hangs, please run init_uiautomator2.cmd first.")
    try:
        d = u2.connect()
        info = d.device_info
        logger.success(f"设备已连接: {info.get('model', 'Unknown')} ({info.get('serial', 'Unknown')})")
        return d
    except Exception as e:
        logger.error(f"连接设备失败: {e}")
        logger.info("请检查:")
        logger.info("  1. 手机是否通过USB连接电脑")
        logger.info("  2. 手机是否已开启'开发者选项'和'USB调试'")
        logger.info("  3. 是否已允许USB调试授权弹窗")
        logger.info("  4. 是否已运行 init_uiautomator2.cmd 安装手机守护进程")
        logger.info("")
        logger.info("解决步骤:")
        logger.info("  1. 确保手机连接并开启USB调试")
        logger.info("  2. 双击运行 init_uiautomator2.cmd")
        logger.info("  3. 等待手机上弹出安装ATX代理，点击允许")
        logger.info("  4. 然后再运行本脚本")
        sys.exit(1)

def safe_click(d, selector, timeout=3.0, desc="元素"):
    """安全点击元素，带超时和重试"""
    start = time.time()
    while time.time() - start < timeout:
        try:
            if selector.exists:
                selector.click()
                logger.success(f"点击成功: {desc}")
                return True
        except Exception as e:
            logger.warning(f"点击失败 ({desc}): {e}")
        time.sleep(0.5)
    logger.error(f"点击超时: {desc}")
    return False

def click_by_text(d, text, timeout=3.0):
    """通过文本点击元素"""
    elem = d(text=text)
    if elem.exists:
        return safe_click(d, elem, timeout, f"文本'{text}'")
    return False

def click_by_text_contains(d, text, timeout=3.0):
    """通过包含文本点击元素"""
    elem = d(textContains=text)
    if elem.exists:
        return safe_click(d, elem, timeout, f"包含文本'{text}'")
    return False

def wait_for_text(d, text, timeout=5.0):
    """等待指定文本出现"""
    start = time.time()
    while time.time() - start < timeout:
        if d(text=text).exists:
            return True
        time.sleep(0.3)
    return False

def handle_add_word_dialog(d):
    """
    处理点击'自编此单词'后弹出的页面/对话框
    可能的情况：
    1. 直接弹出表单，需要点击提交
    2. 跳转到一个新页面
    3. 直接自动提交，只需确认
    """
    time.sleep(OPERATION_DELAY + 0.5)  # 多等一点，确保页面稳定

    # 情况1: 找到"提交"按钮并点击（带重试机制，防止APP未get到点击）
    submit_elem = d(text=TEXT_SUBMIT)
    if submit_elem.exists:
        for retry in range(3):
            logger.info(f"点击'提交'按钮 (第 {retry+1} 次)...")
            try:
                submit_elem.click()
            except Exception as e:
                logger.warning(f"点击提交异常: {e}")
            # 等待APP响应，给足时间
            time.sleep(OPERATION_DELAY + 2.0)
            # 验证：如果"提交"按钮还在，说明APP没get到，重试
            if not d(text=TEXT_SUBMIT).exists:
                logger.success("提交已生效，按钮已消失")
                break
            logger.warning("提交按钮仍在，APP可能未响应，准备重试...")
            time.sleep(1.0)
        else:
            logger.warning("提交按钮点击3次仍未生效，尝试返回...")

        # 有时提交后会有确认弹窗
        if d(text=TEXT_CONFIRM).exists:
            click_by_text(d, TEXT_CONFIRM)
            time.sleep(OPERATION_DELAY)

        # 等待页面动画回到列表页
        logger.info("等待页面返回列表...")
        for _ in range(15):
            if d(textContains=TEXT_WORD_BOOK).exists or d(text=TEXT_ADD_WORD).exists or d(textContains="自编").exists:
                break
            time.sleep(0.5)
        time.sleep(OPERATION_DELAY + 0.5)
        return True

    # 情况2: 可能是"确定"按钮
    if click_by_text(d, TEXT_CONFIRM, timeout=1.0):
        logger.success("已点击确定")
        time.sleep(OPERATION_DELAY + 1.5)
        return True

    # 情况3: 检查是否已经在列表页了（可能自动提交）
    for _ in range(8):
        if d(textContains=TEXT_ADD_WORD).exists or d(textContains=TEXT_WORD_BOOK).exists:
            logger.info("似乎已自动返回列表页")
            time.sleep(OPERATION_DELAY)
            return True
        time.sleep(0.5)

    # 兜底：按返回键尝试返回列表（但先确认真的不在列表页）
    has_word_book = d(textContains=TEXT_WORD_BOOK).exists
    has_add_word = d(text=TEXT_ADD_WORD).exists or d(textContains="自编").exists
    if has_word_book or has_add_word:
        logger.info("检测到已在列表页，无需返回")
        time.sleep(OPERATION_DELAY)
        return True

    logger.warning("未找到提交按钮，尝试返回")
    d.press("back")
    time.sleep(1.5)
    return True

def find_and_process_all_buttons(d):
    """
    在当前页面查找所有'自编此单词'按钮并处理。
    核心改进：每处理完一个按钮就重新查询列表，避免页面刷新导致索引过期。
    返回处理的数量。
    """
    processed = 0
    max_attempts = 80  # 放宽上限，单屏可能有大量词组

    for attempt in range(max_attempts):
        # 每次循环都重新查询，不缓存 buttons 对象
        count = d(text=TEXT_ADD_WORD).count
        if count == 0:
            count = d(textContains="自编").count

        if count == 0:
            logger.info("当前页面未找到可处理的按钮")
            break

        # 找一个可见且可用的按钮处理（每次只处理一个，然后重新查询）
        found_and_clicked = False
        for i in range(min(count, 30)):
            try:
                # 重新获取当前按钮，避免缓存过期
                btn = d(text=TEXT_ADD_WORD)[i] if i < d(text=TEXT_ADD_WORD).count else None
                if btn is None:
                    continue

                if not btn.info.get('enabled', True):
                    continue

                # 获取按钮位置，判断是否在屏幕可见区域
                bounds = btn.info.get('bounds', {})
                if bounds:
                    screen_w, screen_h = d.window_size()
                    top = bounds.get('top', 0)
                    bottom = bounds.get('bottom', 0)
                    if bottom < 200 or top > screen_h - 200:
                        continue

                logger.info(f"点击第 {i+1}/{count} 个按钮...")
                btn.click()
                # 点击后给APP充足时间弹出提交界面
                time.sleep(OPERATION_DELAY + 1.5)

                # 处理弹窗/新页面
                handle_add_word_dialog(d)
                processed += 1
                logger.success(f"已完成第 {processed} 个词组")

                # 处理完后等待页面稳定刷新（重点：提交后页面动画需要时间）
                logger.info("等待页面刷新稳定...")
                for _ in range(8):
                    if d(textContains=TEXT_WORD_BOOK).exists or d(text=TEXT_ADD_WORD).exists or d(textContains="自编").exists:
                        break
                    time.sleep(0.5)
                time.sleep(OPERATION_DELAY)

                found_and_clicked = True
                break  # 处理完一个就跳出，重新查询整个列表

            except Exception as e:
                # 索引过期或元素消失是正常现象，跳过继续找下一个
                if "UiObjectNotFoundException" in str(e):
                    logger.warning(f"按钮[{i}]已消失（页面刷新），跳过")
                else:
                    logger.error(f"处理按钮[{i}]时出错: {e}")
                    # 只有确认不在列表页时才按返回，防止误退
                    has_word_book = d(textContains=TEXT_WORD_BOOK).exists
                    has_add_word = d(text=TEXT_ADD_WORD).exists or d(textContains="自编").exists
                    if not has_word_book and not has_add_word:
                        logger.info("尝试按返回键恢复...")
                        d.press("back")
                        time.sleep(1.5)
                continue

        if not found_and_clicked:
            # 本轮没有找到可点击的可见按钮，结束本屏处理
            break

    return processed

def scroll_page(d):
    """向上滑动加载更多内容"""
    try:
        screen_w, screen_h = d.window_size()
        # 从屏幕下方80%处滑到30%处
        start_x = screen_w // 2
        start_y = int(screen_h * 0.8)
        end_y = int(screen_h * 0.3)
        d.swipe(start_x, start_y, start_x, end_y, duration=0.5)
        logger.info("页面已向上滑动")
        time.sleep(1.5)  # 等待内容加载
        return True
    except Exception as e:
        logger.error(f"滑动失败: {e}")
        return False

def is_end_of_list(d, last_screen_text):
    """
    判断是否已到达列表底部
    通过比较滑动前后的页面文本
    """
    current_text = d.dump_hierarchy()
    if current_text == last_screen_text:
        logger.info("页面内容未变化，可能已到达底部")
        return True
    return False

def check_app_foreground(d):
    """检查墨墨背单词是否在前台，返回 (is_foreground, current_pkg)"""
    try:
        current_pkg = d.app_current().get('package', '')
        return PACKAGE_NAME in current_pkg, current_pkg
    except Exception as e:
        logger.warning(f"获取前台应用失败: {e}")
        return False, ''


def wait_for_app_recovery(d, total_processed, phase=""):
    """
    防中断等待：当APP闪退或不在云词本页面时，进入等待循环。
    每隔几秒检查一次，直到APP恢复或用户按Ctrl+C。
    """
    logger.warning("=" * 60)
    if phase == "not_running":
        logger.warning("墨墨背单词不在前台，可能已闪退或被切后台")
    elif phase == "no_buttons":
        logger.warning("当前页面没有可处理的词组")
    logger.warning("进入防中断等待模式，脚本不会终止...")
    logger.warning("请手动重新打开APP并进入云词本，脚本将自动恢复")
    logger.warning("按 Ctrl+C 可手动终止脚本")
    logger.warning("=" * 60)

    wait_cycles = 0
    notify_interval = 10  # 每10次循环提醒一次

    while True:
        time.sleep(3)
        wait_cycles += 1

        is_foreground, current_pkg = check_app_foreground(d)

        if not is_foreground:
            if wait_cycles % notify_interval == 1:
                logger.info(f"等待中... APP不在前台 (当前: {current_pkg or 'Unknown'})")
            continue

        # APP在前台，检查是否在云词本页面
        has_word_book = d(textContains=TEXT_WORD_BOOK).exists
        has_add_word = d(text=TEXT_ADD_WORD).exists or d(textContains="自编").exists

        if not has_word_book and not has_add_word:
            if wait_cycles % notify_interval == 1:
                logger.info("等待中... APP已恢复但不在云词本页面，请手动进入云词本")
            continue

        if has_add_word:
            logger.success("=" * 60)
            logger.success("检测到可处理词组，脚本自动恢复运行！")
            logger.success("=" * 60)
            return True

        # APP在前台且在云词本页面，但没有按钮
        if phase == "no_buttons":
            # 如果是无按钮触发的等待，给一点缓冲时间再判定
            if wait_cycles >= 3:
                logger.info("APP已恢复，但当前页面无待处理词组")
                return False

        if wait_cycles % notify_interval == 1:
            logger.info("等待中... APP已恢复，扫描词组中...")


def main():
    logger.info("=" * 60)
    logger.info("墨墨背单词 - 云词本自动化收编脚本启动")
    logger.info("防中断模式已启用: APP闪退后会自动等待恢复")
    logger.info("按 Ctrl+C 终止脚本")
    logger.info("=" * 60)

    # 1. 连接设备
    d = connect_device()
    time.sleep(1)

    # 2. 如果APP不在前台，自动等待，无需手动按回车
    is_foreground, current_pkg = check_app_foreground(d)
    if not is_foreground:
        logger.warning(f"当前前台应用不是墨墨背单词 ({current_pkg})")
        logger.info("请在手机上打开墨墨背单词APP并进入云词本...")
        wait_for_app_recovery(d, 0, phase="not_running")
    else:
        logger.success("墨墨背单词已在运行")
        logger.info("请确保当前页面是【云词本】，并且能看到置灰词组")
        logger.info("3秒后开始自动处理...")
        time.sleep(3)

    # 3. 主循环：处理所有词组（防中断）
    total_processed = 0
    page_scrolls = 0
    max_scrolls = 1000  # 防中断模式下放宽上限
    last_screen_text = ""
    no_progress_count = 0

    while page_scrolls < max_scrolls:
        try:
            # 每轮开始时检查APP是否在前台
            is_foreground, current_pkg = check_app_foreground(d)
            if not is_foreground:
                recovered = wait_for_app_recovery(d, total_processed, phase="not_running")
                if recovered:
                    # 重置状态，从当前页面重新开始处理
                    last_screen_text = ""
                    no_progress_count = 0
                    continue
                else:
                    # 恢复后但没有按钮，继续后续逻辑
                    pass

            logger.info(f"\n--- 第 {page_scrolls + 1} 屏处理 ---")

            # 处理当前页面所有可见按钮
            processed = find_and_process_all_buttons(d)
            total_processed += processed

            if processed == 0:
                no_progress_count += 1
            else:
                no_progress_count = 0

            logger.info(f"本屏处理: {processed} 个，总计: {total_processed} 个")

            # 如果本屏处理了按钮，重置滑动相关状态
            if processed > 0:
                last_screen_text = ""
                continue

            # 本屏无按钮，尝试滑动
            current_text = d.dump_hierarchy()

            if is_end_of_list(d, last_screen_text):
                # 到达底部且没有按钮，进入等待确认模式（防误终止）
                logger.info("已到达云词本底部，当前无待处理词组")
                logger.info("进入等待确认模式，防止APP闪退导致误终止...")
                recovered = wait_for_app_recovery(d, total_processed, phase="no_buttons")
                if recovered:
                    # 检测到新词组，重置状态继续处理
                    last_screen_text = ""
                    no_progress_count = 0
                    continue
                else:
                    # 确认无更多词组
                    logger.success("=" * 60)
                    logger.success("处理完成！未找到更多需要收编的词组")
                    logger.success(f"总共处理 {total_processed} 个词组")
                    logger.success("=" * 60)
                    break

            last_screen_text = current_text

            # 尝试滑动
            if not scroll_page(d):
                break
            page_scrolls += 1

            # 如果滑动后还是没有新内容，多给几次机会（防止网络加载慢）
            if no_progress_count >= 2:
                logger.info("连续多屏未找到可处理项，进入等待确认模式...")
                recovered = wait_for_app_recovery(d, total_processed, phase="no_buttons")
                if recovered:
                    last_screen_text = ""
                    no_progress_count = 0
                    continue
                else:
                    logger.success("=" * 60)
                    logger.success("处理完成！未找到更多需要收编的词组")
                    logger.success(f"总共处理 {total_processed} 个词组")
                    logger.success("=" * 60)
                    break

        except KeyboardInterrupt:
            raise
        except Exception as e:
            logger.error(f"主循环异常: {e}")
            logger.info("5秒后重试...")
            time.sleep(5)

    logger.info("\n脚本执行结束")
    logger.info(f"日志保存在: {logger.log_file}")

    if total_processed == 0:
        logger.warning("未处理任何词组，可能原因：")
        logger.warning("  1. 当前页面不是云词本")
        logger.warning("  2. 没有置灰未收编的词组")
        logger.warning("  3. '自编此单词'按钮文字不匹配")
        logger.warning("请运行 momo_inspector.py 检查UI结构，并修改脚本配置")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("\n用户中断执行")
        sys.exit(0)
    except Exception as e:
        logger.error(f"脚本异常退出: {e}")
        import traceback
        logger.error(traceback.format_exc())
        sys.exit(1)
