# GitHub 和 Vercel 超详细教程（给扁嘴e的专属版）

## 第一部分：GitHub 是什么？

### 1.1 GitHub 的本质（用大白话解释）

**GitHub 就是一个"代码的网盘"**，但比网盘更强大：

- **网盘**：你存文件，别人下载，就这样
- **GitHub**：你存代码，别人能看到、能下载、能帮你改、能看历史版本

### 1.2 为什么要用 GitHub？

#### 场景 1：代码备份
- 你电脑坏了，代码全没了 → 如果有 GitHub，代码还在
- 你换电脑了 → 从 GitHub 下载下来就行

#### 场景 2：版本管理
- 你改了一堆代码，发现改错了 → GitHub 可以回到之前的版本
- 你想看看昨天写的是什么 → GitHub 有历史记录

#### 场景 3：协作开发
- 你和同学一起做项目 → 都传到 GitHub，大家一起改
- 别人帮你找 bug → 直接在 GitHub 上提建议

#### 场景 4：部署网站（这就是你要用的）
- Vercel 需要从 GitHub 读取你的代码
- 你更新代码，Vercel 自动更新网站

### 1.3 GitHub 的核心概念

#### 仓库（Repository，简称 Repo）
- **就是你的项目文件夹**
- 一个仓库 = 一个项目
- 比如你的邀请函项目，就是一个仓库

#### 提交（Commit）
- **就是"保存"的意思**
- 每次改完代码，提交一次，GitHub 就记录一次
- 可以写备注，比如"修复了动画bug"

#### 推送（Push）
- **就是把本地代码上传到 GitHub**
- 就像把文件从电脑传到网盘

#### 拉取（Pull）
- **就是把 GitHub 上的代码下载到本地**
- 就像从网盘下载文件

#### 分支（Branch）
- **就是代码的"平行世界"**
- 主分支（main）是正式版本
- 可以创建新分支做实验，做坏了不影响主分支
- 新手阶段可以暂时不用管这个

---

## 第二部分：GitHub 详细使用教程

### 2.1 注册 GitHub 账号

1. **打开网站**：https://github.com
2. **点击右上角 "Sign up"**
3. **填写信息**：
   - Username（用户名）：建议用英文，比如 `bianzuie` 或者 `your-name`
   - Email（邮箱）：用你常用的邮箱
   - Password（密码）：设置一个强密码
4. **验证邮箱**：GitHub 会发邮件给你，点链接验证
5. **完成注册**

### 2.2 安装 Git（Windows 版）

**Git 是什么？**
- Git 是版本控制工具（管理代码版本的软件）
- GitHub 是 Git 的"云端存储"
- 你需要先在电脑上装 Git，才能和 GitHub 通信

**安装步骤**：

1. **下载 Git**：
   - 去 https://git-scm.com/download/win
   - 点击下载，会自动下载适合 Windows 的版本

2. **安装 Git**：
   - 双击下载的 `.exe` 文件
   - 一路点 "Next"（下一步）
   - 默认选项就可以，不需要改
   - 安装完成后，重启一下 PowerShell 或命令提示符

3. **验证安装**：
   - 打开 PowerShell（按 `Win + X`，选 "Windows PowerShell"）
   - 输入：`git --version`
   - 如果显示版本号（比如 `git version 2.40.0`），说明安装成功

### 2.3 配置 Git（第一次使用必须做）

打开 PowerShell，依次输入以下命令：

```bash
# 设置你的名字（GitHub 上显示的名字）
git config --global user.name "你的名字"

# 设置你的邮箱（必须和 GitHub 账号邮箱一致）
git config --global user.email "你的邮箱@example.com"
```

**注意**：
- 名字可以用中文，比如 `git config --global user.name "扁嘴e"`
- 邮箱必须和 GitHub 注册邮箱一样

### 2.4 创建第一个仓库

#### 方法 1：在 GitHub 网页上创建（推荐新手）

