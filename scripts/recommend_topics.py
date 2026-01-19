#!/usr/bin/env python3
"""
选题推荐助手 v2.0

核心升级：
1. 基于用户偏好的智能过滤
2. 主题深度评分
3. 乔木风格推荐输出
"""

import sys
import re
import json
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict

SCRIPT_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPT_DIR / "shared"))

from path_utils import get_content_log_path, get_recommendations_path

CONFIG_DIR = SCRIPT_DIR.parent / "config"

# ============================================================
# 加载用户偏好
# ============================================================

def load_user_preferences():
    """加载用户偏好配置"""
    pref_file = CONFIG_DIR / "user_preferences.json"

    if not pref_file.exists():
        print("⚠️  未找到用户偏好配置，使用默认设置")
        return None

    with open(pref_file, "r", encoding="utf-8") as f:
        return json.load(f)


# ============================================================
# 解析内容日志
# ============================================================

def parse_content_log(days=3):
    """
    解析 content_log.md，提取最近 N 天的文章
    """
    log_file = get_content_log_path()

    with open(log_file, "r", encoding="utf-8") as f:
        content = f.read()

    # 按日期分组
    daily_articles = []

    # 提取所有日期区块
    date_pattern = r'## (\d{4}-\d{2}-\d{2})'
    dates = re.findall(date_pattern, content)

    # 只取最近 N 天
    recent_dates = sorted(set(dates), reverse=True)[:days]

    for date in recent_dates:
        # 提取该日期的所有文章
        articles = []

        # 找到该日期的区块
        date_block_pattern = rf'## {re.escape(date)}(.*?)(?=## \d{{4}}-\d{{2}}-\d{{2}}|$)'
        date_match = re.search(date_block_pattern, content, re.DOTALL)

        if date_match:
            block = date_match.group(1)

            # 提取每篇文章
            article_pattern = r'### (.+?)\n- \*\*标题\*\*: (.+?)\n- \*\*链接\*\*: (.+?)\n- \*\*发现时间\*\*: (.+?)(?:\n- \*\*摘要\*\*: (.+?))?(?=\n\n|\n###|$)'

            for match in re.finditer(article_pattern, block, re.DOTALL):
                source = match.group(1).strip()
                title = match.group(2).strip()
                url = match.group(3).strip()
                discovered_at = match.group(4).strip()
                summary = match.group(5).strip() if match.group(5) else ""

                articles.append({
                    "source": source,
                    "title": title,
                    "url": url,
                    "discovered_at": discovered_at,
                    "summary": summary
                })

        daily_articles.append({
            "date": date,
            "articles": articles
        })

    return daily_articles


# ============================================================
# 智能过滤 - 基于用户偏好
# ============================================================

def filter_by_interests(articles, user_prefs):
    """
    根据用户偏好过滤文章

    评分规则：
    - 主要兴趣关键词匹配：+3分
    - 次要兴趣关键词匹配：+1分
    - 排除关键词匹配：-10分（直接过滤）
    """
    if not user_prefs:
        return articles

    interests = user_prefs.get("user_profile", {}).get("interests", [])
    secondary = user_prefs.get("user_profile", {}).get("secondary_interests", [])
    excluded = user_prefs.get("user_profile", {}).get("excluded_topics", [])

    # 从 content_filters 获取更详细的关键词
    ai_keywords = user_prefs.get("content_filters", {}).get("ai_keywords", [])
    exclude_keywords = user_prefs.get("content_filters", {}).get("exclude_keywords", [])

    filtered = []

    for article in articles:
        text = f"{article['title']} {article['summary']}".lower()

        # 检查排除关键词（硬过滤）
        if any(kw.lower() in text for kw in excluded):
            continue
        if any(kw.lower() in text for kw in exclude_keywords):
            continue

        # 计算兴趣匹配分数
        score = 0

        # 主要兴趣 + AI关键词
        all_primary = interests + ai_keywords
        if any(kw.lower() in text for kw in all_primary):
            score += 3

        # 次要兴趣
        if any(kw.lower() in text for kw in secondary):
            score += 1

        # 只保留得分 > 0 的文章
        if score > 0:
            article["interest_score"] = score
            filtered.append(article)

    return filtered


# ============================================================
# 深度评分
# ============================================================

def score_depth(article):
    """
    评估文章的深度潜力

    评分依据：
    - Import AI：深度政策分析 → 高分
    - Hugging Face Papers：研究论文 → 中高分
    - HN 包含 "why/philosophy/design" → 高分
    - HN 包含 "Show HN/Ask HN" → 中分
    - 标题长度（长标题通常更有深度）
    """
    source = article["source"]
    title = article["title"].lower()

    depth_score = 0

    # 来源基础分
    if source == "Import AI":
        depth_score += 5
    elif source == "Hugging Face Papers":
        depth_score += 4
    elif source == "Wait But Why":
        depth_score += 5
    elif source == "Hacker News":
        depth_score += 2

    # 标题关键词加分
    depth_keywords = [
        "why", "philosophy", "design", "architecture", "senior",
        "better", "wrong", "rethink", "fundamental", "essence"
    ]

    if any(kw in title for kw in depth_keywords):
        depth_score += 2

    # 标题长度加分（长标题通常更有深度）
    if len(title) > 50:
        depth_score += 1

    return depth_score


