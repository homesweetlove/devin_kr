<p align="center">
  <a href="./README.md">English</a> |
  <a href="./README.ko.md">한국어</a> |
  <strong>日本語</strong> |
  <a href="./README.zh-CN.md">简体中文</a> |
  <a href="./README.es.md">Español</a> |
  <a href="./README.de.md">Deutsch</a> |
  <a href="./README.fr.md">Français</a>
</p>

# Devin KR — Devin Desktop 韓国語設定ツール (Windows Korean Language Pack)

**Devin Desktop の韓国語化**のための Windows 向け実験ツールです。`start.cmd` をダブルクリックすると、Microsoft 韓国語言語パック（`MS-CEINTL.vscode-language-pack-ko`）をインストールまたは削除できます。Devin 固有の画面を韓国語に翻訳するための読み取り専用リソーススキャンと、VS Code 互換の言語パック（VSIX）をビルドするスクリプトも含まれています。アプリのバイナリ、認証ファイル、インストール設定は変更しません。

Unofficial, experimental tool to set up **Korean (한국어) in Devin Desktop on Windows**: install or remove the Microsoft Korean Language Pack, scan Devin's localization resources, and build a custom VS Code-compatible Korean language pack.

<p>
  <a href="https://github.com/homesweetlove/devin_kr/actions/workflows/test.yml"><img src="https://github.com/homesweetlove/devin_kr/actions/workflows/test.yml/badge.svg" alt="Tests"></a>
  <img src="https://img.shields.io/badge/platform-Windows-0078D4?logo=windows&logoColor=white" alt="Platform: Windows">
  <img src="https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/language-한국어-informational" alt="Korean">
  <img src="https://img.shields.io/badge/status-experimental-orange" alt="Experimental">
</p>

## 目次

