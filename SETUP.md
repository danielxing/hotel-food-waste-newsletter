# 🔧 设置指南 | Setup Guide

完整的配置步骤，从本地测试到GitHub自动化。

---

## 📋 前置要求 | Prerequisites

- Python 3.8+ 已安装
- Git 已安装
- Gmail 账户（用于发送邮件）
- GitHub 账户（用于自动化，可选）

---

## 1️⃣ 本地环境设置 | Local Environment Setup

### 步骤 1: 克隆或下载项目

```bash
cd /Users/xingdaniel/Claude/hotel-food-waste-newsletter
```

### 步骤 2: 安装Python依赖

```bash
pip3 install -r requirements.txt
```

依赖包括：
- `feedparser` - RSS feed解析
- `PyYAML` - 配置文件解析
- `python-dateutil` - 日期处理
- `requests` - HTTP请求

### 步骤 3: 配置邮箱地址

编辑 `config.yaml`，修改邮箱配置：

```yaml
email:
  enabled: true
  to_address: "your-email@gmail.com"  # 改为你的接收邮箱
  from_name: "Hotel Food Waste Newsletter"
  subject_prefix: "🍽️ 酒店餐饮食物浪费日报"
```

---

## 2️⃣ Gmail 配置 | Gmail Configuration

### 为什么需要应用专用密码？

Gmail不允许第三方应用使用普通密码登录。你需要生成一个16位的应用专用密码。

### 步骤 1: 启用两步验证

1. 访问 https://myaccount.google.com/security
2. 找到"两步验证"
3. 如果未启用，点击启用并完成设置

### 步骤 2: 生成应用专用密码

1. 访问 https://myaccount.google.com/apppasswords
2. 在"选择应用"下拉菜单中选择"邮件"
3. 在"选择设备"下拉菜单中选择"Mac"（或其他）
4. 点击"生成"
5. **重要：** 复制显示的16位密码（格式：xxxx xxxx xxxx xxxx）
6. 保存这个密码，你之后需要用到

### 步骤 3: 测试邮件发送

```bash
python3 send_email.py
```

按照提示：
1. 输入你的Gmail地址（用于发送）
2. 输入刚才生成的16位应用专用密码
3. 确认接收邮箱地址

如果成功，你应该会在几秒内收到测试邮件！

**提示：** 如果没收到，检查垃圾邮件文件夹。

---

## 3️⃣ 本地测试运行 | Local Test Run

### 完整流程测试

```bash
./run.sh
```

这个脚本会：
1. ✅ 检查依赖
2. 📥 抓取RSS新闻（约30-60秒）
3. 📊 评分和排序
4. 📰 生成HTML newsletter
5. 🌐 在浏览器中打开预览（可选）
6. 📧 发送邮件（可选）

### 分步运行（调试用）

```bash
# 步骤1: 抓取新闻
python3 fetch_news.py

# 步骤2: 评分排序
python3 rank_content.py

# 步骤3: 生成newsletter
python3 generate_newsletter.py

# 步骤4: 发送邮件（可选）
python3 send_email.py
```

---

## 4️⃣ GitHub自动化设置 | GitHub Automation Setup

### 为什么使用GitHub Actions？

- ✅ 完全免费
- ✅ 自动定时运行
- ✅ 无需保持电脑开机
- ✅ 稳定可靠

### 步骤 1: 创建GitHub仓库

```bash
# 在GitHub网站上创建新仓库 hotel-food-waste-newsletter
# 不要初始化README、.gitignore或license

# 在本地初始化Git
cd /Users/xingdaniel/Claude/hotel-food-waste-newsletter
git init
git add .
git commit -m "Initial commit: Hotel Food Waste Newsletter"

# 关联远程仓库
git remote add origin https://github.com/YOUR_USERNAME/hotel-food-waste-newsletter.git
git branch -M main
git push -u origin main
```

### 步骤 2: 配置GitHub Secrets

Secrets用于安全存储敏感信息（如密码）。

1. 在GitHub仓库页面，点击 **Settings**
2. 在左侧菜单点击 **Secrets and variables** → **Actions**
3. 点击 **New repository secret**
4. 添加以下三个secrets：

#### Secret 1: EMAIL_USERNAME
- Name: `EMAIL_USERNAME`
- Value: 你的Gmail地址（例如：`your-email@gmail.com`）

#### Secret 2: EMAIL_PASSWORD
- Name: `EMAIL_PASSWORD`
- Value: Gmail应用专用密码（16位，例如：`abcd efgh ijkl mnop`）

#### Secret 3: EMAIL_TO
- Name: `EMAIL_TO`
- Value: 接收邮件的地址（可以和发送地址相同）

**重要：** 确保这些secrets名称完全匹配（区分大小写）！

### 步骤 3: 启用GitHub Actions

1. 在GitHub仓库页面，点击 **Actions** 标签
2. 如果看到提示，点击 **I understand my workflows, go ahead and enable them**
3. 你应该能看到 "Daily Hotel Food Waste Newsletter" 工作流

### 步骤 4: 测试运行

不用等到晚上6点！你可以手动触发：

1. 在 **Actions** 标签下
2. 点击左侧的 **Daily Hotel Food Waste Newsletter**
3. 点击右侧的 **Run workflow** 按钮
4. 点击绿色的 **Run workflow** 确认

