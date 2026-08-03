# 🎵 Melux

> **A sleek and minimalist local music player** | **一款优雅简洁的本地音乐播放器**

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11.0-blue.svg)](https://www.python.org/)
[![Flet](https://img.shields.io/badge/flet-0.86.4-blue.svg)](https://flet.dev/)
[![Platform](https://img.shields.io/badge/platform-Windows-lightgrey.svg)]()
[![Release](https://img.shields.io/github/v/release/yourusername/melux)](https://github.com/yourusername/melux/releases)

---

## 📖 Introduction | 项目简介

**Melux** is a lightweight music player built with Python Flet. It focuses on delivering a **distraction-free local music experience** with an elegant interface that automatically adapts to your system theme, intelligently parses audio metadata and covers, and supports a wide range of mainstream audio formats.

**Melux** 是一款基于 Python Flet 框架开发的轻量级音乐播放器。它专注于提供 **无干扰的本地音乐聆听体验**，拥有自动适配系统主题的优雅界面，能智能解析音频文件的元数据与封面，并支持多种主流音频格式。

---

## ✨ Features | 功能特性

| 🇬🇧 English | 🇨🇳 中文 |
|:---|:---|
| 🎶 **Format Support** – Play `.mp3`, `.wav`, `.flac`, `.ogg`, `.m4a`, `.wma` and more. | 🎶 **广泛格式支持** – 支持 `.mp3`、`.wav`、`.flac`、`.ogg`、`.m4a`、`.wma` 等常见格式。 |
| 🎨 **Adaptive UI** – Seamlessly adapts to Windows dark/light themes and accent colors. | 🎨 **智能界面** – 完美适配 Windows 深色/浅色主题及系统强调色。 |
| 📄 **Rich Metadata** – Displays title, artist, album, sample rate, bitrate, quality, and more. | 📄 **信息展示** – 自动读取并展示歌曲标题、歌手、专辑、采样率、比特率等详细元数据。 |
| 🖼️ **Album Art** – Automatically shows embedded cover art. | 🖼️ **封面显示** – 自动识别并展示内嵌的专辑封面。 |
| 🎚️ **Smart Progress** – Supports both **click** and **drag** to seek. | 🎚️ **流畅交互** – 进度条支持鼠标 **点击跳转** 和 **拖拽跳转**。 |
| 📁 **File Association** – Auto-registers on first run; double-click to open. | 📁 **便捷操作** – 首次运行自动关联；支持双击打开音频文件。 |
| 📦 **ZIP Support** – Drag or double-click a `.zip` to play the first audio file inside. | 📦 **ZIP 解压播放** – 支持直接拖拽或双击 `.zip` 压缩包，自动播放内部首个音频文件。 |
| ⚡ **Lightweight** – Fast startup and low resource usage. | ⚡ **轻量快速** – 启动迅速，资源占用低。 |

---

## 🖼️ Screenshots | 界面预览

| Cover View/封面 | Info View/信息 | Info View | Launch View启动页面 |
| :---: | :---: | :---: | :---: |
| ![1](screenshots/1.png) | ![2](screenshots/2.png) | ![3](screenshots/3.png) | ![4](screenshots/4.png) |

| 不支持float wav文件 | 不支持dff dsd文件 | 文件关联 | 安装 |
| :---: | :---: | :---: | :---: |
| ![5](screenshots/5.png) | ![6](screenshots/6.png) | ![7](screenshots/7.png) | ![8](screenshots/8.png) |

<details>
<summary>📸 Click to view all screenshots | 点击查看所有截图</summary>
<br>

| Cover View | Info View |
| :---: | :---: |
| ![1](screenshots/1.png) | ![2](screenshots/2.png) |

| Playback View | Dark Mode |
| :---: | :---: |
| ![3](screenshots/3.png) | ![4](screenshots/4.png) |

| Settings | Library |
| :---: | :---: |
| ![5](screenshots/5.png) | ![6](screenshots/6.png) |

| Equalizer | About |
| :---: | :---: |
| ![7](screenshots/7.png) | ![8](screenshots/8.png) |

</details>

---

## 🚀 Getting Started | 快速开始

### 📦 Option 1: Installer (Recommended) | 方式一：安装包（推荐）

1.  Download the latest `Melux_Setup.exe` from the [Releases](https://github.com/yourusername/melux/releases) page.  
    从 [Releases](https://github.com/yourusername/melux/releases) 页面下载最新的 `Melux_Setup.exe`。
2.  Run the installer and follow the instructions.  
    双击运行，按提示完成安装。
3.  Launch Melux from the Start Menu or desktop shortcut.  
    安装后，可从开始菜单或桌面快捷方式启动。
4.  File association is automatically configured on first run.  
    首次启动会自动完成文件关联设置。

### 🐍 Option 2: Run from Source (Developers) | 方式二：从源码运行（开发者）

```bash
# 1. Clone the repository | 克隆项目
git clone https://github.com/yourusername/melux.git
cd melux

# 2. Create and activate virtual environment (recommended) | 创建并激活虚拟环境（推荐）
python -m venv venv
# Windows (CMD)
venv\Scripts\activate.bat
# Windows (PowerShell)
source venv/bin/activate

# 3. Install dependencies | 安装依赖
pip install flet flet-audio mutagen

# 4. Run the app | 运行应用
python main.py "your_music_file"
```

### 📦 Option 3: Build with PyInstaller | 方式三：使用 PyInstaller 打包

```bash
#推荐使用auto-py-to-exe打包单个exe，大小为120mb左右，以下为优化打包指令，打包后105mb左右
#提升不大，不建议使用
pip install auto-py-to-exe
auto-py-to-exe

# 1. Install PyInstaller | 安装 PyInstaller
pip install pyinstaller

# 2. PowerShell build command (use backtick ` for line continuation) | PowerShell 打包命令（使用反引号 ` 换行）
pyinstaller --noconfirm --onefile --windowed `
    --icon "assets\icon.ico" `
    --name "Melux" `
    --strip --optimize 2 `
    --distpath "$env:USERPROFILE\Desktop" `
    --hidden-import flet `
    --hidden-import flet_audio `
    --hidden-import mutagen `
    --hidden-import httpx `
    --hidden-import msgpack `
    --hidden-import oauthlib `
    --hidden-import repath `
    --hidden-import rich `
    --hidden-import flet_desktop `
    --add-data "assets;assets" `
    --add-data "info;info" `
    --add-data "flet_client.zip;." `
    "main.py"
```

```cmd
# CMD build command (use ^ for line continuation) | CMD 打包命令（使用 ^ 换行）
pyinstaller --noconfirm --onefile --windowed ^
    --icon "assets\icon.ico" ^
    --name "Melux" ^
    --strip --optimize 2 ^
    --distpath "%USERPROFILE%\Desktop" ^
    --hidden-import flet ^
    --hidden-import flet_audio ^
    --hidden-import mutagen ^
    --hidden-import httpx ^
    --hidden-import msgpack ^
    --hidden-import oauthlib ^
    --hidden-import repath ^
    --hidden-import rich ^
    --hidden-import flet_desktop ^
    --add-data "assets;assets" ^
    --add-data "info;info" ^
    --add-data "flet_client.zip;." ^
    "main.py"
```

> **Note:** If you have [UPX](https://upx.github.io/) installed, add `--upx-dir "path\to\upx"` to reduce file size.
> **注意:** 如果安装了 [UPX](https://upx.github.io/)，可添加 `--upx-dir "path\to\upx"` 参数以减小文件体积。

---

## 🛠️ Tech Stack & Tools | 技术栈与工具

| Category | Technology / Tool | 说明 |
|:---|:---|:---|
| **UI Framework** | [Flet](https://flet.dev/) | 基于 Flutter 的 Python GUI 框架 |
| **Audio Playback** | [flet-audio](https://github.com/flet-dev/flet-audio) | Flet 音频播放扩展 |
| **Metadata Parsing** | [mutagen](https://mutagen.readthedocs.io/) | 音频元数据解析库 |
| **System Interaction** | `winreg`, `ctypes` | Windows 注册表与系统 API |
| **Installer** | [Inno Setup](https://jrsoftware.org/isinfo.php) | 专业的 Windows 安装程序制作工具 |
| **App Icon** | [AppIcon Forge](https://github.com/zhangyu1818/appicon-forge) | 开源图标生成工具 |

---

## 📦 Installer Details (Inno Setup) | 安装包详情

The installer built with Inno Setup provides a professional installation experience:

使用 Inno Setup 制作的安装包提供了专业的安装体验：

- ✅ Customizable installation path | 支持自定义安装路径
- ✅ Start Menu and Desktop shortcuts | 自动创建开始菜单和桌面快捷方式
- ✅ Automatic file association on install | 安装时自动关联音频文件
- ✅ Standard uninstall information | 写入标准卸载信息，支持控制面板卸载
- ✅ Optional "Launch Melux" after installation | 安装完成后提供"立即启动"选项

---

## 🖌️ About the Icon (AppIcon Forge) | 关于图标

The application icon of Melux is generated by the open-source project **[AppIcon Forge](https://github.com/zhangyu1818/appicon-forge)**. Key advantages include:

Melux 的应用图标由开源项目 **[AppIcon Forge](https://github.com/zhangyu1818/appicon-forge)** 生成，其主要优点包括：

- No design expertise required | 无需设计基础即可生成专业图标
- Customizable colors, borders, shadows, and more | 支持自定义颜色、边框、阴影等
- Access to 200,000+ icons via Iconify | 可通过 Iconify 使用超过 20 万个图标
- One-click export of multi-size `.ico` format | 一键导出包含多尺寸的 `.ico` 格式文件
- **MIT License** – free and safe to use | 采用 **MIT 许可证**，可自由、安全使用

---

## ⚠️ Notes | 注意事项

| 🇬🇧 English | 🇨🇳 中文 |
|:---|:---|
| Currently optimized for **Windows** platform. | 当前版本主要针对 **Windows** 平台优化。 |
| Some formats (`.dsf`, `.dsd`, `.sacd`) are **info-only**, not playable. | 部分格式（如 `.dsf`、`.dsd`、`.sacd`）仅能识别信息，**不支持播放**。 |
| Floating-point encoded `.wav` files are not supported. | 浮点编码的 `.wav` 文件目前不被支持。 |
| Internet may be required on first launch for Flet resources. | 首次启动时可能需要联网以下载 Flet 客户端资源。 |

---

## 🤝 Contributing | 参与贡献

Contributions are welcome! Please feel free to submit an Issue or Pull Request.

欢迎通过 Issue 或 Pull Request 的方式参与贡献。

1.  Fork the repository | Fork 本仓库
2.  Create your feature branch | 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3.  Commit your changes | 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4.  Push to the branch | 推送到分支 (`git push origin feature/AmazingFeature`)
5.  Open a Pull Request | 打开一个 Pull Request

---

## 📄 License | 许可证

This project is licensed under the **MIT License** – see the [LICENSE](LICENSE) file for details.

本项目采用 **MIT 许可证** – 详情请见 [LICENSE](LICENSE) 文件。

---

## 🙏 Acknowledgements | 致谢

- [Flet](https://flet.dev/) – for the amazing Python GUI framework
- [flet-audio](https://github.com/flet-dev/flet-audio) – for the audio playback extension
- [mutagen](https://mutagen.readthedocs.io/) – for audio metadata parsing
- [AppIcon Forge](https://github.com/zhangyu1818/appicon-forge) – for the beautiful app icon
- [Inno Setup](https://jrsoftware.org/isinfo.php) – for the professional installer
- All users who provided feedback and suggestions

---

> Made with ❤️ by **Melux Team** | 用 ❤️ 制作

> *README generated on 2026-08-03 12:20:55*
