<p align="center">
  <a href="./README.md">English</a> |
  <a href="./README.ko.md">한국어</a> |
  <a href="./README.ja.md">日本語</a> |
  <a href="./README.zh-CN.md">简体中文</a> |
  <a href="./README.es.md">Español</a> |
  <strong>Deutsch</strong> |
  <a href="./README.fr.md">Français</a>
</p>

# Devin KR — Einrichtungstool für Koreanisch in Devin Desktop (Windows Korean Language Pack)

Dies ist ein experimentelles Windows-Tool für die **Koreanisierung von Devin Desktop**. Ein Doppelklick auf `start.cmd` installiert oder entfernt das Microsoft Korean Language Pack (`MS-CEINTL.vscode-language-pack-ko`). Enthalten sind außerdem ein schreibgeschützter Ressourcenscan zum Übersetzen der Devin-eigenen Oberflächen ins Koreanische sowie Skripte zum Erstellen eines VS-Code-kompatiblen Sprachpakets (VSIX). App-Binärdateien, Authentifizierungsdateien und Installationseinstellungen werden nicht geändert.

Unofficial, experimental tool to set up **Korean (한국어) in Devin Desktop on Windows**: install or remove the Microsoft Korean Language Pack, scan Devin's localization resources, and build a custom VS Code-compatible Korean language pack.

<p>
  <a href="https://github.com/homesweetlove/devin_kr/actions/workflows/test.yml"><img src="https://github.com/homesweetlove/devin_kr/actions/workflows/test.yml/badge.svg" alt="Tests"></a>
  <img src="https://img.shields.io/badge/platform-Windows-0078D4?logo=windows&logoColor=white" alt="Platform: Windows">
  <img src="https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/language-한국어-informational" alt="Korean">
  <img src="https://img.shields.io/badge/status-experimental-orange" alt="Experimental">
</p>

## Inhalt

