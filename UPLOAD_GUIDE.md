# GitHub 上传步骤（公开版）

公开版目录：`../y900-perpetua-port-public/`（5.0 MB，已脱敏）

## 1. 在 GitHub 建仓库

- 打开 https://github.com/new
- Repository name 例如 `y900-linux-perpetua`
- 建议先选 **Private**，确认内容无误后再改 Public
- **不要**勾选 “Add a README file / .gitignore / license”（本地已有）

## 2. 配置 Git 身份（本机当前未配置）

```bash
git config --global user.name "你的GitHub用户名"
git config --global user.email "你的GitHub邮箱"
```

HTTPS 推送需要 Personal Access Token；更推荐配置 SSH key 后使用 `git@github.com:<USER>/<REPO>.git`。

## 3. 上传脱敏版

```bash
cd /home/karry/WorkBuddy/2026-12-15-22-47-08/y900-perpetua-port-public

git init -b main
git add .
git commit -m "Y900 (TB522FU) linux-perpetua handoff results"
git remote add origin https://github.com/<USER>/<REPO>.git
git push -u origin main
```

## 4. 上传后复查

在 GitHub 仓库页面搜索以下关键词，确认无命中：

- 你设备的序列号（本指南中用 `<YOUR_SERIAL>` 代替）
- 你的 Wi-Fi 名称 / BSSID
- 你设备的 Wi-Fi / 蓝牙 MAC 前缀

## 5. 绝对不要追加上传

- `stock-images/` 下四个 stock 分区镜像
- `Image-y900-7.3.7*`、`boot-y900-7.3.7.handoff.img`
- `handoff-data/core/getprop.txt`、`bootconfig.txt`
- `handoff-data/HARDWARE_READONLY_SURVEY.txt`
- `y900-survey/fw/` 下的固件/校准数据

这些都在 `.gitignore` 中，但**不要手动 `git add -f`** 绕过。
