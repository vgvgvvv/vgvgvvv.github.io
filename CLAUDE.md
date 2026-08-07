# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目性质

由 WordPress 迁移而来的 Jekyll 静态博客（95 篇文章，绝大多数为中文），部署在 GitHub Pages。
站点根目录就是仓库根目录 —— README 里写的 `jekyll-site/` 子目录已经不存在了，照着 README 的
`cd jekyll-site` 会失败。

没有测试、没有 linter。**"构建通过"的标准是 `jekyll build` 零 error 且零 warning** ——
Jekyll 的 warning（尤其是 URL Conflict）代表文章被静默覆盖丢失，必须当成错误处理。

## 常用命令

```bash
bundle install                              # 首次准备（gem 装到 vendor/bundle）
export LANG=C.UTF-8 LC_ALL=C.UTF-8          # 见下方"UTF-8 locale"，本地必做
bundle exec jekyll serve                    # 本地预览 http://localhost:4000
JEKYLL_ENV=production bundle exec jekyll build   # 复现 CI 构建

rm -rf _site && JEKYLL_ENV=production bundle exec jekyll build --baseurl "/"
                                            # 与 CI 完全等价的一次干净构建
```

改完东西后跑最后那条，输出里只应有 `done in Xs`，任何 Conflict / Deprecation 行都要处理掉。

## 三个必须知道的坑

这三个都实际炸过 CI，改动相关文件前先看这里。

### 1. SCSS partial 不能和 `assets/main.scss` 同名

`assets/main.scss` 带 `---` front matter（Jekyll 要处理它），里面 `@import "style"` 指向
`_sass/_style.scss`。

Sass 解析 `@import` 时**先按相对路径找、再查 `_sass` 载入路径**。所以如果 partial 叫
`_sass/_main.scss`，`@import "main"` 会命中 `assets/main.scss` 它自己，而 `---` 不是合法
SCSS，构建直接报 `Error: expected "{"`。**partial 的 basename 永远不要和 `assets/` 下的
入口文件重名。**

### 2. SCSS 必须保持 libsass 兼容 —— 不要用 `@use`

仓库里 `Gemfile` 指定 Jekyll 4.x（Dart Sass），但 GitHub Pages 自带的旧构建器用的是
Jekyll 3.10 + libsass，**不支持 `@use`**。当前 Pages Source 是 "GitHub Actions"，旧构建器
不会跑；但一旦有人把 Source 改回 "Deploy from a branch"，它就会并行启动。

所以统一用 `@import`，并在 `_config.yml` 里用 `sass.silence_deprecations: [import]`
压掉 Dart Sass 的废弃告警 —— 这样两条构建路径都能过。别为了消 warning 换成 `@use`。

### 3. 中文文件名要求 UTF-8 locale

`assets/uploads/` 和 `_posts/` 下有 100+ 个中文文件名。locale 不是 UTF-8 时，Jekyll 处理
静态文件路径会抛 `Encoding::UndefinedConversionError: "\xE5" from ASCII-8BIT to UTF-8`。
workflow 里已固定 `LANG`/`LC_ALL=C.UTF-8`；本地 shell 若是 POSIX locale 必须自己 export。

## 内容约定

文章放 `_posts/YYYY-MM-DD-标题.md`，front matter：

```yaml
title: 文章标题
date: '2021-11-21 18:40:20'
author: ResetOTER
categories: [分类]
tags: [标签]
layout: post
```

`_config.yml` 的 `defaults` 已经给 posts 补上 `layout: post` 和 `author`，新文章可以省略。

**slug 冲突**：permalink 是 `/:year/:month/:day/:title/`，而 `:title` 来自 `Utils.slugify`，
它会把标题里的非字母数字字符（①②③、【】等）整个丢掉。一组只靠这类符号区分的同日同名文章
会塌成同一个 URL，Jekyll 只报 warning 然后互相覆盖。遇到就在 front matter 里显式加
`slug:`（`_posts/2020-10-21-翻译-通过unity学习pbr算法-*.md` 六篇就是这么修的）。

页面有两套并存：根目录的 `about.md` / `archive.md`，以及 `_pages/` collection。两者都靠
front matter 里显式的 `permalink` 定位，加新页面时照抄任一种即可。

## 架构要点

- **布局链**：`post.html` / `page.html` 都 `layout: default`；`default.html` 是唯一的 HTML
  骨架（含 `{% seo %}`、`/assets/main.css`、`/feed.xml`）。所有链接一律走 `relative_url`
  过滤器，这样 CI 传进来的 `--baseurl` 才能生效 —— 新增链接时不要写死路径。
- **分页**：`jekyll-paginate`（老插件），只对**根目录的 `index.html`** 生效，模板里必须用
  `paginator.posts`。换文件名或搬目录分页就静默失效了。
- **已知死链**：`post.html` 会渲染指向 `/category/<分类名>` 的链接，但仓库没装
  `jekyll-archives`，分类页根本不生成。要么补插件，要么把链接去掉。
- **`migrate.py`**：一次性的 WordPress → Jekyll 导出脚本，硬编码了作者本机的 Windows 路径和
  Docker MySQL 配置，**不参与构建**（`_config.yml` 的 `exclude` 已排除）。只作历史参考，
  不要试图运行或"修好"它。

## 部署

`.github/workflows/deploy.yml`：push 到 `main`/`master` 时构建并经
`actions/deploy-pages` 发布。注意 `configure-pages` 步骤必须保留 `id: pages`，否则
`--baseurl "${{ steps.pages.outputs.base_path }}"` 会传空串。

仓库 Settings → Pages 的 Source 目前是 **GitHub Actions**（已验证 `deploy-pages` 步骤能
成功）。别改回 "Deploy from a branch" —— 那会导致 `deploy-pages` 失败，同时 GitHub 自带的
旧 Jekyll 3.10 构建器（workflow 名 "pages build and deployment"）开始并行跑。这项只能在
仓库设置里调，代码层面控制不了。

workflow 只在 push 到 `main`/`master` 时触发，**PR 上没有任何 CI**。所以合并前的验证只能靠
本地那条干净构建命令。
