<p align="center">
  <a href="./README.md">English</a> |
  <strong>한국어</strong> |
  <a href="./README.ja.md">日本語</a> |
  <a href="./README.zh-CN.md">简体中文</a> |
  <a href="./README.es.md">Español</a> |
  <a href="./README.de.md">Deutsch</a> |
  <a href="./README.fr.md">Français</a>
</p>

# Devin KR — Devin Desktop 한국어 설정 도구 (Windows Korean Language Pack)

**Devin Desktop 한국어화**를 위한 Windows용 실험 도구입니다. `start.cmd`를 더블클릭하면 Microsoft 한국어 언어팩(`MS-CEINTL.vscode-language-pack-ko`)을 설치하거나 제거할 수 있고, Devin 전용 화면을 한국어로 번역하기 위한 읽기 전용 리소스 스캔과 VS Code 호환 언어팩(VSIX) 빌드 스크립트도 들어 있습니다. 앱 바이너리, 인증 파일, 설치 설정은 수정하지 않습니다.

Unofficial, experimental tool to set up **Korean (한국어) in Devin Desktop on Windows**: install or remove the Microsoft Korean Language Pack, scan Devin's localization resources, and build a custom VS Code-compatible Korean language pack.

<p>
  <a href="https://github.com/homesweetlove/devin_kr/actions/workflows/test.yml"><img src="https://github.com/homesweetlove/devin_kr/actions/workflows/test.yml/badge.svg" alt="Tests"></a>
  <img src="https://img.shields.io/badge/platform-Windows-0078D4?logo=windows&logoColor=white" alt="Platform: Windows">
  <img src="https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/language-한국어-informational" alt="Korean">
  <img src="https://img.shields.io/badge/status-experimental-orange" alt="Experimental">
</p>

## 목차