1. **登录 GitHub**
2. **点击右上角 "+" → "New repository"**
3. **填写信息**：
   - Repository name（仓库名）：比如 `invitation-card`（用英文，不要空格）
   - Description（描述）：可选，比如 "手机邀请函项目"
   - **选择 Public**（公开的，免费，别人能看到）
   - **不要勾选** "Add a README file"（因为你本地已经有文件了）
   - **不要勾选** "Add .gitignore"（暂时不需要）
   - **不要选择** License（暂时不需要）
4. **点击 "Create repository"**

创建完成后，你会看到一个页面，上面有命令提示，**先不要管它**，我们下一步再说。

#### 方法 2：用 GitHub Desktop（图形界面，更简单）

如果你觉得命令行太麻烦，可以用 GitHub Desktop：

1. **下载**：https://desktop.github.com
2. **安装并登录**（用你的 GitHub 账号）
3. **创建仓库**：
   - 点 "File" → "New repository"
   - 填仓库名，选位置（就是你项目文件夹）
   - 点 "Create repository"
4. **提交代码**：
   - 在左边看到你的文件
   - 在左下角写备注，比如 "初始提交"
   - 点 "Commit to main"
   - 点 "Publish repository"

### 2.5 用命令行上传代码（如果你用命令行）

**在你的项目文件夹里**（就是 `work'` 这个文件夹），打开 PowerShell：

```bash
# 1. 初始化 Git 仓库（告诉 Git：这个文件夹要管理）
git init

# 2. 添加所有文件到暂存区（告诉 Git：这些文件我要保存）
git add .

# 3. 提交（保存这次更改，写个备注）
git commit -m "初始提交：邀请函项目"

# 4. 连接到 GitHub 仓库
# 把下面的 YOUR_USERNAME 和 YOUR_REPO_NAME 换成你的
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git

# 5. 推送到 GitHub（上传）
git branch -M main
git push -u origin main
```

**第 5 步可能会遇到的问题**：

#### 问题 1：让你输入用户名和密码
- **用户名**：你的 GitHub 用户名
- **密码**：**不是你的 GitHub 登录密码**，而是 Personal Access Token（个人访问令牌）

**如何获取 Personal Access Token**：
1. GitHub 右上角头像 → "Settings"
2. 左边菜单最下面 → "Developer settings"
3. "Personal access tokens" → "Tokens (classic)"
4. "Generate new token" → "Generate new token (classic)"
5. **Note**（备注）：随便写，比如 "我的电脑"
6. **Expiration**（过期时间）：选 "90 days" 或 "No expiration"
7. **勾选权限**：至少勾选 `repo`（仓库权限）
8. 点 "Generate token"
9. **复制这个 token**（只显示一次，丢了要重新生成）
10. 在 PowerShell 输入密码时，**粘贴这个 token**（不会显示，正常）

#### 问题 2：提示 "fatal: not a git repository"
- 说明你不在项目文件夹里
- 用 `cd` 命令进入你的项目文件夹，比如：`cd "C:\Users\左跃\Desktop\work'"`

#### 问题 3：提示 "fatal: remote origin already exists"
- 说明已经连接过了
- 用这个命令删除旧的连接：`git remote remove origin`
- 然后重新执行第 4 步

### 2.6 后续更新代码

以后你改了代码，想更新到 GitHub：

```bash
# 1. 添加更改的文件
git add .

# 2. 提交（写备注说明你改了什么）
git commit -m "修复了动画bug"

# 3. 推送到 GitHub
git push
```

**就这么简单！**

---

## 第三部分：Vercel 是什么？

### 3.1 Vercel 的本质（用大白话解释）

**Vercel 就是一个"免费的网站托管服务"**：

- 你把代码给它
- 它帮你把网站放到网上
- 给你一个网址，全世界都能访问
- **完全免费**（个人项目够用了）

### 3.2 为什么要用 Vercel？