几分钟后，你应该会：
- 在Actions页面看到运行结果（绿色✅表示成功）
- 收到一封newsletter邮件

---

## 5️⃣ 自动运行时间配置 | Schedule Configuration

### 当前设置

默认配置为每天晚上6点（北京时间）运行。

在 `.github/workflows/daily-newsletter.yml` 中：

```yaml
on:
  schedule:
    - cron: '0 10 * * *'  # UTC 10:00 = 北京时间 18:00
```

### 修改运行时间

cron表达式格式：`分 时 日 月 星期`

**重要：** GitHub Actions使用UTC时间！

常用时间转换：
- 北京时间 06:00 (早上6点) = UTC 22:00 → `0 22 * * *`
- 北京时间 08:00 (早上8点) = UTC 00:00 → `0 0 * * *`
- 北京时间 12:00 (中午12点) = UTC 04:00 → `0 4 * * *`
- 北京时间 18:00 (晚上6点) = UTC 10:00 → `0 10 * * *`
- 北京时间 20:00 (晚上8点) = UTC 12:00 → `0 12 * * *`

示例 - 改为每天早上8点：

```yaml
on:
  schedule:
    - cron: '0 0 * * *'  # UTC 00:00 = 北京时间 08:00
```

修改后提交并push：

```bash
git add .github/workflows/daily-newsletter.yml
git commit -m "Change schedule to 8:00 AM"
git push
```

---

## 6️⃣ 自定义配置 | Customization

### 调整新闻数量

编辑 `config.yaml`：

```yaml
newsletter:
  top_count: 7  # 改为5-10之间的数字
```

### 调整回溯天数

```yaml
newsletter:
  lookback_days: 2  # 改为1-3（天数太多可能没有足够相关新闻）
```

### 添加新的RSS源

```yaml
rss_sources:
  - name: "你的新闻源"
    url: "https://example.com/feed.rss"
    language: "en"  # 或 "zh"
    category: "industry"  # international/industry/chinese/academic
```

### 添加关键词

```yaml
keywords:
  english:
    - "your new keyword"
    - "another keyword"
  chinese:
    - "你的新关键词"
```

---

## 7️⃣ 故障排查 | Troubleshooting

### 问题 1: 本地运行时没有抓取到文章

**可能原因：**
- RSS源暂时不可访问
- 关键词过滤太严格
- 回溯天数太短

**解决方案：**
```bash
# 增加回溯天数（在config.yaml中）
lookback_days: 3  # 从2改为3

# 或者降低关键词匹配要求
# 在fetch_news.py中，matched_keywords检查可以调整
```

### 问题 2: Gmail发送失败

**错误：Authentication failed**

解决方案：
1. 确认使用应用专用密码（16位），不是普通密码
2. 检查两步验证是否已启用
3. 重新生成应用专用密码

**错误：Connection refused**

解决方案：
1. 检查网络连接
2. 确认防火墙没有阻止端口465

### 问题 3: GitHub Actions运行失败

**检查步骤：**

1. 访问 Actions 标签
2. 点击失败的运行
3. 查看详细日志

常见问题：
- **Secrets未设置：** 确认所有三个secrets都已正确添加
- **依赖安装失败：** 检查requirements.txt是否正确
- **邮件发送失败：** 检查secrets中的密码是否正确

### 问题 4: 收不到邮件

解决方案：
1. 检查垃圾邮件文件夹
2. 确认Gmail地址正确
3. 在Gmail设置中添加发送地址到联系人
4. 查看GitHub Actions日志确认发送成功

---

## 8️⃣ 高级配置 | Advanced Configuration

### 修改邮件主题

编辑 `config.yaml`：

```yaml
email:
  subject_prefix: "🍽️ 你的自定义主题"
```

### 修改评分权重

编辑 `config.yaml`：

```yaml
ranking:
  recency_weight: 0.40    # 新鲜度
  keyword_weight: 0.40    # 关键词匹配
  source_weight: 0.20     # 来源质量

  keyword_scores:
    primary: 3.0          # 核心关键词得分
    secondary: 2.0        # 次要关键词得分
    general: 1.0          # 普通关键词得分
```

### 修改主题颜色

编辑 `config.yaml`：

```yaml
newsletter:
  theme:
    primary: '#2ecc71'      # 主色调（绿色）
    secondary: '#27ae60'    # 辅助色
    accent: '#f39c12'       # 强调色
    background: '#f7fafc'   # 背景色
    text: '#2d3748'         # 文字色
```

---

## 9️⃣ 维护建议 | Maintenance Tips

### 定期检查

每周检查一次：
1. GitHub Actions运行状态
2. 邮件是否正常接收
3. RSS源是否仍然可用

### 更新依赖

每月更新一次依赖：

```bash
pip3 install --upgrade feedparser PyYAML python-dateutil requests
pip3 freeze > requirements.txt
```

### 备份配置

定期备份你的 `config.yaml`，特别是在做重大修改前。

---

## 🎉 完成！| Done!

现在你的newsletter系统应该已经完全配置好了！

- ✅ 每天晚上6点自动运行
- ✅ 自动发送到Gmail
- ✅ 完全免费
- ✅ 无需维护

享受你的每日新闻！🍽️

---

需要帮助？创建Issue或发送邮件至 danielxing.cn@gmail.com