- [빠른 시작: Windows에서 Devin Desktop 한국어 설정](#빠른-시작-windows에서-devin-desktop-한국어-설정)
- [고급 설치: install.ps1로 CLI 경로 지정](#고급-설치-installps1로-cli-경로-지정)
- [Devin 전용 한국어 번역 개발](#devin-전용-한국어-번역-개발)
  - [1. 설치 리소스 스캔](#1-설치-리소스-스캔)
  - [2. 번역 매핑 및 언어팩 빌드](#2-번역-매핑-및-언어팩-빌드)
  - [3. 자체 제작 VSIX 설치](#3-자체-제작-vsix-설치)
- [파일 구성](#파일-구성)
- [테스트](#테스트)
- [알려진 제한 사항](#알려진-제한-사항)

## 빠른 시작: Windows에서 Devin Desktop 한국어 설정

[ZIP 다운로드](https://github.com/homesweetlove/devin_kr/archive/refs/heads/main.zip) 후 압축을 풀고 **`start.cmd`를 더블클릭**하세요.

1. 메뉴에서 `1`을 선택하면 Microsoft 한국어 언어팩 설치를 시도합니다.
2. Devin Desktop에서 `Ctrl+Shift+P` → `Configure Display Language` → 한국어(`ko`)를 선택한 뒤 재시작합니다.
3. 언어팩을 제거하려면 먼저 표시 언어를 영어로 바꾼 다음, 같은 메뉴에서 `2`를 선택합니다.

명령줄에서는 메뉴 없이 바로 실행할 수 있습니다. 두 번째 인자로 Devin 설치 폴더를 넘길 수 있습니다.

```bat
start.cmd --install
start.cmd --remove
start.cmd --install "C:\path\to\Devin"
```

- 일반 설치와 제거에는 Python이나 Node.js가 필요 없습니다.
- `start.cmd`는 아래 폴더에서 Devin CLI를 찾고, `bin\devin-desktop.cmd`(Devin Desktop 1.126.0 설치에서 확인)를 우선 사용합니다.
  - `%LOCALAPPDATA%\Programs\Devin`, `%LOCALAPPDATA%\Programs\Devin Desktop`, `%LOCALAPPDATA%\Devin`
  - `%ProgramFiles%\Devin`, `%ProgramFiles%\Devin Desktop`, `%ProgramFiles(x86)%\Devin`
- CLI를 찾지 못하면 Devin Desktop의 Extensions에서 **Microsoft Korean Language Pack**을 검색해 직접 설치하거나, 아래 고급 방식을 사용하세요.

## 고급 설치: install.ps1로 CLI 경로 지정

Devin CLI 경로를 직접 지정해 언어팩을 설치하거나 제거합니다.

```powershell
# 설치
.\install.ps1 -Cli 'C:\path\to\devin.cmd'

# 제거 (먼저 표시 언어를 en으로 변경)
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Remove
```

설치 후 `Configure Display Language`에서 `ko`를 선택하고 재시작합니다.

## Devin 전용 한국어 번역 개발

Microsoft 한국어 언어팩은 VS Code 기반 UI를 번역합니다. Devin 자체 화면까지 한국어로 바꾸려면 실제 내장 확장의 ID와 NLS 키를 확인해 번역 매핑을 만들어야 합니다.

```mermaid
flowchart LR
  A["scan.cmd / discover.py<br/>확장 ID · package.nls.json"] --> C["mapping.json 작성"]
  B["core-scan.cmd / core_scan.py<br/>코어 NLS 문자열"] --> C
  C --> D["build.py<br/>확장 소스 생성"]
  D --> E["vsce package<br/>devin-kr VSIX"]
  E --> F["install.ps1 -Vsix<br/>Devin에 설치"]
```

### 1. 설치 리소스 스캔

Windows에서 `scan.cmd`를 실행하거나 Python 3.9 이상으로 다음을 실행합니다.

```powershell
python discover.py --root 'C:\path\to\Devin' --output devin-scan.json
```

- `--root`에는 `resources/app`이 들어 있는 실제 설치 폴더를 지정합니다. 생략하면 Windows의 일반 설치 경로와 레지스트리에 등록된 설치 정보를 탐색합니다.
- 기존 보고서는 덮어쓰지 않으므로, 다시 실행할 때는 다른 출력 파일을 지정하세요.
- 보고서에는 확장 ID, `package.nls.json`·`l10n/bundle.l10n.json` 문자열, 코어 리소스(`nls.keys.json`, `nls.messages.json`, `nls.metadata.json`) 목록이 들어갑니다. 읽지 못했거나 범위를 벗어난 리소스는 `warnings`에 기록됩니다.

Devin 자체 화면의 번역 키를 찾으려면 `core-scan.cmd`를 추가로 실행합니다.

```powershell
python core_scan.py --root 'C:\path\to\Devin' --match devin --match cognition
```

`core_scan.py`는 코어 NLS의 모듈별 키와 메시지 배열을 대조해, 검색어가 들어간 모듈·키·메시지를 시간 정보가 붙은 별도 JSON으로 내보냅니다. `--match`를 생략하면 `devin`, `cognition`, `windsurf`를 찾습니다. 코어 설치가 여러 개 발견되면 `--root`로 하나를 지정해야 합니다.

> 두 스캔 모두 읽기 전용이며 원본 앱 리소스를 수정하지 않습니다. 보고서에는 로컬 경로와 설치된 앱의 문자열이 들어갈 수 있으니 공개 저장소에 올리지 마세요. (`.gitignore`가 `devin-scan*.json`, `devin-core-scan*.json`을 제외합니다.)

### 2. 번역 매핑 및 언어팩 빌드

`build.py`는 번역 매핑을 VS Code 호환 언어팩 확장 소스(`homesweetlove.devin-kr`, 버전 0.1.0)로 변환합니다. 보고서에서 확인한 키를 [`mapping.example.json`](mapping.example.json)과 같은 구조로 작성하세요. 예제 파일의 키는 실제 Devin 키가 아닙니다.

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

- `--scan-report`는 선택 사항입니다. 단일 설치 보고서와 확장 ID, `package` 모듈의 키, 숫자 자리표시자(`{0}` 등)를 대조합니다. 런타임 모듈과 코어 문자열은 이 옵션으로 검증되지 않습니다.
- 출력 폴더가 이미 있으면 덮어쓰지 않고 실패합니다.
- VSIX 패키징에는 Node.js(`npx`)가 필요합니다.

### 3. 자체 제작 VSIX 설치

저장소 루트에서 실행합니다. 신뢰할 수 있는 VSIX만 설치하고, 실제 출력 파일명에 맞춰 경로를 지정하세요.

```powershell
# 설치
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Vsix '.\out\devin-kr-0.1.0.vsix'

# 제거 (자체 제작 확장 homesweetlove.devin-kr만 대상)
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Custom -Remove
```

제거하기 전에 표시 언어를 영어로 되돌리세요.

## 파일 구성

| 파일 | 역할 |
| --- | --- |
| [`start.cmd`](start.cmd) | 더블클릭 메뉴 또는 `--install` / `--remove`로 Microsoft 한국어 언어팩 설치·제거 |
| [`install.ps1`](install.ps1) | CLI 경로를 지정해 언어팩 또는 자체 제작 VSIX 설치·제거 |
| [`scan.cmd`](scan.cmd) / [`discover.py`](discover.py) | Devin 설치의 확장 문자열과 코어 리소스 목록을 읽기 전용으로 수집 |
| [`core-scan.cmd`](core-scan.cmd) / [`core_scan.py`](core_scan.py) | 코어 NLS에서 검색어와 관련된 문자열 추출 |
| [`build.py`](build.py) | 번역 매핑을 VS Code 호환 언어팩 확장 소스로 변환 |
| [`mapping.example.json`](mapping.example.json) | 번역 매핑 형식 예제 |

## 테스트

```powershell
python -m unittest discover -v
powershell -NoProfile -File test_install.ps1
```

GitHub Actions는 Windows와 Ubuntu 24.04에서 Python 3.9, 3.14로 단위 테스트를 실행하고, Windows에서 `test_install.ps1`의 모의 CLI 검사를 실행합니다.

## 알려진 제한 사항

- 비공식 실험 프로젝트입니다.
- Devin 전용 화면 번역은 아직 완성되지 않았고, 실제 언어팩 설치 및 적용은 추가 테스트가 필요합니다.
- 코어 번역팩을 Devin에서 실제로 적용하는 것은 검증되지 않았습니다.
- Microsoft 한국어 언어팩과 자체 제작 언어팩을 함께 설치했을 때의 우선순위와 충돌 여부는 Devin에서 확인되지 않았습니다. 테스트할 때는 한 번에 한 언어팩만 사용하세요.
