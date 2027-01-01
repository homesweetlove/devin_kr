<p align="center">
  <strong>English</strong> |
  <a href="./README.ko.md">한국어</a> |
  <a href="./README.ja.md">日本語</a> |
  <a href="./README.zh-CN.md">简体中文</a> |
  <a href="./README.es.md">Español</a> |
  <a href="./README.de.md">Deutsch</a> |
  <a href="./README.fr.md">Français</a>
</p>

# Devin KR — Devin Desktop Korean setup tool (Windows Korean Language Pack)

This is an experimental Windows tool for **Korean localization of Devin Desktop**. Double-click `start.cmd` to install or remove the Microsoft Korean Language Pack (`MS-CEINTL.vscode-language-pack-ko`). It also includes a read-only resource scan for translating Devin-specific screens into Korean, and scripts that build a VS Code-compatible language pack (VSIX). It does not modify app binaries, authentication files, or installation settings.

Unofficial, experimental tool to set up **Korean (한국어) in Devin Desktop on Windows**: install or remove the Microsoft Korean Language Pack, scan Devin's localization resources, and build a custom VS Code-compatible Korean language pack.

<p>
  <a href="https://github.com/homesweetlove/devin_kr/actions/workflows/test.yml"><img src="https://github.com/homesweetlove/devin_kr/actions/workflows/test.yml/badge.svg" alt="Tests"></a>
  <img src="https://img.shields.io/badge/platform-Windows-0078D4?logo=windows&logoColor=white" alt="Platform: Windows">
  <img src="https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/language-한국어-informational" alt="Korean">
  <img src="https://img.shields.io/badge/status-experimental-orange" alt="Experimental">
</p>

## Contents