- [Schnellstart: Koreanisch in Devin Desktop unter Windows einrichten](#schnellstart-koreanisch-in-devin-desktop-unter-windows-einrichten)
- [Erweiterte Installation: CLI-Pfad mit install.ps1 angeben](#erweiterte-installation-cli-pfad-mit-installps1-angeben)
- [Entwicklung koreanischer Übersetzungen für Devin-eigene Oberflächen](#entwicklung-koreanischer-übersetzungen-für-devin-eigene-oberflächen)
  - [1. Installierte Ressourcen scannen](#1-installierte-ressourcen-scannen)
  - [2. Übersetzungsmapping und Sprachpaket-Build](#2-übersetzungsmapping-und-sprachpaket-build)
  - [3. Eigenes VSIX installieren](#3-eigenes-vsix-installieren)
- [Dateiaufbau](#dateiaufbau)
- [Tests](#tests)
- [Bekannte Einschränkungen](#bekannte-einschränkungen)

## Schnellstart: Koreanisch in Devin Desktop unter Windows einrichten

[ZIP herunterladen](https://github.com/homesweetlove/devin_kr/archive/refs/heads/main.zip), entpacken und **`start.cmd` doppelklicken**.

1. Wählen Sie im Menü `1`, um die Installation des Microsoft Korean Language Pack zu versuchen.
2. Öffnen Sie in Devin Desktop `Ctrl+Shift+P` → `Configure Display Language` → wählen Sie Koreanisch (`ko`) und starten Sie neu.
3. Um das Sprachpaket zu entfernen, stellen Sie die Anzeigesprache zuerst auf Englisch um und wählen Sie dann im selben Menü `2`.

Über die Befehlszeile können Sie es ohne Menü direkt ausführen. Als zweites Argument können Sie den Devin-Installationsordner übergeben.

```bat
start.cmd --install
start.cmd --remove
start.cmd --install "C:\path\to\Devin"
```

- Für eine normale Installation oder Entfernung sind weder Python noch Node.js erforderlich.
- `start.cmd` sucht die Devin-CLI in den folgenden Ordnern und verwendet bevorzugt `bin\devin-desktop.cmd` (bestätigt bei einer Installation von Devin Desktop 1.126.0).
  - `%LOCALAPPDATA%\Programs\Devin`, `%LOCALAPPDATA%\Programs\Devin Desktop`, `%LOCALAPPDATA%\Devin`
  - `%ProgramFiles%\Devin`, `%ProgramFiles%\Devin Desktop`, `%ProgramFiles(x86)%\Devin`
- Wenn die CLI nicht gefunden wird, suchen Sie in den Extensions von Devin Desktop nach **Microsoft Korean Language Pack** und installieren Sie es selbst, oder verwenden Sie die erweiterte Methode unten.

## Erweiterte Installation: CLI-Pfad mit install.ps1 angeben

Installieren oder entfernen Sie das Sprachpaket, indem Sie den Pfad der Devin-CLI selbst angeben.

```powershell
# 설치
.\install.ps1 -Cli 'C:\path\to\devin.cmd'

# 제거 (먼저 표시 언어를 en으로 변경)
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Remove
```

Wählen Sie nach der Installation in `Configure Display Language` den Wert `ko` und starten Sie neu.

## Entwicklung koreanischer Übersetzungen für Devin-eigene Oberflächen

Das Microsoft Korean Language Pack übersetzt die VS-Code-basierte Oberfläche. Um auch die eigenen Bildschirme von Devin auf Koreanisch umzustellen, müssen die IDs und NLS-Schlüssel der tatsächlich eingebauten Erweiterungen ermittelt und ein Übersetzungsmapping erstellt werden.

```mermaid
flowchart LR
  A["scan.cmd / discover.py<br/>확장 ID · package.nls.json"] --> C["mapping.json 작성"]
  B["core-scan.cmd / core_scan.py<br/>코어 NLS 문자열"] --> C
  C --> D["build.py<br/>확장 소스 생성"]
  D --> E["vsce package<br/>devin-kr VSIX"]
  E --> F["install.ps1 -Vsix<br/>Devin에 설치"]
```

### 1. Installierte Ressourcen scannen

Führen Sie unter Windows `scan.cmd` aus, oder führen Sie Folgendes mit Python 3.9 oder höher aus.

```powershell
python discover.py --root 'C:\path\to\Devin' --output devin-scan.json
```

- Geben Sie für `--root` den tatsächlichen Installationsordner an, der `resources/app` enthält. Wird der Wert weggelassen, durchsucht das Skript übliche Windows-Installationspfade und in der Registrierung eingetragene Installationsinformationen.
- Vorhandene Berichte werden nicht überschrieben; geben Sie bei einem erneuten Lauf daher eine andere Ausgabedatei an.
- Der Bericht enthält Erweiterungs-IDs, Zeichenfolgen aus `package.nls.json` und `l10n/bundle.l10n.json` sowie eine Liste der Kernressourcen (`nls.keys.json`, `nls.messages.json`, `nls.metadata.json`). Ressourcen, die nicht gelesen werden konnten oder außerhalb des zulässigen Bereichs liegen, werden unter `warnings` vermerkt.

Um Übersetzungsschlüssel für die eigenen Bildschirme von Devin zu finden, führen Sie zusätzlich `core-scan.cmd` aus.

```powershell
python core_scan.py --root 'C:\path\to\Devin' --match devin --match cognition
```

`core_scan.py` gleicht die modulbezogenen Schlüssel im Kern-NLS mit dem Nachrichtenarray ab und schreibt Module, Schlüssel und Nachrichten, die die Suchbegriffe enthalten, in eine separate JSON-Datei mit Zeitangabe. Wird `--match` weggelassen, sucht es nach `devin`, `cognition` und `windsurf`. Wenn mehrere Kerninstallationen gefunden werden, müssen Sie mit `--root` eine davon angeben.

> Beide Scans sind schreibgeschützt und ändern die ursprünglichen App-Ressourcen nicht. Berichte können lokale Pfade und Zeichenfolgen der installierten App enthalten; laden Sie sie daher nicht in ein öffentliches Repository hoch. (`.gitignore` schließt `devin-scan*.json` und `devin-core-scan*.json` aus.)

### 2. Übersetzungsmapping und Sprachpaket-Build

`build.py` wandelt ein Übersetzungsmapping in den Quellcode einer VS-Code-kompatiblen Sprachpaket-Erweiterung um (`homesweetlove.devin-kr`, Version 0.1.0). Schreiben Sie die im Bericht bestätigten Schlüssel in derselben Struktur wie [`mapping.example.json`](mapping.example.json). Die Schlüssel in der Beispieldatei sind keine echten Devin-Schlüssel.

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

- `--scan-report` ist optional. Es gleicht Erweiterungs-IDs, Schlüssel im Modul `package` und numerische Platzhalter (`{0}` und ähnliche) mit einem Bericht einer einzelnen Installation ab. Laufzeitmodule und Kernzeichenfolgen werden mit dieser Option nicht geprüft.
- Wenn der Ausgabeordner bereits existiert, schlägt der Befehl fehl, ohne ihn zu überschreiben.
- Für das VSIX-Packaging ist Node.js (`npx`) erforderlich.

### 3. Eigenes VSIX installieren

Führen Sie dies im Repository-Stammverzeichnis aus. Installieren Sie nur ein VSIX, dem Sie vertrauen, und passen Sie den Pfad an den tatsächlichen Namen der Ausgabedatei an.

```powershell
# 설치
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Vsix '.\out\devin-kr-0.1.0.vsix'

# 제거 (자체 제작 확장 homesweetlove.devin-kr만 대상)
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Custom -Remove
```

Stellen Sie vor dem Entfernen die Anzeigesprache wieder auf Englisch um.

## Dateiaufbau

| Datei | Rolle |
| --- | --- |
| [`start.cmd`](start.cmd) | Microsoft Korean Language Pack über das Doppelklick-Menü oder mit `--install` / `--remove` installieren oder entfernen |
| [`install.ps1`](install.ps1) | Sprachpaket oder eigenes VSIX unter Angabe des CLI-Pfads installieren oder entfernen |
| [`scan.cmd`](scan.cmd) / [`discover.py`](discover.py) | Erweiterungszeichenfolgen und eine Liste der Kernressourcen einer Devin-Installation schreibgeschützt erfassen |
| [`core-scan.cmd`](core-scan.cmd) / [`core_scan.py`](core_scan.py) | Mit Suchbegriffen zusammenhängende Zeichenfolgen aus dem Kern-NLS extrahieren |
| [`build.py`](build.py) | Ein Übersetzungsmapping in den Quellcode einer VS-Code-kompatiblen Sprachpaket-Erweiterung umwandeln |
| [`mapping.example.json`](mapping.example.json) | Beispiel für das Format des Übersetzungsmappings |

## Tests

```powershell
python -m unittest discover -v
powershell -NoProfile -File test_install.ps1
```

GitHub Actions führt Unit-Tests mit Python 3.9 und 3.14 unter Windows und Ubuntu 24.04 aus und führt unter Windows die Mock-CLI-Prüfungen von `test_install.ps1` aus.

## Bekannte Einschränkungen

- Dies ist ein inoffizielles experimentelles Projekt.
- Die Übersetzung der Devin-eigenen Oberflächen ist noch nicht abgeschlossen, und die tatsächliche Installation und Anwendung des Sprachpakets erfordern weitere Tests.
- Die tatsächliche Anwendung eines Kern-Übersetzungspakets in Devin ist nicht verifiziert.
- Priorität und mögliche Konflikte, wenn das Microsoft Korean Language Pack und ein eigenes Sprachpaket gemeinsam installiert sind, wurden in Devin nicht bestätigt. Verwenden Sie beim Testen jeweils nur ein Sprachpaket.