- [クイックスタート: Windows で Devin Desktop を韓国語に設定する](#クイックスタート-windows-で-devin-desktop-を韓国語に設定する)
- [詳細インストール: install.ps1 で CLI パスを指定する](#詳細インストール-installps1-で-cli-パスを指定する)
- [Devin 専用の韓国語翻訳の開発](#devin-専用の韓国語翻訳の開発)
  - [1. インストール済みリソースのスキャン](#1-インストール済みリソースのスキャン)
  - [2. 翻訳マッピングと言語パックのビルド](#2-翻訳マッピングと言語パックのビルド)
  - [3. 自作 VSIX のインストール](#3-自作-vsix-のインストール)
- [ファイル構成](#ファイル構成)
- [テスト](#テスト)
- [既知の制限事項](#既知の制限事項)

## クイックスタート: Windows で Devin Desktop を韓国語に設定する

[ZIP をダウンロード](https://github.com/homesweetlove/devin_kr/archive/refs/heads/main.zip)して展開し、**`start.cmd` をダブルクリック**してください。

1. メニューで `1` を選ぶと、Microsoft 韓国語言語パックのインストールを試みます。
2. Devin Desktop で `Ctrl+Shift+P` → `Configure Display Language` → 韓国語（`ko`）を選択し、再起動します。
3. 言語パックを削除するには、先に表示言語を英語に変更してから、同じメニューで `2` を選びます。

コマンドラインではメニューなしで直接実行できます。2 番目の引数として Devin のインストールフォルダーを渡せます。

```bat
start.cmd --install
start.cmd --remove
start.cmd --install "C:\path\to\Devin"
```

- 通常のインストールと削除に Python や Node.js は不要です。
- `start.cmd` は次のフォルダーで Devin CLI を探し、`bin\devin-desktop.cmd`（Devin Desktop 1.126.0 のインストールで確認）を優先して使います。
  - `%LOCALAPPDATA%\Programs\Devin`, `%LOCALAPPDATA%\Programs\Devin Desktop`, `%LOCALAPPDATA%\Devin`
  - `%ProgramFiles%\Devin`, `%ProgramFiles%\Devin Desktop`, `%ProgramFiles(x86)%\Devin`
- CLI が見つからない場合は、Devin Desktop の Extensions で **Microsoft Korean Language Pack** を検索して直接インストールするか、下の詳細な方法を使ってください。

## 詳細インストール: install.ps1 で CLI パスを指定する

Devin CLI のパスを直接指定して、言語パックをインストールまたは削除します。

```powershell
# 설치
.\install.ps1 -Cli 'C:\path\to\devin.cmd'

# 제거 (먼저 표시 언어를 en으로 변경)
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Remove
```

インストール後、`Configure Display Language` で `ko` を選択して再起動します。

## Devin 専用の韓国語翻訳の開発

Microsoft 韓国語言語パックは VS Code ベースの UI を翻訳します。Devin 自体の画面まで韓国語にするには、実際の組み込み拡張の ID と NLS キーを確認し、翻訳マッピングを作成する必要があります。

```mermaid
flowchart LR
  A["scan.cmd / discover.py<br/>확장 ID · package.nls.json"] --> C["mapping.json 작성"]
  B["core-scan.cmd / core_scan.py<br/>코어 NLS 문자열"] --> C
  C --> D["build.py<br/>확장 소스 생성"]
  D --> E["vsce package<br/>devin-kr VSIX"]
  E --> F["install.ps1 -Vsix<br/>Devin에 설치"]
```

### 1. インストール済みリソースのスキャン

Windows で `scan.cmd` を実行するか、Python 3.9 以上で次を実行します。

```powershell
python discover.py --root 'C:\path\to\Devin' --output devin-scan.json
```

- `--root` には `resources/app` が入っている実際のインストールフォルダーを指定します。省略すると、Windows の一般的なインストールパスと、レジストリに登録されたインストール情報を探索します。
- 既存のレポートは上書きしないため、再実行するときは別の出力ファイルを指定してください。
- レポートには拡張 ID、`package.nls.json`・`l10n/bundle.l10n.json` の文字列、コアリソース（`nls.keys.json`, `nls.messages.json`, `nls.metadata.json`）の一覧が入ります。読み取れなかった、または範囲外のリソースは `warnings` に記録されます。

Devin 自体の画面の翻訳キーを探すには、追加で `core-scan.cmd` を実行します。

```powershell
python core_scan.py --root 'C:\path\to\Devin' --match devin --match cognition
```

`core_scan.py` はコア NLS のモジュール別キーとメッセージ配列を照合し、検索語を含むモジュール・キー・メッセージを、時刻情報が付いた別の JSON として書き出します。`--match` を省略すると `devin`、`cognition`、`windsurf` を探します。コアのインストールが複数見つかった場合は、`--root` で 1 つを指定する必要があります。

> どちらのスキャンも読み取り専用で、元のアプリリソースは変更しません。レポートにはローカルパスやインストール済みアプリの文字列が含まれることがあるため、公開リポジトリには上げないでください。（`.gitignore` が `devin-scan*.json`、`devin-core-scan*.json` を除外します。）

### 2. 翻訳マッピングと言語パックのビルド

`build.py` は翻訳マッピングを VS Code 互換の言語パック拡張ソース（`homesweetlove.devin-kr`、バージョン 0.1.0）に変換します。レポートで確認したキーを [`mapping.example.json`](mapping.example.json) と同じ構造で書いてください。サンプルファイルのキーは実際の Devin のキーではありません。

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

- `--scan-report` は任意です。単一インストールのレポートと、拡張 ID、`package` モジュールのキー、数値プレースホルダー（`{0}` など）を照合します。ランタイムモジュールとコア文字列はこのオプションでは検証されません。
- 出力フォルダーが既にある場合は上書きせず失敗します。
- VSIX のパッケージングには Node.js（`npx`）が必要です。

### 3. 自作 VSIX のインストール

リポジトリのルートで実行します。信頼できる VSIX だけをインストールし、実際の出力ファイル名に合わせてパスを指定してください。

```powershell
# 설치
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Vsix '.\out\devin-kr-0.1.0.vsix'

# 제거 (자체 제작 확장 homesweetlove.devin-kr만 대상)
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Custom -Remove
```

削除する前に、表示言語を英語に戻してください。

## ファイル構成

| ファイル | 役割 |
| --- | --- |
| [`start.cmd`](start.cmd) | ダブルクリックメニュー、または `--install` / `--remove` で Microsoft 韓国語言語パックをインストール・削除 |
| [`install.ps1`](install.ps1) | CLI パスを指定して言語パックまたは自作 VSIX をインストール・削除 |
| [`scan.cmd`](scan.cmd) / [`discover.py`](discover.py) | Devin インストールの拡張文字列とコアリソース一覧を読み取り専用で収集 |
| [`core-scan.cmd`](core-scan.cmd) / [`core_scan.py`](core_scan.py) | コア NLS から検索語に関連する文字列を抽出 |
| [`build.py`](build.py) | 翻訳マッピングを VS Code 互換の言語パック拡張ソースに変換 |
| [`mapping.example.json`](mapping.example.json) | 翻訳マッピング形式のサンプル |

## テスト

```powershell
python -m unittest discover -v
powershell -NoProfile -File test_install.ps1
```

GitHub Actions は Windows と Ubuntu 24.04 で Python 3.9、3.14 の単体テストを実行し、Windows で `test_install.ps1` のモック CLI 検査を実行します。

## 既知の制限事項

- 非公式の実験プロジェクトです。
- Devin 専用画面の翻訳はまだ完成しておらず、実際の言語パックのインストールと適用には追加のテストが必要です。
- コア翻訳パックを Devin で実際に適用することは検証されていません。
- Microsoft 韓国語言語パックと自作言語パックを同時にインストールした場合の優先順位と衝突の有無は、Devin では確認されていません。テストするときは、一度に 1 つの言語パックだけを使ってください。
