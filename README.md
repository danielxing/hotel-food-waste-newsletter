# 🍽️ 酒店餐饮食物浪费日报 | Hotel Food Waste Newsletter

每日自动收集和发送关于酒店餐饮食物浪费主题的精选新闻到你的Gmail邮箱。

A daily automated newsletter that collects and sends curated news about hotel and restaurant food waste to your Gmail.

---

## ✨ 特性 | Features

- 🌍 **多源聚合** - 从国际媒体、行业媒体、中文媒体和学术期刊抓取新闻
- 🎯 **智能过滤** - 基于关键词自动筛选相关内容
- 📊 **评分排序** - 根据相关性、新鲜度和来源质量评分
- 📧 **自动发送** - 每天晚上6点自动发送到Gmail
- 🎨 **精美模板** - 响应式HTML邮件模板，支持中英文双语显示
- 🆓 **完全免费** - 基于RSS，无需任何API密钥

---

## 📋 新闻来源 | News Sources

### 国际主流媒体 | International Media
- The Guardian (Environment & Food Waste)
- BBC Science & Environment
- Reuters Sustainability

### 行业媒体 | Industry Media
- Hospitality Net
- Hotel Management
- Restaurant Business Online
- Food Service Director

### 中文媒体 | Chinese Media
- 新华网环保频道
- 人民网食品频道

### 学术研究 | Academic
- ScienceDaily Environment

---

## 🚀 快速开始 | Quick Start

### 1️⃣ 本地运行 | Local Testing

```bash
# 克隆项目
cd /Users/xingdaniel/Claude/hotel-food-waste-newsletter

# 安装依赖
pip3 install -r requirements.txt

# 运行完整流程
./run.sh
```

运行后会自动：
1. 从RSS源抓取新闻
2. 基于关键词过滤和评分
3. 生成HTML newsletter
4. (可选) 发送到Gmail

### 2️⃣ GitHub自动化 | GitHub Automation

详细配置步骤请查看 [SETUP.md](SETUP.md)

简要步骤：
1. 创建GitHub仓库并push代码
2. 获取Gmail应用专用密码
3. 在GitHub仓库设置Secrets：
   - `EMAIL_USERNAME` - 你的Gmail地址
   - `EMAIL_PASSWORD` - Gmail应用专用密码（16位）
   - `EMAIL_TO` - 接收邮件的地址
4. 每天晚上6点自动运行

---

## 📁 项目结构 | Project Structure

```
hotel-food-waste-newsletter/
├── config.yaml                 # 配置文件（RSS源、关键词、评分规则）
├── fetch_news.py              # RSS新闻抓取
├── rank_content.py            # 内容评分排序
├── generate_newsletter.py     # 生成HTML newsletter
├── send_email.py              # Gmail发送
├── run.sh                     # 本地运行脚本
├── requirements.txt           # Python依赖
├── .github/workflows/
│   └── daily-newsletter.yml   # GitHub Actions配置
├── data/                      # 数据文件（自动生成）
│   ├── articles.json         # 抓取的文章
│   └── ranked_articles.json  # 评分后的文章
└── output/                    # 输出文件（自动生成）
    └── newsletter-*.html     # 生成的newsletter
```

---

## ⚙️ 配置说明 | Configuration

主要配置在 `config.yaml` 中：

### RSS源配置
```yaml
rss_sources:
  - name: "The Guardian - Food Waste"
    url: "https://www.theguardian.com/environment/food-waste/rss"
    language: "en"
    category: "international"
```

### 关键词配置
```yaml
keywords:
  english:
    - "food waste"
    - "hotel food waste"
    # ... 更多关键词
  chinese:
    - "食物浪费"
    - "餐饮浪费"
    # ... 更多关键词
```

### Newsletter配置
```yaml
newsletter:
  top_count: 7              # 每期包含文章数
  lookback_days: 2          # 回溯天数
  title: "酒店餐饮食物浪费日报"
```

---

## 📧 邮件配置 | Email Setup

### 获取Gmail应用专用密码

1. 访问 https://myaccount.google.com/apppasswords
2. 确保启用了两步验证
3. 创建新的应用专用密码（选择"邮件"和"Mac"）
4. 保存生成的16位密码

### 测试邮件发送

```bash
python3 send_email.py
```

按提示输入Gmail地址和应用专用密码。

---

## 🔧 自定义 | Customization

### 添加新的RSS源

在 `config.yaml` 中添加：

```yaml
rss_sources:
  - name: "你的新闻源名称"
    url: "RSS feed URL"
    language: "en"  # 或 "zh"
    category: "international"  # 或 industry/chinese/academic
```

### 调整关键词

修改 `config.yaml` 中的 `keywords` 部分，添加或删除关键词。

### 修改评分权重

在 `config.yaml` 的 `ranking` 部分调整：

```yaml
ranking:
  recency_weight: 0.40    # 新鲜度权重
  keyword_weight: 0.40    # 关键词权重
  source_weight: 0.20     # 来源权重
```

### 更改发送时间

修改 `.github/workflows/daily-newsletter.yml` 中的cron表达式：

```yaml
on:
  schedule:
    - cron: '0 10 * * *'  # UTC时间，需要转换为你的时区
```

---

## 🐛 常见问题 | Troubleshooting

### 问题：没有抓取到文章

**解决方案：**
- 检查RSS源是否可访问
- 尝试增加 `lookback_days`
- 调整关键词列表（可能过于严格）

### 问题：邮件发送失败

**解决方案：**
- 确认使用的是Gmail应用专用密码（不是普通密码）
- 确认已启用两步验证
- 检查Gmail地址是否正确
- 查看spam文件夹

### 问题：GitHub Actions失败

**解决方案：**
- 检查Secrets是否正确设置
- 查看Actions日志中的错误信息
- 确认requirements.txt中的依赖版本

---

## 📊 示例输出 | Sample Output

每天晚上6点，你将收到类似这样的邮件：

```
🍽️ 酒店餐饮食物浪费日报 - 2025-11-13

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🌍 国际新闻 | International News

1. Hotels pledge to cut food waste by 50%
   来源：The Guardian | 发布：2小时前 | Score: 8.5

2. AI helps restaurants track food waste
   来源：BBC | 发布：5小时前 | Score: 7.8

━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🇨🇳 中文新闻 | Chinese News

3. 全国酒店食物浪费率下降20%
   来源：新华网 | 发布：1小时前 | Score: 7.5

...
```

---

## 📝 许可证 | License

MIT License

---

## 🤝 贡献 | Contributing

欢迎提交Issue和Pull Request！

---

## 📞 支持 | Support

如有问题，请创建Issue或发送邮件至 danielxing.cn@gmail.com

---

Made with ❤️ for sustainable hospitality | 为可持续酒店业而生
