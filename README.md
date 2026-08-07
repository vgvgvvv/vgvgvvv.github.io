# Resetoter's Blog - GitHub Pages

由 WordPress 迁移至 GitHub Pages 的 Jekyll 博客。

## 内容概览

- **95 篇文章** + **1 个页面**
- **3689 个媒体文件**（图片等）
- **12 个分类** + **54 个标签**
- 涵盖主题：游戏性能优化、Unity/Unreal 开发、C++、Lua、密码学、程序员成长等

## 目录结构

```
jekyll-site/
├── _config.yml          # Jekyll 配置
├── _layouts/            # 页面模板
│   ├── default.html     # 默认布局
│   ├── post.html        # 文章布局
│   └── page.html        # 页面布局
├── _posts/              # 文章（95 篇 Markdown）
├── _pages/              # 页面
├── _sass/_main.scss     # 样式源码
├── assets/
│   ├── main.scss        # 主样式表
│   └── uploads/         # 媒体文件（3689 个）
├── .github/workflows/   # GitHub Actions 自动部署
├── Gemfile              # Ruby 依赖
├── index.html           # 首页
├── about.md             # 关于页面
├── archive.md           # 归档页面
└── migrate.py           # 迁移脚本（保留供参考）
```

## 本地预览

```bash
cd jekyll-site
bundle install
bundle exec jekyll serve
# 访问 http://localhost:4000
```

## 部署到 GitHub Pages

### 1. 创建 GitHub 仓库

在 GitHub 上创建一个新仓库，例如 `blog` 或 `resetoter.github.io`。

### 2. 推送代码

```bash
cd jekyll-site
git init
git add .
git commit -m "Migrate WordPress blog to Jekyll"
git branch -M main
git remote add origin https://github.com/你的用户名/仓库名.git
git push -u origin main
```

### 3. 启用 GitHub Pages

1. 进入仓库的 **Settings > Pages**
2. **Source** 选择 **GitHub Actions**
3. 推送代码后会自动触发部署 workflow

### 4. 配置域名（可选）

在 `_config.yml` 中修改 `url` 和 `baseurl`：

```yaml
url: "https://你的用户名.github.io"
baseurl: "/仓库名"  # 如果是 username.github.io 仓库则留空
```

## 图片说明

文章中的图片来源：
- **本地图片**：已复制到 `assets/uploads/`，链接已改写为 `/assets/uploads/...`
- **外部图片**（知乎、Medium、Notion、GitHub）：保持原始外链，如需本地化可后续手动下载

## 技术栈

- [Jekyll](https://jekyllrb.com/) - 静态站点生成器
- [GitHub Pages](https://pages.github.com/) - 免费托管
- [GitHub Actions](https://github.com/features/actions) - 自动部署
- [Kramdown](https://kramdown.gettalong.org/) - Markdown 解析器
