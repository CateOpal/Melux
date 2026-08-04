# 🎵 Melux

> **一款优雅简洁的本地音乐播放器**

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11.0-blue.svg)](https://www.python.org/)
[![Flet](https://img.shields.io/badge/flet-0.86.5-blue.svg)](https://flet.dev/)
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
| 📄 **信息展示** | 自动读取并展示歌曲标题、歌手、专辑、采样率、比特率等详细元数据（Float WAV、DFF/DSD文件暂不支持） |
| 🖼️ **封面显示** | 自动识别并展示内嵌的专辑封面并根据封面取色 |
| 🎚️ **流畅交互** | 进度条支持鼠标 **点击跳转** 和 **拖拽跳转** |
| 📁 **便捷操作** | 首次运行自动关联；支持双击打开音频文件 |
| 📦 **ZIP 解压播放** | 支持直接拖拽或双击 `.zip` 压缩包，自动播放内部首个音频文件 |
| ⚡ **轻量快速** | 启动迅速，资源占用低 |

---

## 🖼️ 界面预览

| 深色模式 | 浅色模式 | 封面取色 | 信息页面 |
| :---: | :---: | :---: | :---: |
| ![1](screenshots/1.png) | ![2](screenshots/2.png) | ![3](screenshots/3.png) | ![4](screenshots/4.png) |

| 信息页面 | 不支持 DSD/DFF/Float WAV | 启动页面 | 安装程序 |
| :---: | :---: | :---: | :---: |
| ![5](screenshots/5.png) | ![6](screenshots/6.png) | ![7](screenshots/7.png) | ![8](screenshots/8.png) |

---

## 🚀 快速开始

### 📦 方式一：安装包（推荐）

1. 从 [Releases](https://github.com/CateOpal/Melux/releases) 页面下载最新的 `Melux-1.7-Windows-Setup.exe`
2. 双击运行，按提示完成安装
3. 安装后，可从开始菜单或桌面快捷方式启动
4. 首次启动会自动完成文件关联设置
5.也可以直接下载Melux-v1.7.exe直接运行
6.请在你的音乐文件右键->打开方式->选择其他程序->把Melux设为默认便可以双击启动
7.把文件拖到Melux图标也可以播放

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

🛠️ 技术栈与工具
分类	技术/工具	说明
UI 框架	Flet	基于 Flutter 的 Python GUI 框架
音频播放	flet-audio	Flet 音频播放扩展
元数据解析	mutagen	音频元数据解析库
图像处理	Pillow (PIL)	图像处理，用于封面主色提取
系统交互	winreg, ctypes	Windows 注册表与系统 API
安装程序	Inno Setup	专业的 Windows 安装程序制作工具
应用图标	AppIcon Forge	开源图标生成工具

```

###项目结构
```bash
Melux/
├── assets/
│   └── icon.ico              # 应用图标
├── info/
│   ├── __init__.py
│   └── info_reader.py        # 音频元数据读取模块
├── screenshots/              # 界面截图
├── flet_client.zip           # Flet 客户端资源包
├── main.py                   # 主程序入口
├── README.md                 # 项目说明
└── LICENSE                   # MIT 许可证
```

📦 安装包详情
使用 Inno Setup 制作的安装包提供了专业的安装体验：

✅ 支持自定义安装路径

✅ 自动创建开始菜单和桌面快捷方式

✅ 安装时自动关联音频文件

✅ 写入标准卸载信息，支持控制面板卸载

✅ 安装完成后提供“立即启动”选项

🖌️ 关于图标
Melux 的应用图标由开源项目 AppIcon Forge 生成，其主要优点包括：

无需设计基础即可生成专业图标

支持自定义颜色、边框、阴影等

可通过 Iconify 使用超过 20 万个图标

一键导出包含多尺寸的 .ico 格式文件

采用 MIT 许可证，可自由、安全使用

⚠️ 注意事项
当前版本主要针对 Windows 平台优化

部分格式（如 .dsf、.dsd、.sacd）仅能识别信息，不支持播放

浮点编码的 .wav 文件目前不被支持

首次启动时可能需要联网以下载 Flet 客户端资源

🤝 参与贡献
欢迎通过 Issue 或 Pull Request 的方式参与贡献。

Fork 本仓库

创建特性分支 (git checkout -b feature/AmazingFeature)

提交更改 (git commit -m 'Add some AmazingFeature')

推送到分支 (git push origin feature/AmazingFeature)

打开一个 Pull Request

📄 许可证
本项目采用 MIT 许可证 – 详情请见 LICENSE 文件。

🙏 致谢
Flet – 优秀的 Python GUI 框架

flet-audio – Flet 音频播放扩展

mutagen – 音频元数据解析库

Pillow – Python 图像处理库

AppIcon Forge – 精美的应用图标

Inno Setup – 专业的安装程序制作工具

所有提供反馈和建议的用户

用 ❤️ 制作

README 更新于 2026-08-04