# ============================================================
# 主题聚类
# ============================================================

def cluster_by_theme(articles):
    """
    将文章按主题聚类

    主题定义：
    - AI模型与算法
    - AI应用与工具
    - AI政策与伦理
    - 工程哲学
    - 创业与产品
    """
    themes = {
        "AI模型与算法": {
            "keywords": ["model", "training", "inference", "transformer", "diffusion",
                        "neural", "rl", "reinforcement", "architecture", "paper"],
            "articles": []
        },
        "AI应用与工具": {
            "keywords": ["tool", "app", "coding", "assistant", "agent", "workflow",
                        "automation", "productivity"],
            "articles": []
        },
        "AI政策与伦理": {
            "keywords": ["safety", "alignment", "ethics", "policy", "regulation",
                        "agi", "superintelligence", "risk"],
            "articles": []
        },
        "AI哲学与认知": {
            "keywords": ["reasoning", "intelligence", "consciousness", "emergence",
                        "self-improving", "capability"],
            "articles": []
        },
        "工程哲学": {
            "keywords": ["design", "philosophy", "senior", "better", "simple",
                        "elegant", "taste", "architecture"],
            "articles": []
        },
        "创业与产品": {
            "keywords": ["startup", "product", "revenue", "bootstrapped", "saas",
                        "market", "growth"],
            "articles": []
        }
    }

    for article in articles:
        text = f"{article['title']} {article['summary']}".lower()

        for theme_name, theme_data in themes.items():
            if any(kw in text for kw in theme_data["keywords"]):
                theme_data["articles"].append(article)
                break  # 每篇文章只归入一个主题

    # 过滤掉没有文章的主题
    return {k: v for k, v in themes.items() if len(v["articles"]) > 0}


# ============================================================
# 生成乔木风格推荐
# ============================================================

def generate_qiaomu_recommendations(clustered_themes, user_prefs):
    """
    生成符合乔木风格的选题推荐

    每个推荐包含：
    1. 标题（吸引人的问题）
    2. 为什么推荐（热度+深度+时效性）
    3. 参考素材（带完整URL）
    4. 切入角度（开头+核心观点+类比+结尾）
    """
    recommendations = []

    max_recs = user_prefs.get("recommendation_preferences", {}).get("max_recommendations", 6) if user_prefs else 6

    for theme_name, theme_data in clustered_themes.items():
        articles = theme_data["articles"]

        if len(articles) == 0:
            continue

        # 按深度+兴趣排序
        articles_with_scores = []
        for article in articles:
            depth = score_depth(article)
            interest = article.get("interest_score", 0)
            total_score = depth + interest
            articles_with_scores.append((total_score, article))

        articles_with_scores.sort(reverse=True, key=lambda x: x[0])

        # 取得分最高的文章作为主线
        top_articles = [a[1] for a in articles_with_scores[:3]]

        # 生成推荐
        rec = generate_single_recommendation(theme_name, top_articles)
        recommendations.append(rec)

    # 按优先级排序
    recommendations.sort(reverse=True, key=lambda x: x["priority_score"])

    return recommendations[:max_recs]


def generate_single_recommendation(theme_name, articles):
    """生成单个推荐"""

    # 根据主题生成标题和角度建议
    theme_templates = {
        "AI模型与算法": {
            "title_template": "{核心技术}：{引发思考的问题}",
            "opening": "你有没有想过，{技术现象}背后的原理是什么？",
            "core_point": "{技术}的本质不是{表面}，而是{深层逻辑}",
            "analogy": "就像{生活类比}，{技术}也是通过{简化解释}来实现{目标}",
            "closing": "技术的价值不在于{表面功能}，而在于{本质能力}"
        },
        "AI应用与工具": {
            "title_template": "{工具名}能做什么？更重要的是不能做什么",
            "opening": "你有没有发现，最近{工具/现象}越来越火？",
            "core_point": "{工具}不是{替代品}，而是{增强器}",
            "analogy": "就像{生活工具类比}，好工具让人更强，坏工具让人依赖",
            "closing": "工具的意义不是代替人，而是让人成为更好的人"
        },
        "AI政策与伦理": {
            "title_template": "{现象}：我们准备好了吗？",
            "opening": "{事件}发生了，这意味着什么？",
            "core_point": "{问题}的本质不是技术问题，而是{社会/伦理}问题",
            "analogy": "就像{历史类比}，每次技术革命都伴随着{社会变革}",
            "closing": "技术只是工具，如何使用取决于我们的选择"
        },
        "AI哲学与认知": {
            "title_template": "{哲学问题}：从{技术现象}说起",
            "opening": "{技术现象}让我想到一个古老的问题：{哲学问题}",
            "core_point": "{技术}揭示了{认知/智能}的本质：{深层洞察}",
            "analogy": "就像{哲学类比}，{技术}证明了{哲学观点}",
            "closing": "技术的终极意义是帮助我们理解自己"
        },
        "工程哲学": {
            "title_template": "{工程决策}背后的智慧",
            "opening": "为什么{技术决策}这样设计？",
            "core_point": "好的设计不是{做加法}，而是{做减法/找本质}",
            "analogy": "就像{生活智慧类比}，简单往往胜过复杂",
            "closing": "工程的艺术是知道什么不该做"
        },
        "创业与产品": {
            "title_template": "{公司/产品}的{成功/失败}启示",
            "opening": "{数据/现象}，这说明了什么？",
            "core_point": "{成功}的关键不是{表面因素}，而是{深层原因}",
            "analogy": "就像{商业类比}，市场奖励{价值}，不是{噱头}",
            "closing": "真正的价值来自解决真问题，而非追逐热点"
        }
    }

    template = theme_templates.get(theme_name, theme_templates["AI模型与算法"])

    # 提取主要文章标题作为参考
    main_article = articles[0]

    # 计算优先级分数
    priority_score = sum([score_depth(a) + a.get("interest_score", 0) for a in articles])

    # 生成推荐
    return {
        "theme": theme_name,
        "title": f"{theme_name}相关选题",  # 简化标题，让Claude在使用时自己生成
        "why_recommend": f"基于{len(articles)}篇相关素材，主题热度高，有深度挖掘潜力",
        "source_articles": articles,
        "angle_template": template,
        "priority_score": priority_score,
        "priority_label": "⭐⭐⭐" if priority_score > 15 else "⭐⭐"
    }


