# Devin KR (experimental)

Windows용 Devin Desktop 한국어화 도구의 초기 버전입니다. 앱 바이너리나 인증 파일을 수정하지 않습니다.

## 사용법 — Windows

[ZIP 다운로드](https://github.com/homesweetlove/devin_kr/archive/refs/heads/main.zip) 후 압축을 풀고 **`start.cmd`를 더블클릭**하세요.

1. 메뉴에서 `1`을 선택하면 Microsoft 한국어 언어팩 설치를 시도합니다.
2. Devin Desktop에서 `Ctrl+Shift+P` → `Configure Display Language` → 한국어(ko)를 선택한 후 재시작합니다.
3. 언어팩을 제거하려면 표시 언어를 영어로 바꾼 후 같은 메뉴에서 `2`를 선택합니다.

일반 설치 및 제거에는 Python과 Node.js가 필요하지 않습니다. Devin Desktop 1.126.0 설치에서 확인한 `devin-desktop.cmd`를 우선 탐색합니다. 아직 Devin 전용 화면 번역은 완성되지 않았으며, 실제 언어팩 설치 및 적용은 추가 테스트가 필요합니다.

자동 설치에 실패하면 Devin의 Extensions에서 한국어 언어팩을 검색해 설치하거나 아래 고급 방식을 사용합니다.

### 고급 설치 방식

1. Devin Desktop의 Extensions에서 Microsoft 한국어 언어팩을 설치하거나, 아래 스크립트에 실제 Devin CLI 경로를 전달합니다.
2. `Configure Display Language`에서 `ko`를 선택하고 재시작합니다.

```powershell
.\install.ps1 -Cli 'C:\path\to\devin.cmd'
```

제거: ` .\install.ps1 -Cli 'C:\path\to\devin.cmd' -Remove ` (먼저 표시 언어를 en으로 변경).

## Devin 전용 번역 개발

### 1. 설치 리소스 확인

Windows에서 `scan.cmd`를 실행하거나 Python 3.9 이상으로 다음 명령을 실행합니다.

```powershell
python discover.py --root 'C:\path\to\Devin' --output devin-scan.json
```

`--root`에는 `resources/app`을 포함하는 실제 설치 폴더를 지정합니다. 생략하면 Windows의 일반 설치 경로와 등록된 설치 정보를 탐색합니다. 기존 보고서는 덮어쓰지 않으므로 재실행 시 다른 출력 파일을 지정합니다.

보고서에서 확장 ID, `package.nls.json`의 문자열, 발견된 런타임 문자열 및 코어 리소스 목록을 확인할 수 있습니다. 손상되거나 지원 범위를 벗어난 리소스는 `warnings`를 확인하세요. 보고서에는 로컬 경로와 설치된 앱의 문자열이 들어갈 수 있으므로 공개 저장소에 올리지 마세요. 앱 바이너리, 인증 파일 또는 설치 설정은 변경하지 않습니다.

Devin 자체 화면의 번역 키를 찾으려면 `core-scan.cmd`를 추가로 실행합니다. 코어 NLS의 모듈별 키와 메시지 배열을 대조해 Devin, Cognition, Windsurf 관련 항목 및 모듈 목록을 시간 정보가 붙은 별도 JSON으로 내보냅니다. 선택 범위를 조정할 수 있습니다.

```powershell
python core_scan.py --root 'C:\path\to\Devin' --match devin --match cognition
```

이 보고서 역시 로컬 분석용입니다. 원본 앱 리소스를 수정하거나 전체 앱 코드를 내보내지 않습니다. 현재 코어 번역팩의 Devin 실기 적용은 미검증입니다.

### 2. 번역 매핑 및 검사

Devin 전용 번역은 실제 내장 확장의 ID와 NLS 키를 확인한 뒤 생성해야 합니다. `build.py`는 검증된 번역 매핑을 VS Code 호환 확장 소스로 변환합니다. 예제는 실제 Devin 키가 아닙니다. Python 3.9+ 및 VSIX 패키징용 Node.js가 필요합니다.

보고서의 `package.nls.json`에서 확인한 키를 `mapping.example.json`과 동일한 구조로 작성합니다. 선택 사항인 `--scan-report`는 단일 설치 보고서와 확장 ID, 패키지 키, 숫자 자리표시자(`{0}` 등)를 대조합니다. 런타임 모듈 및 코어 문자열은 이 옵션으로 검증되지 않으므로 별도 확인이 필요합니다.

```powershell
python build.py mapping.json out --scan-report devin-scan.json
cd out
npx @vscode/vsce package --allow-missing-repository
```

### 3. 자체 제작 VSIX 설치

저장소 루트에서 다음 명령을 실행합니다. 신뢰할 수 있는 VSIX만 설치하고, 실제 출력 파일명에 맞춰 경로를 지정합니다.

```powershell
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Vsix '.\out\devin-kr-0.1.0.vsix'
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Custom -Remove
```

위 제거 명령은 자체 제작 확장만 대상으로 합니다. 두 한국어 언어팩의 동시 설치 시 우선순위와 충돌 여부는 Devin에서 확인되지 않았습니다. 테스트 시 일단 한 언어팩씩 사용하고, 제거 전 표시 언어를 영어로 되돌립니다.

## 테스트

```powershell
python -m unittest discover -v
powershell -NoProfile -File test_install.ps1
```

현재 Devin 실기 호환성 및 전용 화면 번역은 미검증입니다. 비공식 프로젝트입니다.
