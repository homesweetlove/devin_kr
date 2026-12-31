<p align="center">
  <a href="./README.md">English</a> |
  <a href="./README.ko.md">한국어</a> |
  <a href="./README.ja.md">日本語</a> |
  <a href="./README.zh-CN.md">简体中文</a> |
  <a href="./README.es.md">Español</a> |
  <a href="./README.de.md">Deutsch</a> |
  <strong>Français</strong>
</p>

# Devin KR — Outil de configuration du coréen pour Devin Desktop (Windows Korean Language Pack)

Il s'agit d'un outil expérimental pour Windows destiné à la **localisation en coréen de Devin Desktop**. Un double-clic sur `start.cmd` permet d'installer ou de supprimer le pack de langue coréen de Microsoft (`MS-CEINTL.vscode-language-pack-ko`). Il comprend aussi une analyse en lecture seule des ressources pour traduire en coréen les écrans propres à Devin, ainsi que des scripts qui génèrent un pack de langue compatible VS Code (VSIX). Il ne modifie pas les binaires de l'application, les fichiers d'authentification ni les paramètres d'installation.

Unofficial, experimental tool to set up **Korean (한국어) in Devin Desktop on Windows**: install or remove the Microsoft Korean Language Pack, scan Devin's localization resources, and build a custom VS Code-compatible Korean language pack.

<p>
  <a href="https://github.com/homesweetlove/devin_kr/actions/workflows/test.yml"><img src="https://github.com/homesweetlove/devin_kr/actions/workflows/test.yml/badge.svg" alt="Tests"></a>
  <img src="https://img.shields.io/badge/platform-Windows-0078D4?logo=windows&logoColor=white" alt="Platform: Windows">
  <img src="https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/language-한국어-informational" alt="Korean">
  <img src="https://img.shields.io/badge/status-experimental-orange" alt="Experimental">
</p>

## Sommaire

