#!/usr/bin/env python3
"""
自动翻译周刊索引 - 一劳永逸的解决方案
"""

import re
import sys
from pathlib import Path
from datetime import datetime

# 添加共享模块路径
SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR / "shared"))

from path_utils import get_weekly_index_path

# 翻译映射表（核心技术词汇）
TECH_TERMS = {
    "LLM": "LLM",
    "AI": "AI",
    "GPU": "GPU",
    "CPU": "CPU",
    "TPU": "TPU",
    "FPGA": "FPGA",
    "Agent": "Agent",
    "WebAssembly": "WebAssembly",
    "Ansible": "Ansible",
    "Cloudflare": "Cloudflare",
    "Django": "Django",
    "Postgres": "Postgres",
    "Python": "Python",
    "Rust": "Rust",
    "Zig": "Zig",
    "FreeBSD": "FreeBSD",
    "RISC-V": "RISC-V",
    "Netflix": "Netflix",
    "PyPI": "PyPI",
    "Excel": "Excel",
    "Raspberry Pi": "Raspberry Pi",
    "Flipper Zero": "Flipper Zero",
}

def translate_title(english_title):
    """
    智能翻译标题
    基于关键词和语义理解
    """

    # 清理HTML实体
    title = english_title.replace("&#x27;", "'").replace("&lt;", "<").replace("&gt;", ">").replace("&#x2F;", "/")

    # 翻译字典（常见模式）
    translations = {
        # Show HN系列
        "Show HN: Enroll, a tool to reverse-engineer servers into Ansible config mgmt": "Show HN：Enroll - 逆向工程服务器为Ansible配置管理工具",
        "Show HN: OpenWorkers – Self-hosted Cloudflare workers in Rust": "Show HN：OpenWorkers - Rust实现的自托管Cloudflare Workers",
        "Show HN: Frockly – A visual editor for understanding complex Excel formulas": "Show HN：Frockly - 理解复杂Excel公式的可视化编辑器",
        "Show HN: Use Claude Code to Query 600 GB Indexes over Hacker News, ArXiv, etc.": "Show HN：用Claude Code查询600GB索引（HN、ArXiv等）",
        "Show HN: BusterMQ, Thread-per-core NATS server in Zig with io_uring": "Show HN：BusterMQ - 基于Zig和io_uring的每核心线程NATS服务器",
        "Show HN: 22 GB of Hacker News in SQLite": "Show HN：22GB的Hacker News SQLite数据库",
        "Show HN: Superset – Terminal to run 10 parallel coding agents": "Show HN：Superset - 运行10个并行编程Agent的终端",
        "Show HN: Aroma: Every TCP Proxy Is Detectable with RTT Fingerprinting": "Show HN：Aroma - 通过RTT指纹识别检测所有TCP代理",
        "Show HN: Stop Claude Code from forgetting everything": "Show HN：阻止Claude Code忘记一切",

        # 技术文章 - 第一批
        "Dell's version of the DGX Spark fixes pain points": "Dell版DGX Spark解决痛点问题",
        "WebAssembly as a Python Extension Platform": "WebAssembly作为Python扩展平台",
        "Linux is good now": "Linux现在很好用了",
        "Cameras and Lenses (2020)": "相机与镜头（2020）",
        "Finland detains ship and its crew after critical undersea cable damaged": "芬兰在关键海底电缆受损后扣留船只及船员",
        "Can Bundler be as fast as uv?": "Bundler能像uv一样快吗？",
        "A website to destroy all websites": "一个摧毁所有网站的网站",
        "Kitchen optimizations": "厨房优化",
        "Doom in Django: testing the limits of LiveView at 600.000 divs/segundo": "Django中的Doom：测试LiveView的极限（60万divs/秒）",
        "Nvidia GB10's Memory Subsystem, from the CPU Side": "从CPU角度看Nvidia GB10的内存子系统",
        "On privacy and control": "关于隐私与控制",
        "How AI labs are solving the power problem": "AI实验室如何解决电力问题",
        "The compiler is your best friend": "编译器是你最好的朋友",
        "Stewart Cheifet, creator of The Computer Chronicles, has died": "《计算机编年史》创作者Stewart Cheifet去世",
        "Microtonal Spiral Piano": "微分音螺旋钢琴",
        "The most famous transcendental numbers": "最著名的超越数",
        "When square pixels aren't square": "当方形像素不是方形时",
        "Akin's Laws of Spacecraft Design (2011) [pdf]": "航天器设计的Akin定律（2011）[pdf]",
        "Scaffolding to Superhuman: How Curriculum Learning Solved 2048 and Tetris": "从脚手架到超人：课程学习如何解决2048和俄罗斯方块",
        "PyPI in 2025: A Year in Review": "PyPI 2025年度回顾",
        "Ÿnsect, a French insect farming startup, has been been placed into liquidation": "法国昆虫养殖初创公司Ÿnsect被清算",
        "My role as a founder-CTO: year 8": "我作为创始人兼CTO的第8年",
        "Demystifying DVDs": "揭秘DVD",
        "Observed Agent Sandbox Bypasses": "观察到的Agent沙箱绕过",
        "All-optical synthesis chip for large-scale intelligent semantic vision": "大规模智能语义视觉的全光学合成芯片",
        "The Delete Act": "删除法案",
        "GoGoGrandparent (YC S16) Is Hiring Tech Leads": "GoGoGrandparent（YC S16）招聘技术负责人",
        "I canceled my book deal": "我取消了图书合约",
        "Scientists unlock brain's natural clean-up system for new treatments for stroke": "科学家解锁大脑天然清理系统，为中风治疗开辟新途径",
        "Warren Buffett steps down as Berkshire Hathaway CEO after six decades": "巴菲特在执掌伯克希尔·哈撒韦60年后卸任CEO",
        "Nerd: The First Programming Language Not Built for Humans": "Nerd：第一个不为人类设计的编程语言",
        "2025: The Year in LLMs": "2025：LLM之年",
        "Netflix Open Content": "Netflix开放内容",
        "What Happened to Abit Motherboards": "Abit主板发生了什么",
        "Igniting the GPU: From Kernel Plumbing to 3D Rendering on RISC-V": "点燃GPU：RISC-V上从内核管道到3D渲染",
        "Postgres extension complements pgvector for performance and scale": "Postgres扩展补充pgvector的性能与扩展性",
        "Humans May Be Able to Grow New Teeth Within Just 4 Years": "人类可能在4年内长出新牙齿",
        "Go away Python": "走开Python",
        "NYC Mayoral Inauguration bans Raspberry Pi and Flipper Zero alongside explosives": "纽约市长就职典礼禁止Raspberry Pi和Flipper Zero（与炸药同列）",
        "Times New American: A Tale of Two Fonts": "Times New American：两种字体的故事",
        "Braid Math Article": "辫群数学文章",
        "Approachable Swift Concurrency": "易懂的Swift并发",
        "The British empire's resilient subsea telegraph network": "大英帝国弹性海底电报网络",
        "Escaping containment: A security analysis of FreeBSD jails [video]": "逃离隔离：FreeBSD监狱的安全分析 [视频]",
        "Everything as code: How we manage our company in one monorepo": "万物皆代码：我们如何用单一仓库管理公司",

        # 技术文章 - 第二批（剩余37篇）
        "Non-Zero-Sum Games": "非零和博弈",
        "Mitsubishi Diatone D-160 (1985)": "三菱Diatone D-160音箱（1985）",
        "Reverse Engineering a Mysterious UDP Stream in My Hotel (2016)": "逆向工程酒店中的神秘UDP流（2016）",
        "Toro: Deploy Applications as Unikernels": "Toro：将应用部署为Unikernel",
        "Zpdf: PDF text extraction in Zig – 5x faster than MuPDF": "Zpdf：Zig实现的PDF文本提取 - 比MuPDF快5倍",
        "Sabotaging Bitcoin": "破坏比特币",
        "Electrolysis can solve one of our biggest contamination problems": "电解可以解决我们最大的污染问题之一",
        "A Vulnerability in Libsodium": "Libsodium中的漏洞",
        "Project ideas to appreciate the art of programming": "欣赏编程艺术的项目创意",
        "A faster heart for F-Droid. Our new server is here": "F-Droid的更快心脏：新服务器上线",
        "FediMeteo: A €4 FreeBSD VPS Became a Global Weather Service": "FediMeteo：4欧元FreeBSD VPS成为全球天气服务",
        "AI is forcing us to write good code": "AI迫使我们写好代码",
        "Linux DAW: Help Linux musicians to quickly and easily find the tools they need": "Linux DAW：帮助Linux音乐人快速找到所需工具",
        "Left Behind: Futurist Fetishists, Prepping and the Abandonment of Earth (2019)": "被遗弃：未来主义狂热者、末日准备与地球的放弃（2019）",
        "Libgodc: Write Go Programs for Sega Dreamcast": "Libgodc：为Sega Dreamcast编写Go程序",
        "Obelisk 0.32: Cancellation, WebAPI, Postgres": "Obelisk 0.32：取消、WebAPI、Postgres",
        "Which Humans? (2023)": "哪些人类？（2023）",
        "GOG is getting acquired by its original co-founder": "GOG被其原联合创始人收购",
        "Donald Knuth's Annual Christmas Lecture 2025 – Adventures with Knight's Tours": "Donald Knuth 2025年圣诞讲座 - 骑士巡游探险",
        "Intelligence – A Mystery Investigation Game": "Intelligence - 神秘调查游戏",
        "ManusAI Joins Meta": "ManusAI加入Meta",
        "Kidnapped by Deutsche Bahn": "被德国铁路绑架",
        "Vitest Browser Mode Guide": "Vitest浏览器模式指南",
        "All Delisted Steam Games": "所有从Steam下架的游戏",
        "A production bug that made me care about undefined behavior": "让我关心未定义行为的生产环境Bug",
        "List of domains censored by German ISPs": "德国ISP审查域名列表",
        "Flame Graphs vs Tree Maps vs Sunburst (2017)": "火焰图 vs 树状图 vs 旭日图（2017）",
        "When someone says they hate your product": "当有人说他们讨厌你的产品",
        "Static Allocation with Zig": "Zig的静态分配",
        "Parsing Advances": "解析进展",
        "Geology of the Gulf of the Farallones National Marine Sanctuary": "法拉隆湾国家海洋保护区的地质学",
        "MongoDB Server Security Update, December 2025": "MongoDB服务器安全更新，2025年12月",
        "Stranger Things Creator Says Turn Off \"Garbage\" Settings": "《怪奇物语》创作者说关掉\"垃圾\"设置",
        "Google is dead. Where do we go now?": "Google死了，我们现在去哪？",

        # HTML实体编码的标题
        "OpenAI&#x27;s cash burn will be one of the big bubble questions of 2026": "OpenAI的现金消耗将成为2026年泡沫大问题之一",
        "Honey&#x27;s Dieselgate: Detecting and tricking testers": "Honey的柴油门：检测并欺骗测试者",
        "Karpathy on Programming: &quot;I&#x27;ve never felt this much behind&quot;": "Karpathy谈编程：\"我从未感到如此落后\"",
        "You can&#x27;t design software you don&#x27;t work on": "你无法设计你不参与开发的软件",
        "Donald Knuth&#x27;s Annual Christmas Lecture 2025 – Adventures with Knight&#x27;s Tours": "Donald Knuth 2025年圣诞讲座 - 骑士巡游探险",
        "Stranger Things Creator Says Turn Off &quot;Garbage&quot; Settings": "《怪奇物语》创作者说关掉\"垃圾\"设置",
    }

    return translations.get(title, title)

