# Devin KR (experimental)

Windows용 Devin Desktop 한국어화 도구의 초기 버전입니다. 앱 바이너리나 인증 파일을 수정하지 않습니다.

## 사용법

1. Devin Desktop의 Extensions에서 Microsoft 한국어 언어팩을 설치하거나, 아래 스크립트에 실제 Devin CLI 경로를 전달합니다.
2. `Configure Display Language`에서 `ko`를 선택하고 재시작합니다.

```powershell
.\install.ps1 -Cli 'C:\path\to\devin.cmd'
```

제거: ` .\install.ps1 -Cli 'C:\path\to\devin.cmd' -Remove ` (먼저 표시 언어를 en으로 변경).

Devin 전용 번역은 실제 내장 확장의 ID와 NLS 키를 확인한 뒤 생성해야 합니다. `build.py`는 검증된 번역 매핑을 VS Code 호환 확장 소스로 변환합니다. 예제는 실제 Devin 키가 아닙니다. Python 3.9+ 및 VSIX 패키징용 Node.js가 필요합니다.

```sh
python build.py mapping.json out
cd out
npx @vscode/vsce package --allow-missing-repository
```

현재 Devin 실기 호환성 및 전용 화면 번역은 미검증입니다. 비공식 프로젝트입니다.