- [Quick start: Set up Korean in Devin Desktop on Windows](#quick-start-set-up-korean-in-devin-desktop-on-windows)
- [Advanced install: Specify the CLI path with install.ps1](#advanced-install-specify-the-cli-path-with-installps1)
- [Developing Korean translations for Devin-specific UI](#developing-korean-translations-for-devin-specific-ui)
  - [1. Scan installed resources](#1-scan-installed-resources)
  - [2. Translation mapping and language pack build](#2-translation-mapping-and-language-pack-build)
  - [3. Install a custom VSIX](#3-install-a-custom-vsix)
- [File layout](#file-layout)
- [Tests](#tests)
- [Known limitations](#known-limitations)

## Quick start: Set up Korean in Devin Desktop on Windows

[Download the ZIP](https://github.com/homesweetlove/devin_kr/archive/refs/heads/main.zip), extract it, and **double-click `start.cmd`**.

1. Choose `1` in the menu to try installing the Microsoft Korean Language Pack.
2. In Devin Desktop, open `Ctrl+Shift+P` → `Configure Display Language` → select Korean (`ko`), then restart.
3. To remove the language pack, first change the display language to English, then choose `2` in the same menu.

From the command line you can run it directly without the menu. You can pass the Devin installation folder as the second argument.

```bat
start.cmd --install
start.cmd --remove
start.cmd --install "C:\path\to\Devin"
```

- A normal install or removal does not require Python or Node.js.
- `start.cmd` looks for the Devin CLI in the folders below, and prefers `bin\devin-desktop.cmd` (confirmed on a Devin Desktop 1.126.0 install).
  - `%LOCALAPPDATA%\Programs\Devin`, `%LOCALAPPDATA%\Programs\Devin Desktop`, `%LOCALAPPDATA%\Devin`
  - `%ProgramFiles%\Devin`, `%ProgramFiles%\Devin Desktop`, `%ProgramFiles(x86)%\Devin`
- If the CLI is not found, search for **Microsoft Korean Language Pack** in Devin Desktop Extensions and install it yourself, or use the advanced method below.

## Advanced install: Specify the CLI path with install.ps1

Install or remove the language pack by specifying the Devin CLI path yourself.

```powershell
# 설치
.\install.ps1 -Cli 'C:\path\to\devin.cmd'

# 제거 (먼저 표시 언어를 en으로 변경)
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Remove
```

After installation, select `ko` in `Configure Display Language` and restart.

## Developing Korean translations for Devin-specific UI

The Microsoft Korean Language Pack translates the VS Code-based UI. To change Devin's own screens to Korean as well, you need to identify the IDs and NLS keys of the actual built-in extensions and create a translation mapping.

```mermaid
flowchart LR
  A["scan.cmd / discover.py<br/>확장 ID · package.nls.json"] --> C["mapping.json 작성"]
  B["core-scan.cmd / core_scan.py<br/>코어 NLS 문자열"] --> C
  C --> D["build.py<br/>확장 소스 생성"]
  D --> E["vsce package<br/>devin-kr VSIX"]
  E --> F["install.ps1 -Vsix<br/>Devin에 설치"]
```

### 1. Scan installed resources

On Windows, run `scan.cmd`, or run the following with Python 3.9 or later.

```powershell
python discover.py --root 'C:\path\to\Devin' --output devin-scan.json
```

- For `--root`, specify the actual installation folder that contains `resources/app`. If omitted, the script searches common Windows installation paths and installation information registered in the registry.
- Existing reports are not overwritten, so specify a different output file when you run it again.
- The report includes extension IDs, strings from `package.nls.json` and `l10n/bundle.l10n.json`, and a list of core resources (`nls.keys.json`, `nls.messages.json`, `nls.metadata.json`). Resources that could not be read or that fall outside the allowed scope are recorded in `warnings`.

To find translation keys for Devin's own screens, also run `core-scan.cmd`.

```powershell
python core_scan.py --root 'C:\path\to\Devin' --match devin --match cognition
```

`core_scan.py` matches module-level keys in core NLS against the message array, and writes modules, keys, and messages that contain the search terms to a separate timestamped JSON file. If `--match` is omitted, it searches for `devin`, `cognition`, and `windsurf`. If multiple core installations are found, you must specify one with `--root`.

> Both scans are read-only and do not modify the original app resources. Reports may contain local paths and strings from the installed app, so do not upload them to a public repository. (`.gitignore` excludes `devin-scan*.json` and `devin-core-scan*.json`.)

### 2. Translation mapping and language pack build

`build.py` converts a translation mapping into VS Code-compatible language pack extension source (`homesweetlove.devin-kr`, version 0.1.0). Write the keys confirmed in the report using the same structure as [`mapping.example.json`](mapping.example.json). The keys in the example file are not actual Devin keys.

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

- `--scan-report` is optional. It checks extension IDs, keys in the `package` module, and numeric placeholders (`{0}` and similar) against a single-installation report. Runtime modules and core strings are not validated by this option.
- If the output folder already exists, the command fails without overwriting it.
- VSIX packaging requires Node.js (`npx`).

### 3. Install a custom VSIX

Run this from the repository root. Install only a VSIX you trust, and set the path to match the actual output file name.

```powershell
# 설치
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Vsix '.\out\devin-kr-0.1.0.vsix'

# 제거 (자체 제작 확장 homesweetlove.devin-kr만 대상)
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Custom -Remove
```

Before removing it, change the display language back to English.

## File layout

| File | Role |
| --- | --- |
| [`start.cmd`](start.cmd) | Install or remove the Microsoft Korean Language Pack from the double-click menu or with `--install` / `--remove` |
| [`install.ps1`](install.ps1) | Install or remove a language pack or a custom VSIX by specifying the CLI path |
| [`scan.cmd`](scan.cmd) / [`discover.py`](discover.py) | Collect extension strings and a core resource list from a Devin installation, read-only |
| [`core-scan.cmd`](core-scan.cmd) / [`core_scan.py`](core_scan.py) | Extract strings related to search terms from core NLS |
| [`build.py`](build.py) | Convert a translation mapping into VS Code-compatible language pack extension source |
| [`mapping.example.json`](mapping.example.json) | Example of the translation mapping format |

## Tests

```powershell
python -m unittest discover -v
powershell -NoProfile -File test_install.ps1
```

GitHub Actions runs unit tests with Python 3.9 and 3.14 on Windows and Ubuntu 24.04, and runs the mock CLI checks in `test_install.ps1` on Windows.

## Known limitations

- This is an unofficial experimental project.
- Translation of Devin-specific screens is not finished yet, and actual language pack installation and application still need further testing.
- Applying a core translation pack in Devin has not been verified.
- Priority and conflicts when the Microsoft Korean Language Pack and a custom language pack are installed together have not been confirmed in Devin. When testing, use only one language pack at a time.