#### 传统方式（复杂）：
1. 租服务器（要钱）
2. 配置服务器（要技术）
3. 上传代码（要工具）
4. 配置域名（要钱）
5. 维护服务器（要时间）

#### 用 Vercel（简单）：
1. 连接 GitHub
2. 点一下 Deploy
3. 完成！

### 3.3 Vercel 的核心概念

#### 部署（Deploy）
- **就是把你的代码变成网站的过程**
- 就像把 Word 文档打印成纸质书

#### 项目（Project）
- **就是你的一个网站**
- 一个 GitHub 仓库 = 一个 Vercel 项目

#### 域名（Domain）
- **就是网站的地址**
- Vercel 免费给你一个：`your-project.vercel.app`
- 你也可以用自己的域名（要花钱买）

#### 自动部署（Auto Deploy）
- **你更新 GitHub 代码，Vercel 自动更新网站**
- 不用手动操作，超级方便

---

## 第四部分：Vercel 详细使用教程

### 4.1 注册 Vercel 账号

1. **打开网站**：https://vercel.com
2. **点击 "Sign Up"**
3. **选择 "Continue with GitHub"**（用 GitHub 账号登录，这样可以直接连接仓库）
4. **授权**：GitHub 会问你是否授权，点 "Authorize Vercel"
5. **完成注册**

**为什么用 GitHub 登录？**
- 这样 Vercel 可以直接读取你的 GitHub 仓库
- 不用手动上传代码，超级方便

### 4.2 部署第一个项目

#### 步骤 1：导入项目

1. **登录 Vercel 后，点 "Add New..." → "Project"**
2. **你会看到你的 GitHub 仓库列表**
3. **找到你的邀请函项目仓库，点 "Import"**

#### 步骤 2：配置项目（通常不需要改）

Vercel 会自动检测你的项目类型，对于你的静态网站：

- **Framework Preset**：选 "Other" 或 "Vite"（Vercel 会自动识别）
- **Root Directory**：保持默认（`.` 表示根目录）
- **Build Command**：留空（静态网站不需要构建）
- **Output Directory**：留空（或者填 `.`，表示当前目录）
- **Install Command**：留空（你没有 `package.json`，不需要安装依赖）

**你的项目是纯静态的（只有 HTML/CSS/JS），所以这些都可以留空！**

#### 步骤 3：环境变量（不需要）

你的项目不需要环境变量，跳过就行。

#### 步骤 4：部署

1. **点 "Deploy"**
2. **等待 1-2 分钟**（Vercel 在帮你部署）
3. **看到 "Congratulations!" 就成功了！**

### 4.3 获取网站地址

部署完成后：

1. **你会看到一个网址**，比如：`https://invitation-card-xxx.vercel.app`
2. **这个就是你的网站！** 复制这个网址，发给任何人，他们都能打开
3. **点 "Visit" 可以预览**

### 4.4 后续更新网站

以后你改了代码：

1. **更新到 GitHub**（用 `git push`）
2. **Vercel 会自动检测到更新**
3. **自动重新部署**（通常 1-2 分钟）
4. **你的网站就更新了！**

**完全自动化，你什么都不用做！**

### 4.5 Vercel 的其他功能

#### 查看部署历史
- 在项目页面，可以看到所有部署记录
- 如果新版本有问题，可以回退到旧版本

#### 自定义域名
- 如果你有自己的域名（比如 `bianzuie.com`）
- 可以在 Vercel 里绑定
- 这样你的网站地址就是 `www.bianzuie.com` 了

#### 环境变量
- 如果你的项目需要 API 密钥、数据库密码等
- 可以在 Vercel 里设置环境变量
- 这样不会泄露到代码里

---

## 第五部分：常见问题解答

### GitHub 相关问题

#### Q1: 我忘记 GitHub 密码了怎么办？
**A**: 去 https://github.com/login，点 "Forgot password?"，用邮箱重置。

