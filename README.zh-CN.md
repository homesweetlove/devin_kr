<p align="center">
  <a href="./README.md">English</a> |
  <a href="./README.ko.md">한국어</a> |
  <a href="./README.ja.md">日本語</a> |
  <strong>简体中文</strong> |
  <a href="./README.es.md">Español</a> |
  <a href="./README.de.md">Deutsch</a> |
  <a href="./README.fr.md">Français</a>
</p>

# Devin KR — Devin Desktop 韩语设置工具 (Windows Korean Language Pack)

这是用于 **Devin Desktop 韩语化** 的 Windows 实验工具。双击 `start.cmd` 即可安装或移除 Microsoft 韩语语言包（`MS-CEINTL.vscode-language-pack-ko`）。其中还包含用于将 Devin 专用界面翻译为韩语的只读资源扫描，以及构建 VS Code 兼容语言包（VSIX）的脚本。它不会修改应用二进制文件、认证文件或安装设置。

Unofficial, experimental tool to set up **Korean (한국어) in Devin Desktop on Windows**: install or remove the Microsoft Korean Language Pack, scan Devin's localization resources, and build a custom VS Code-compatible Korean language pack.

<p>
  <a href="https://github.com/homesweetlove/devin_kr/actions/workflows/test.yml"><img src="https://github.com/homesweetlove/devin_kr/actions/workflows/test.yml/badge.svg" alt="Tests"></a>
  <img src="https://img.shields.io/badge/platform-Windows-0078D4?logo=windows&logoColor=white" alt="Platform: Windows">
  <img src="https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/language-한국어-informational" alt="Korean">
  <img src="https://img.shields.io/badge/status-experimental-orange" alt="Experimental">
</p>

## 目录