# ============================================================
# 格式化输出
# ============================================================

def format_recommendations(recommendations):
    """
    格式化输出推荐
    """
    output = []
    output.append("# 📊 选题推荐（基于用户偏好）\n")
    output.append(f"*最近3天采集的素材，已按AI方向筛选*\n\n")

    for idx, rec in enumerate(recommendations, 1):
        output.append(f"## {idx}. {rec['theme']} {rec['priority_label']}\n")
        output.append(f"\n**为什么推荐**: {rec['why_recommend']}\n\n")

        output.append("**参考素材**:\n")
        for article in rec["source_articles"]:
            # 标题行：带链接
            output.append(f"- **[{article['source']}]** [{article['title']}]({article['url']})\n")

            # 摘要/说明行
            if article['summary']:
                output.append(f"  - 📝 {article['summary']}\n")
            else:
                # 没有摘要时，根据来源提供上下文
                if article['source'] == "Hacker News":
                    output.append(f"  - 💬 HN社区讨论，可查看评论获取深度见解\n")
                elif article['source'] == "Hugging Face Papers":
                    output.append(f"  - 📄 HuggingFace热门论文，社区投票筛选\n")
                elif article['source'] == "Import AI":
                    output.append(f"  - 🎙️ Jack Clark的AI政策与技术分析\n")
                elif article['source'] == "TLDR AI":
                    output.append(f"  - 📰 AI行业快讯，2-3分钟阅读\n")
                else:
                    output.append(f"  - 🔗 点击查看完整内容\n")

            # 兴趣匹配度
            output.append(f"  - 兴趣匹配: {'⭐' * article.get('interest_score', 0)}\n")

        output.append("\n**切入角度模板**:\n")
        template = rec["angle_template"]
        output.append(f"- 开头: {template['opening']}\n")
        output.append(f"- 核心观点: {template['core_point']}\n")
        output.append(f"- 类比: {template['analogy']}\n")
        output.append(f"- 结尾: {template['closing']}\n")

        output.append("\n---\n\n")

    return "".join(output)


# ============================================================
# 主函数
# ============================================================

def main():
    """主函数"""
    print("🔍 分析素材库...\n")

    # 1. 加载用户偏好
    user_prefs = load_user_preferences()
    if user_prefs:
        interests = user_prefs.get("user_profile", {}).get("interests", [])
        print(f"👤 用户兴趣: {', '.join(interests[:5])}...\n")

    # 2. 解析日志
    daily_articles = parse_content_log(days=3)

    all_articles = []
    for day in daily_articles:
        all_articles.extend(day["articles"])

    print(f"📚 原始素材: {len(all_articles)} 篇文章\n")

    # 3. 按兴趣过滤
    filtered_articles = filter_by_interests(all_articles, user_prefs)
    print(f"🎯 兴趣过滤后: {len(filtered_articles)} 篇文章\n")

    if len(filtered_articles) == 0:
        print("⚠️  没有匹配用户兴趣的文章，请检查偏好配置或扩大搜索范围")
        return

    # 4. 主题聚类
    clustered = cluster_by_theme(filtered_articles)
    print(f"📊 主题分布:")
    for theme, data in clustered.items():
        print(f"  - {theme}: {len(data['articles'])} 篇")
    print()

    # 5. 生成推荐
    recommendations = generate_qiaomu_recommendations(clustered, user_prefs)

    # 6. 格式化输出
    formatted = format_recommendations(recommendations)
    print(formatted)

    # 7. 保存到文件
    output_file = get_recommendations_path()
    output_file.parent.mkdir(parents=True, exist_ok=True)  # 确保目录存在
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(formatted)

    print(f"\n💾 推荐已保存到: {output_file}")


if __name__ == "__main__":
    main()
