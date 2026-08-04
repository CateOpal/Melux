# 🎵 Melux

> **一款优雅简洁的本地音乐播放器**

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11.0-blue.svg)](https://www.python.org/)
[![Flet](https://img.shields.io/badge/flet-0.86.4-blue.svg)](https://flet.dev/)
[![Platform](https://img.shields.io/badge/platform-Windows-lightgrey.svg)]()
[![Release](https://img.shields.io/github/v/release/cateopal/melux)](https://github.com/CateOpal/Melux/releases)

---

## 📖 项目简介

**Melux** 是一款基于 Python Flet 框架开发的轻量级音乐播放器。它专注于提供 **无干扰的本地音乐聆听体验**，拥有自动适配系统主题的优雅界面，能智能解析音频文件的元数据与封面，并支持多种主流音频格式。

---

## 🆕 v1.7 更新内容

- **封面主题色** – UI 强调色现在会智能适配专辑封面的主色调，带来更沉浸的视觉体验
- **实时主题切换** – 应用会实时监听系统主题（深色/浅色）变化，无需重启即可更新界面
- **进度条优化** – 拖拽和点击交互更加流畅和响应
- **代码重构** – 大幅优化代码结构，提升性能和可维护性
- **信息界面增强** – 修复了信息面板的文字截断和布局问题

---

## ✨ 功能特性

| 功能 | 说明 |
|:---|:---|
| 🎶 **广泛格式支持** | 支持 `.mp3`、`.wav`、`.flac`、`.ogg`、`.m4a`、`.wma` 等常见格式 |
| 🎨 **智能界面** | 完美适配 Windows 深色/浅色主题及系统强调色 |
| 📄 **信息展示** | 自动读取并展示歌曲标题、歌手、专辑、采样率、比特率等详细元数据 |
| 🖼️ **封面显示** | 自动识别并展示内嵌的专辑封面 |
| 🎚️ **流畅交互** | 进度条支持鼠标 **点击跳转** 和 **拖拽跳转** |
| 📁 **便捷操作** | 首次运行自动关联；支持双击打开音频文件 |
| 📦 **ZIP 解压播放** | 支持直接拖拽或双击 `.zip` 压缩包，自动播放内部首个音频文件 |
| ⚡ **轻量快速** | 启动迅速，资源占用低 |

---

## 🖼️ 界面预览

| 封面视图 | 信息视图 | 信息视图 | 启动页面 |
| :---: | :---: | :---: | :---: |
| ![1](screenshots/1.png) | ![2](screenshots/2.png) | ![3](screenshots/3.png) | ![4](screenshots/4.png) |

| 不支持 Float WAV | 不支持 DSD/DFF | 文件关联 | 安装程序 |
| :---: | :---: | :---: | :---: |
| ![5](screenshots/5.png) | ![6](screenshots/6.png) | ![7](screenshots/7.png) | ![8](screenshots/8.png) |

<details>
<summary>📸 点击查看所有截图</summary>
<br>

| 封面视图 | 信息视图 |
| :---: | :---: |
| ![1](screenshots/1.png) | ![2](screenshots/2.png) |

| 播放视图 | 深色模式 |
| :---: | :---: |
| ![3](screenshots/3.png) | ![4](screenshots/4.png) |

| 设置 | 音乐库 |
| :---: | :---: |
| ![5](screenshots/5.png) | ![6](screenshots/6.png) |

| 均衡器 | 关于 |
| :---: | :---: |
| ![7](screenshots/7.png) | ![8](screenshots/8.png) |

</details>

---

## 🚀 快速开始

### 📦 方式一：安装包（推荐）

1. 从 [Releases](https://github.com/CateOpal/Melux/releases) 页面下载最新的 `Melux-1.7-Windows-Setup.exe`
2. 双击运行，按提示完成安装
3. 安装后，可从开始菜单或桌面快捷方式启动
4. 首次启动会自动完成文件关联设置

### 🐍 方式二：从源码运行（开发者）

```bash
# 1. 克隆项目
git clone https://github.com/CateOpal/Melux.git
cd Melux

# 2. 创建并激活虚拟环境（推荐）
python -m venv venv
# Windows (CMD)
venv\Scripts\activate.bat
# Windows (PowerShell)
venv\Scripts\Activate.ps1

# 3. 安装依赖
pip install flet flet-audio mutagen pillow

# 4. 运行应用
python main.py "你的音乐文件"