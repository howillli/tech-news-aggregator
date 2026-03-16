# Tech News Aggregator

数码科技新闻聚合与可视化技能。自动采集、整理最新数码科技新闻，并渲染为精美的深色主题信息图片。支持双列分类视图和单列资讯流两种布局，输出移动端优化版本（1080px宽），确保手机上文字清晰可读。

## 功能特性

- **智能新闻采集**：使用 WebSearch 搜索最新数码科技新闻，覆盖中英文权威信息源
- **8大主题分类**：人工智能、智能手机、芯片半导体、通信技术、智能硬件、机器人、量子科技、航天能源
- **双布局模式**：
  - 双列分类视图：适用于科技日报/周报，展示多领域全景
  - 单列资讯流：适用于单一主题深度聚合或精选资讯
- **移动端优化**：1080px 宽度输出，手机阅读体验极佳
- **微博文案生成**：自动生成适合发微博的摘要文案

## 效果展示

### 双列分类视图

适用于科技日报/周报，展示多领域全景。

![双列分类视图](assets/image.png)

### 单列资讯流

适用于单一主题深度聚合或精选资讯流。

![单列资讯流](assets/phone_news_20260316.png)

## 安装

### 依赖

```bash
pip install Pillow
```

## 使用方法

### 布局一：双列分类视图（8大主题）

适用于科技日报/周报，展示多领域全景。

```bash
python3 scripts/render_news.py --input news_data.json --output output.png
```

**JSON 格式**：
```json
{
  "title": "科技新闻日报",
  "date": "2026-03-11",
  "categories": [
    {
      "name": "人工智能",
      "icon": "🤖",
      "color": "#6366F1",
      "items": [
        {"title": "OpenAI发布GPT-5", "summary": "新一代大模型性能提升50%"}
      ]
    }
  ]
}
```

### 布局二：单列资讯流（单主题/精选）

适用于单一主题深度聚合或精选资讯流。

```bash
python3 scripts/render_single_col.py --input news_data.json --output output.png
```

**JSON 格式**：
```json
{
  "title": "今日手机资讯",
  "date": "2026年3月13日 · 星期五",
  "accent_color": "#818CF8",
  "items": [
    {
      "tag": "重磅",
      "tag_color": "#EF4444",
      "title": "苹果首款折叠屏定名iPhone Fold",
      "summary": "搭载2nm芯片，预计2026年发布"
    }
  ]
}
```

## 8大主题分类

| 编号 | 主题 | 图标 | 关键词 |
|------|------|------|--------|
| 1 | 人工智能 | 🤖 | AI、大模型、GPT、深度学习、AIGC |
| 2 | 智能手机 | 📱 | 手机、折叠屏、iOS、Android、芯片 |
| 3 | 芯片半导体 | 🔬 | 芯片、GPU、CPU、制程、光刻 |
| 4 | 通信技术 | 📡 | 5G、6G、MWC、基站、频谱 |
| 5 | 智能硬件 | ⌚ | 穿戴、眼镜、耳机、平板、笔记本 |
| 6 | 机器人 | 🦾 | 人形机器人、具身智能、自动驾驶 |
| 7 | 量子科技 | ⚛️ | 量子计算、量子通信、量子芯片 |
| 8 | 航天能源 | 🚀 | 火箭、卫星、核能、新能源 |

## 推荐信息源

| 来源 | 域名 | 特点 |
|------|------|------|
| IT之家 | `site:ithome.com` | 国内最快科技资讯 |
| 36氪 | `site:36kr.com` | 科技商业深度报道 |
| CNMO | `site:cnmo.com` | 手机数码专业评测 |
| GSMArena | `site:gsmarena.com` | 全球手机新闻权威 |
| The Verge | `site:theverge.com` | 国际科技前沿 |
| TechCrunch | `site:techcrunch.com` | 科技创投动态 |
| AIBase | `site:news.aibase.com` | AI行业专业资讯 |

## 微博文案生成

每次生成新闻图片后，会自动输出一段微博配图文案。

**文案规范**：
- 字数：100-200 字（不含话题标签）
- 结构：开头点题 → 3-5 条核心亮点（emoji 分隔）→ 结尾引导互动
- 话题标签：末尾附 2-4 个微博话题标签

**示例**：
```
【手机日报 | 3月13日】折叠屏大战升级，涨价潮来袭！

📱 苹果首款折叠屏定名iPhone Fold，2nm芯片加持
🔥 OPPO一加3月16日起涨价，多品牌跟进
💰 存储芯片暴涨，手机均价预计上涨15%-25%
⚡ 荣耀X80 GT电池容量或创主流纪录
🔮 三星One UI 8.5 Beta开放测试

你最期待哪款新机？👇

#手机资讯# #科技新闻# #iPhone折叠屏# #手机涨价#
```

## 输出规范

- 每个主题至少1条新闻，推荐2-3条
- 标题不超过25字，摘要不超过50字
- 图片宽度1080px，自适应高度
- 深色主题配色，科技感设计风格

## 项目结构

```
tech-news-aggregator/
├── README.md                    # 项目说明文档
├── SKILL.md                     # Skill 说明文档
├── scripts/
│   ├── render_news.py           # 双列分类视图渲染器
│   └── render_single_col.py     # 单列资讯流渲染器
├── references/
│   └── api_reference.md         # API参考文档
├── assets/
│   ├── image.png                # 双列分类视图示例
│   └── phone_news_20260316.png  # 单列资讯流示例
└── tech-news-aggregator.skill   # 打包的Skill文件
```

## 自定义配色

可在脚本中修改配色方案：

```python
COLORS = {
    "bg_primary": "#0F172A",    # 主背景色
    "bg_secondary": "#1E293B",  # 次背景色
    "text_primary": "#F8FAFC",  # 主文字色
    "text_secondary": "#94A3B8",# 次文字色
    "accent": "#38BDF8",        # 强调色
}
```

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！