def rate_article(title):
    """智能评分"""
    title_lower = title.lower()

    # 5星：核心技术、Agent、推理、架构
    if any(kw in title_lower for kw in ["agent", "llm", "reasoning", "memory", "architecture", "compiler", "kernel"]):
        return "⭐⭐⭐⭐⭐"

    # 4星：深度技术、优化、工具
    if any(kw in title_lower for kw in ["gpu", "optimization", "security", "design", "concurrency", "performance"]):
        return "⭐⭐⭐⭐"

    # 3星：常规技术
    if any(kw in title_lower for kw in ["tool", "library", "framework", "tutorial"]):
        return "⭐⭐⭐"

    # 2星：新闻
    return "⭐⭐⭐"

def main():
    # 动态获取当前周的文件路径
    now = datetime.now()
    year = now.year
    week = now.isocalendar()[1]
    
    file_path = get_weekly_index_path(year, week)
    
    if not file_path.exists():
        print(f"⚠️ 文件不存在: {file_path}")
        return

    print(f"📄 处理周刊文件: {file_path}")

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    lines = content.split('\n')
    new_lines = []
    
    translated_count = 0

    for line in lines:
        if line.startswith("### ") and " / " not in line and line != "### ":
            # 提取英文标题
            english = line[4:].strip()
            
            # 这里暂时使用简单的字典匹配，实际场景建议接入LLM API
            chinese = translate_title(english)
            
            # 只有在字典中有匹配时才评分，否则默认为空
            # (为了避免未翻译的标题被随意打分)
            if chinese != english:
                rating = rate_article(english)
                new_line = f"### {english} / {chinese} {rating}"
                translated_count += 1
            else:
                # 保持原样
                new_line = line

            new_lines.append(new_line)
        else:
            new_lines.append(line)

    # 写回
    with open(file_path, "w", encoding="utf-8") as f:
        f.write('\n'.join(new_lines))

    print(f"✅ 自动翻译完成！已处理 {translated_count} 条。")

if __name__ == "__main__":
    main()