- [Démarrage rapide : configurer le coréen dans Devin Desktop sous Windows](#démarrage-rapide--configurer-le-coréen-dans-devin-desktop-sous-windows)
- [Installation avancée : indiquer le chemin de la CLI avec install.ps1](#installation-avancée--indiquer-le-chemin-de-la-cli-avec-installps1)
- [Développement de traductions coréennes pour l'interface propre à Devin](#développement-de-traductions-coréennes-pour-linterface-propre-à-devin)
  - [1. Analyser les ressources installées](#1-analyser-les-ressources-installées)
  - [2. Correspondance de traduction et génération du pack de langue](#2-correspondance-de-traduction-et-génération-du-pack-de-langue)
  - [3. Installer un VSIX personnalisé](#3-installer-un-vsix-personnalisé)
- [Organisation des fichiers](#organisation-des-fichiers)
- [Tests](#tests)
- [Limitations connues](#limitations-connues)

## Démarrage rapide : configurer le coréen dans Devin Desktop sous Windows

[Téléchargez le ZIP](https://github.com/homesweetlove/devin_kr/archive/refs/heads/main.zip), extrayez-le, puis **double-cliquez sur `start.cmd`**.

1. Choisissez `1` dans le menu pour tenter d'installer le pack de langue coréen de Microsoft.
2. Dans Devin Desktop, ouvrez `Ctrl+Shift+P` → `Configure Display Language` → sélectionnez le coréen (`ko`), puis redémarrez.
3. Pour supprimer le pack de langue, passez d'abord la langue d'affichage en anglais, puis choisissez `2` dans le même menu.

En ligne de commande, vous pouvez l'exécuter directement sans le menu. Vous pouvez passer le dossier d'installation de Devin comme deuxième argument.

```bat
start.cmd --install
start.cmd --remove
start.cmd --install "C:\path\to\Devin"
```

- Une installation ou une suppression normale ne nécessite ni Python ni Node.js.
- `start.cmd` recherche la CLI Devin dans les dossiers ci-dessous et utilise de préférence `bin\devin-desktop.cmd` (confirmé sur une installation de Devin Desktop 1.126.0).
  - `%LOCALAPPDATA%\Programs\Devin`, `%LOCALAPPDATA%\Programs\Devin Desktop`, `%LOCALAPPDATA%\Devin`
  - `%ProgramFiles%\Devin`, `%ProgramFiles%\Devin Desktop`, `%ProgramFiles(x86)%\Devin`
- Si la CLI est introuvable, recherchez **Microsoft Korean Language Pack** dans Extensions de Devin Desktop et installez-le vous-même, ou utilisez la méthode avancée ci-dessous.

## Installation avancée : indiquer le chemin de la CLI avec install.ps1

Installez ou supprimez le pack de langue en indiquant vous-même le chemin de la CLI Devin.

```powershell
# 설치
.\install.ps1 -Cli 'C:\path\to\devin.cmd'

# 제거 (먼저 표시 언어를 en으로 변경)
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Remove
```

Après l'installation, sélectionnez `ko` dans `Configure Display Language` et redémarrez.

## Développement de traductions coréennes pour l'interface propre à Devin

Le pack de langue coréen de Microsoft traduit l'interface basée sur VS Code. Pour passer aussi les écrans propres à Devin en coréen, il faut identifier les ID et les clés NLS des extensions intégrées réelles et créer une correspondance de traduction.

```mermaid
flowchart LR
  A["scan.cmd / discover.py<br/>확장 ID · package.nls.json"] --> C["mapping.json 작성"]
  B["core-scan.cmd / core_scan.py<br/>코어 NLS 문자열"] --> C
  C --> D["build.py<br/>확장 소스 생성"]
  D --> E["vsce package<br/>devin-kr VSIX"]
  E --> F["install.ps1 -Vsix<br/>Devin에 설치"]
```

### 1. Analyser les ressources installées

Sous Windows, exécutez `scan.cmd`, ou exécutez la commande suivante avec Python 3.9 ou une version ultérieure.

```powershell
python discover.py --root 'C:\path\to\Devin' --output devin-scan.json
```

- Pour `--root`, indiquez le dossier d'installation réel qui contient `resources/app`. S'il est omis, le script parcourt les chemins d'installation Windows habituels et les informations d'installation enregistrées dans le registre.
- Les rapports existants ne sont pas écrasés ; lors d'une nouvelle exécution, indiquez un autre fichier de sortie.
- Le rapport contient les ID d'extension, les chaînes de `package.nls.json` et `l10n/bundle.l10n.json`, ainsi qu'une liste des ressources du cœur (`nls.keys.json`, `nls.messages.json`, `nls.metadata.json`). Les ressources illisibles ou hors du périmètre autorisé sont consignées dans `warnings`.

Pour trouver les clés de traduction des écrans propres à Devin, exécutez aussi `core-scan.cmd`.

```powershell
python core_scan.py --root 'C:\path\to\Devin' --match devin --match cognition
```

`core_scan.py` confronte les clés par module du NLS du cœur au tableau de messages, puis écrit les modules, clés et messages contenant les termes de recherche dans un fichier JSON distinct horodaté. Si `--match` est omis, il recherche `devin`, `cognition` et `windsurf`. Si plusieurs installations du cœur sont trouvées, vous devez en indiquer une avec `--root`.

> Les deux analyses sont en lecture seule et ne modifient pas les ressources d'origine de l'application. Les rapports peuvent contenir des chemins locaux et des chaînes de l'application installée ; ne les publiez donc pas dans un dépôt public. (`.gitignore` exclut `devin-scan*.json` et `devin-core-scan*.json`.)

### 2. Correspondance de traduction et génération du pack de langue

`build.py` convertit une correspondance de traduction en source d'extension de pack de langue compatible VS Code (`homesweetlove.devin-kr`, version 0.1.0). Rédigez les clés confirmées dans le rapport avec la même structure que [`mapping.example.json`](mapping.example.json). Les clés du fichier d'exemple ne sont pas de véritables clés Devin.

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

- `--scan-report` est facultatif. Il confronte les ID d'extension, les clés du module `package` et les espaces réservés numériques (`{0}` et similaires) à un rapport d'une seule installation. Les modules d'exécution et les chaînes du cœur ne sont pas validés par cette option.
- Si le dossier de sortie existe déjà, la commande échoue sans l'écraser.
- L'empaquetage VSIX nécessite Node.js (`npx`).

### 3. Installer un VSIX personnalisé

Exécutez ceci depuis la racine du dépôt. N'installez qu'un VSIX de confiance, et indiquez le chemin correspondant au nom réel du fichier de sortie.

```powershell
# 설치
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Vsix '.\out\devin-kr-0.1.0.vsix'

# 제거 (자체 제작 확장 homesweetlove.devin-kr만 대상)
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Custom -Remove
```

Avant de le supprimer, remettez la langue d'affichage en anglais.

## Organisation des fichiers

| Fichier | Rôle |
| --- | --- |
| [`start.cmd`](start.cmd) | Installer ou supprimer le pack de langue coréen de Microsoft via le menu en double-clic ou avec `--install` / `--remove` |
| [`install.ps1`](install.ps1) | Installer ou supprimer un pack de langue ou un VSIX personnalisé en indiquant le chemin de la CLI |
| [`scan.cmd`](scan.cmd) / [`discover.py`](discover.py) | Collecter en lecture seule les chaînes d'extension et la liste des ressources du cœur d'une installation Devin |
| [`core-scan.cmd`](core-scan.cmd) / [`core_scan.py`](core_scan.py) | Extraire du NLS du cœur les chaînes liées aux termes de recherche |
| [`build.py`](build.py) | Convertir une correspondance de traduction en source d'extension de pack de langue compatible VS Code |
| [`mapping.example.json`](mapping.example.json) | Exemple du format de correspondance de traduction |

## Tests

```powershell
python -m unittest discover -v
powershell -NoProfile -File test_install.ps1
```

GitHub Actions exécute les tests unitaires avec Python 3.9 et 3.14 sous Windows et Ubuntu 24.04, et exécute sous Windows les vérifications de CLI simulée de `test_install.ps1`.

## Limitations connues

- Il s'agit d'un projet expérimental non officiel.
- La traduction des écrans propres à Devin n'est pas encore terminée, et l'installation ainsi que l'application réelles du pack de langue nécessitent encore des tests supplémentaires.
- L'application réelle d'un pack de traduction du cœur dans Devin n'a pas été vérifiée.
- La priorité et les éventuels conflits lorsque le pack de langue coréen de Microsoft et un pack de langue personnalisé sont installés ensemble n'ont pas été confirmés dans Devin. Lors des tests, n'utilisez qu'un seul pack de langue à la fois.