- [快速开始：在 Windows 上为 Devin Desktop 设置韩语](#快速开始在-windows-上为-devin-desktop-设置韩语)
- [高级安装：用 install.ps1 指定 CLI 路径](#高级安装用-installps1-指定-cli-路径)
- [开发 Devin 专用韩语翻译](#开发-devin-专用韩语翻译)
  - [1. 扫描安装资源](#1-扫描安装资源)
  - [2. 翻译映射与语言包构建](#2-翻译映射与语言包构建)
  - [3. 安装自制 VSIX](#3-安装自制-vsix)
- [文件组成](#文件组成)
- [测试](#测试)
- [已知限制](#已知限制)

## 快速开始：在 Windows 上为 Devin Desktop 设置韩语

[下载 ZIP](https://github.com/homesweetlove/devin_kr/archive/refs/heads/main.zip) 并解压后，**双击 `start.cmd`**。

1. 在菜单中选择 `1`，尝试安装 Microsoft 韩语语言包。
2. 在 Devin Desktop 中打开 `Ctrl+Shift+P` → `Configure Display Language` → 选择韩语（`ko`），然后重启。
3. 若要移除语言包，请先将显示语言改为英语，再在同一菜单中选择 `2`。

在命令行中可以不经过菜单直接运行。可以将 Devin 安装文件夹作为第二个参数传入。

```bat
start.cmd --install
start.cmd --remove
start.cmd --install "C:\path\to\Devin"
```

- 普通安装和移除不需要 Python 或 Node.js。
- `start.cmd` 会在下列文件夹中查找 Devin CLI，并优先使用 `bin\devin-desktop.cmd`（已在 Devin Desktop 1.126.0 安装中确认）。
  - `%LOCALAPPDATA%\Programs\Devin`, `%LOCALAPPDATA%\Programs\Devin Desktop`, `%LOCALAPPDATA%\Devin`
  - `%ProgramFiles%\Devin`, `%ProgramFiles%\Devin Desktop`, `%ProgramFiles(x86)%\Devin`
- 如果找不到 CLI，请在 Devin Desktop 的 Extensions 中搜索 **Microsoft Korean Language Pack** 并自行安装，或使用下面的高级方式。

## 高级安装：用 install.ps1 指定 CLI 路径

直接指定 Devin CLI 路径来安装或移除语言包。

```powershell
# 설치
.\install.ps1 -Cli 'C:\path\to\devin.cmd'

# 제거 (먼저 표시 언어를 en으로 변경)
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Remove
```

安装后，在 `Configure Display Language` 中选择 `ko` 并重启。

## 开发 Devin 专用韩语翻译

Microsoft 韩语语言包会翻译基于 VS Code 的 UI。若要将 Devin 自身的界面也改为韩语，需要确认实际内置扩展的 ID 和 NLS 键，并编写翻译映射。

```mermaid
flowchart LR
  A["scan.cmd / discover.py<br/>확장 ID · package.nls.json"] --> C["mapping.json 작성"]
  B["core-scan.cmd / core_scan.py<br/>코어 NLS 문자열"] --> C
  C --> D["build.py<br/>확장 소스 생성"]
  D --> E["vsce package<br/>devin-kr VSIX"]
  E --> F["install.ps1 -Vsix<br/>Devin에 설치"]
```

### 1. 扫描安装资源

在 Windows 上运行 `scan.cmd`，或使用 Python 3.9 及以上版本运行以下命令。

```powershell
python discover.py --root 'C:\path\to\Devin' --output devin-scan.json
```

- `--root` 应指定包含 `resources/app` 的实际安装文件夹。省略时，会搜索 Windows 的常见安装路径以及注册表中登记的安装信息。
- 已有报告不会被覆盖，因此再次运行时请指定其他输出文件。
- 报告包含扩展 ID、`package.nls.json` 与 `l10n/bundle.l10n.json` 中的字符串，以及核心资源（`nls.keys.json`、`nls.messages.json`、`nls.metadata.json`）列表。无法读取或超出范围的资源会记录在 `warnings` 中。

若要查找 Devin 自身界面的翻译键，请另外运行 `core-scan.cmd`。

```powershell
python core_scan.py --root 'C:\path\to\Devin' --match devin --match cognition
```

`core_scan.py` 会对照核心 NLS 中按模块划分的键与消息数组，把包含搜索词的模块、键和消息导出为带时间信息的单独 JSON。省略 `--match` 时，会查找 `devin`、`cognition` 和 `windsurf`。如果发现多个核心安装，必须用 `--root` 指定其中一个。

> 两种扫描都是只读的，不会修改原始应用资源。报告可能包含本地路径和已安装应用中的字符串，请不要上传到公开仓库。（`.gitignore` 会排除 `devin-scan*.json` 和 `devin-core-scan*.json`。）

### 2. 翻译映射与语言包构建

`build.py` 会把翻译映射转换为 VS Code 兼容的语言包扩展源码（`homesweetlove.devin-kr`，版本 0.1.0）。请按与 [`mapping.example.json`](mapping.example.json) 相同的结构，写入在报告中确认的键。示例文件中的键不是真实的 Devin 键。

```json
{
  "example.extension": {
    "package": {
      "example.title": "예제 제목"
    }
  }
}
```

```powershell
python build.py mapping.json out --scan-report devin-scan.json
cd out
npx @vscode/vsce package --allow-missing-repository
```

- `--scan-report` 为可选。它会对照单次安装报告，检查扩展 ID、`package` 模块中的键，以及数字占位符（如 `{0}`）。运行时模块和核心字符串不会通过此选项验证。
- 如果输出文件夹已存在，命令会失败且不会覆盖。
- VSIX 打包需要 Node.js（`npx`）。

### 3. 安装自制 VSIX

请在仓库根目录运行。只安装你信任的 VSIX，并按实际输出文件名指定路径。

```powershell
# 설치
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Vsix '.\out\devin-kr-0.1.0.vsix'

# 제거 (자체 제작 확장 homesweetlove.devin-kr만 대상)
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Custom -Remove
```

移除前，请先把显示语言改回英语。

## 文件组成

| 文件 | 作用 |
| --- | --- |
| [`start.cmd`](start.cmd) | 通过双击菜单或 `--install` / `--remove` 安装或移除 Microsoft 韩语语言包 |
| [`install.ps1`](install.ps1) | 指定 CLI 路径后安装或移除语言包或自制 VSIX |
| [`scan.cmd`](scan.cmd) / [`discover.py`](discover.py) | 以只读方式收集 Devin 安装中的扩展字符串和核心资源列表 |
| [`core-scan.cmd`](core-scan.cmd) / [`core_scan.py`](core_scan.py) | 从核心 NLS 中提取与搜索词相关的字符串 |
| [`build.py`](build.py) | 将翻译映射转换为 VS Code 兼容的语言包扩展源码 |
| [`mapping.example.json`](mapping.example.json) | 翻译映射格式示例 |

## 测试

```powershell
python -m unittest discover -v
powershell -NoProfile -File test_install.ps1
```

GitHub Actions 会在 Windows 和 Ubuntu 24.04 上用 Python 3.9、3.14 运行单元测试，并在 Windows 上运行 `test_install.ps1` 的模拟 CLI 检查。

## 已知限制

- 这是非官方的实验项目。
- Devin 专用界面的翻译尚未完成，实际的语言包安装与应用仍需进一步测试。
- 在 Devin 中实际应用核心翻译包尚未得到验证。
- 同时安装 Microsoft 韩语语言包和自制语言包时的优先级与是否冲突，尚未在 Devin 中确认。测试时请一次只使用一个语言包。