#### Q2: Personal Access Token 过期了怎么办？
**A**: 重新生成一个**，步骤和之前一样，然后在本地更新：
```bash
git remote set-url origin https://YOUR_TOKEN@github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
```

#### Q3: 我提交错了，想撤销怎么办？
**A**: 
```bash
# 撤销最后一次提交（但保留文件更改）
git reset --soft HEAD~1

# 或者完全撤销（文件也恢复）
git reset --hard HEAD~1
```

#### Q4: 我想删除 GitHub 上的仓库怎么办？
**A**: 
1. 进到仓库页面
2. 点 "Settings"（设置）
3. 滚动到最下面
4. 点 "Delete this repository"
5. 输入仓库名确认

#### Q5: 我想把仓库改成私有的怎么办？
**A**: 
1. 进到仓库页面
2. 点 "Settings"
3. 滚动到 "Danger Zone"
4. 点 "Change visibility"
5. 选 "Make private"

### Vercel 相关问题

#### Q1: 部署失败了怎么办？
**A**: 
1. **看错误信息**：Vercel 会显示具体错误
2. **常见原因**：
   - 文件路径错误（检查图片、CSS、JS 的路径）
   - 文件名大小写不对（`背景1.jpg` 和 `背景1.JPG` 不一样）
   - 代码有语法错误（按 F12 看浏览器控制台）
3. **查看日志**：在 Vercel 项目页面，点失败的部署，看 "Build Logs"

#### Q2: 网站能打开，但图片显示不出来？
**A**: 
1. **检查文件名**：大小写要完全一致
2. **检查路径**：相对路径要正确（`背景1.jpg` 不是 `/背景1.jpg`）
3. **检查文件是否上传**：在 GitHub 上确认文件存在
4. **检查文件大小**：太大可能加载慢，建议压缩

#### Q3: 我想删除 Vercel 上的项目怎么办？
**A**: 
1. 进到项目页面
2. 点 "Settings"
3. 滚动到最下面
4. 点 "Delete Project"
5. 输入项目名确认

#### Q4: 网站更新了，但我看到的还是旧版本？
**A**: 
1. **清除浏览器缓存**：按 `Ctrl + Shift + Delete`，清除缓存
2. **强制刷新**：按 `Ctrl + F5`
3. **检查部署状态**：在 Vercel 上看最新部署是否成功
4. **等几分钟**：有时候 CDN 更新需要时间

#### Q5: Vercel 免费版有什么限制？
**A**: 
- **带宽**：每月 100GB（个人项目够用了）
- **构建时间**：每次部署最多 45 分钟（你的项目几秒就完事）
- **项目数量**：无限
- **域名**：免费子域名（`.vercel.app`）

**对于你的邀请函项目，完全够用！**

---

## 第六部分：完整工作流程（给扁嘴e的总结）

### 第一次部署（一次性操作）

1. **注册 GitHub** → 创建仓库 → 上传代码
2. **注册 Vercel** → 连接 GitHub → 导入项目 → 部署
3. **拿到网址** → 发给别人

### 日常更新（以后都这样）

1. **改代码**（在你的电脑上）
2. **提交到 GitHub**：
   ```bash
   git add .
   git commit -m "更新了xxx"
   git push
   ```
3. **Vercel 自动部署**（等 1-2 分钟）
4. **网站自动更新**（你什么都不用做）

### 如果出问题了

1. **看错误信息**（GitHub 或 Vercel 会告诉你）
2. **检查代码**（语法、路径、文件名）
3. **问我**（随时可以问我，我帮你解决）

---

## 最后的话

扁嘴e，GitHub 和 Vercel 看起来复杂，其实用起来很简单：

- **GitHub** = 代码的网盘 + 版本管理
- **Vercel** = 免费的网站托管

你只需要：
1. 把代码传到 GitHub（一次设置，以后用命令就行）
2. 在 Vercel 点一下部署（以后自动更新）

**就这么简单！**

不要怕，一步步来，遇到问题随时问我。我保证让你 Happy EZ 学习！

加油！💪

