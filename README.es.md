<p align="center">
  <a href="./README.md">English</a> |
  <a href="./README.ko.md">한국어</a> |
  <a href="./README.ja.md">日本語</a> |
  <a href="./README.zh-CN.md">简体中文</a> |
  <strong>Español</strong> |
  <a href="./README.de.md">Deutsch</a> |
  <a href="./README.fr.md">Français</a>
</p>

# Devin KR — Herramienta de configuración en coreano de Devin Desktop (Windows Korean Language Pack)

Esta es una herramienta experimental para Windows destinada a la **localización al coreano de Devin Desktop**. Al hacer doble clic en `start.cmd` se puede instalar o quitar el paquete de idioma coreano de Microsoft (`MS-CEINTL.vscode-language-pack-ko`). También incluye un análisis de recursos de solo lectura para traducir al coreano las pantallas propias de Devin, y scripts que generan un paquete de idioma compatible con VS Code (VSIX). No modifica los binarios de la aplicación, los archivos de autenticación ni la configuración de instalación.

Unofficial, experimental tool to set up **Korean (한국어) in Devin Desktop on Windows**: install or remove the Microsoft Korean Language Pack, scan Devin's localization resources, and build a custom VS Code-compatible Korean language pack.

<p>
  <a href="https://github.com/homesweetlove/devin_kr/actions/workflows/test.yml"><img src="https://github.com/homesweetlove/devin_kr/actions/workflows/test.yml/badge.svg" alt="Tests"></a>
  <img src="https://img.shields.io/badge/platform-Windows-0078D4?logo=windows&logoColor=white" alt="Platform: Windows">
  <img src="https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/language-한국어-informational" alt="Korean">
  <img src="https://img.shields.io/badge/status-experimental-orange" alt="Experimental">
</p>

## Contenido

- [Inicio rápido: configurar el coreano en Devin Desktop en Windows](#inicio-rápido-configurar-el-coreano-en-devin-desktop-en-windows)
- [Instalación avanzada: indicar la ruta de la CLI con install.ps1](#instalación-avanzada-indicar-la-ruta-de-la-cli-con-installps1)
- [Desarrollo de traducciones al coreano para la interfaz propia de Devin](#desarrollo-de-traducciones-al-coreano-para-la-interfaz-propia-de-devin)
  - [1. Analizar los recursos instalados](#1-analizar-los-recursos-instalados)
  - [2. Mapeo de traducción y compilación del paquete de idioma](#2-mapeo-de-traducción-y-compilación-del-paquete-de-idioma)
  - [3. Instalar un VSIX propio](#3-instalar-un-vsix-propio)
- [Estructura de archivos](#estructura-de-archivos)
- [Pruebas](#pruebas)
- [Limitaciones conocidas](#limitaciones-conocidas)

## Inicio rápido: configurar el coreano en Devin Desktop en Windows

[Descargue el ZIP](https://github.com/homesweetlove/devin_kr/archive/refs/heads/main.zip), extráigalo y **haga doble clic en `start.cmd`**.

1. Elija `1` en el menú para intentar instalar el paquete de idioma coreano de Microsoft.
2. En Devin Desktop, abra `Ctrl+Shift+P` → `Configure Display Language` → seleccione coreano (`ko`) y reinicie.
3. Para quitar el paquete de idioma, primero cambie el idioma de visualización a inglés y luego elija `2` en el mismo menú.

Desde la línea de comandos puede ejecutarlo directamente sin el menú. Puede pasar la carpeta de instalación de Devin como segundo argumento.

```bat
start.cmd --install
start.cmd --remove
start.cmd --install "C:\path\to\Devin"
```

- Una instalación o eliminación normal no requiere Python ni Node.js.
- `start.cmd` busca la CLI de Devin en las carpetas siguientes y usa de forma preferente `bin\devin-desktop.cmd` (confirmado en una instalación de Devin Desktop 1.126.0).
  - `%LOCALAPPDATA%\Programs\Devin`, `%LOCALAPPDATA%\Programs\Devin Desktop`, `%LOCALAPPDATA%\Devin`
  - `%ProgramFiles%\Devin`, `%ProgramFiles%\Devin Desktop`, `%ProgramFiles(x86)%\Devin`
- Si no se encuentra la CLI, busque **Microsoft Korean Language Pack** en Extensions de Devin Desktop e instálelo usted mismo, o use el método avanzado de abajo.

## Instalación avanzada: indicar la ruta de la CLI con install.ps1

Instale o quite el paquete de idioma indicando usted mismo la ruta de la CLI de Devin.

```powershell
# 설치
.\install.ps1 -Cli 'C:\path\to\devin.cmd'

# 제거 (먼저 표시 언어를 en으로 변경)
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Remove
```

Después de la instalación, seleccione `ko` en `Configure Display Language` y reinicie.

## Desarrollo de traducciones al coreano para la interfaz propia de Devin

El paquete de idioma coreano de Microsoft traduce la interfaz basada en VS Code. Para cambiar también las pantallas propias de Devin al coreano, hay que identificar los ID y las claves NLS de las extensiones integradas reales y crear un mapeo de traducción.

```mermaid
flowchart LR
  A["scan.cmd / discover.py<br/>확장 ID · package.nls.json"] --> C["mapping.json 작성"]
  B["core-scan.cmd / core_scan.py<br/>코어 NLS 문자열"] --> C
  C --> D["build.py<br/>확장 소스 생성"]
  D --> E["vsce package<br/>devin-kr VSIX"]
  E --> F["install.ps1 -Vsix<br/>Devin에 설치"]
```

### 1. Analizar los recursos instalados

En Windows, ejecute `scan.cmd`, o ejecute lo siguiente con Python 3.9 o posterior.

```powershell
python discover.py --root 'C:\path\to\Devin' --output devin-scan.json
```

- En `--root`, indique la carpeta de instalación real que contiene `resources/app`. Si se omite, el script busca las rutas de instalación habituales de Windows y la información de instalación registrada en el registro.
- Los informes existentes no se sobrescriben, así que al volver a ejecutarlo indique otro archivo de salida.
- El informe incluye los ID de extensión, las cadenas de `package.nls.json` y `l10n/bundle.l10n.json`, y una lista de recursos del núcleo (`nls.keys.json`, `nls.messages.json`, `nls.metadata.json`). Los recursos que no se pudieron leer o que quedan fuera del alcance permitido se registran en `warnings`.

Para encontrar las claves de traducción de las pantallas propias de Devin, ejecute también `core-scan.cmd`.

```powershell
python core_scan.py --root 'C:\path\to\Devin' --match devin --match cognition
```

`core_scan.py` contrasta las claves por módulo del NLS del núcleo con el arreglo de mensajes, y escribe los módulos, claves y mensajes que contienen los términos de búsqueda en un JSON aparte con marca de tiempo. Si se omite `--match`, busca `devin`, `cognition` y `windsurf`. Si se encuentran varias instalaciones del núcleo, debe indicar una con `--root`.

> Ambos análisis son de solo lectura y no modifican los recursos originales de la aplicación. Los informes pueden contener rutas locales y cadenas de la aplicación instalada, así que no los suba a un repositorio público. (`.gitignore` excluye `devin-scan*.json` y `devin-core-scan*.json`.)

### 2. Mapeo de traducción y compilación del paquete de idioma

`build.py` convierte un mapeo de traducción en el código fuente de una extensión de paquete de idioma compatible con VS Code (`homesweetlove.devin-kr`, versión 0.1.0). Escriba las claves confirmadas en el informe con la misma estructura que [`mapping.example.json`](mapping.example.json). Las claves del archivo de ejemplo no son claves reales de Devin.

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

- `--scan-report` es opcional. Contrasta los ID de extensión, las claves del módulo `package` y los marcadores numéricos (`{0}` y similares) con un informe de una sola instalación. Los módulos en tiempo de ejecución y las cadenas del núcleo no se validan con esta opción.
- Si la carpeta de salida ya existe, el comando falla sin sobrescribirla.
- El empaquetado VSIX requiere Node.js (`npx`).

### 3. Instalar un VSIX propio

Ejecute esto desde la raíz del repositorio. Instale solo un VSIX de confianza y ajuste la ruta al nombre real del archivo de salida.

```powershell
# 설치
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Vsix '.\out\devin-kr-0.1.0.vsix'

# 제거 (자체 제작 확장 homesweetlove.devin-kr만 대상)
.\install.ps1 -Cli 'C:\path\to\devin.cmd' -Custom -Remove
```

Antes de quitarlo, vuelva a poner el idioma de visualización en inglés.

## Estructura de archivos

| Archivo | Función |
| --- | --- |
| [`start.cmd`](start.cmd) | Instalar o quitar el paquete de idioma coreano de Microsoft desde el menú de doble clic o con `--install` / `--remove` |
| [`install.ps1`](install.ps1) | Instalar o quitar un paquete de idioma o un VSIX propio indicando la ruta de la CLI |
| [`scan.cmd`](scan.cmd) / [`discover.py`](discover.py) | Recoger, en solo lectura, las cadenas de extensión y la lista de recursos del núcleo de una instalación de Devin |
| [`core-scan.cmd`](core-scan.cmd) / [`core_scan.py`](core_scan.py) | Extraer del NLS del núcleo las cadenas relacionadas con los términos de búsqueda |
| [`build.py`](build.py) | Convertir un mapeo de traducción en el código fuente de una extensión de paquete de idioma compatible con VS Code |
| [`mapping.example.json`](mapping.example.json) | Ejemplo del formato del mapeo de traducción |

## Pruebas

```powershell
python -m unittest discover -v
powershell -NoProfile -File test_install.ps1
```

GitHub Actions ejecuta pruebas unitarias con Python 3.9 y 3.14 en Windows y Ubuntu 24.04, y ejecuta en Windows las comprobaciones de CLI simulada de `test_install.ps1`.

## Limitaciones conocidas

- Este es un proyecto experimental no oficial.
- La traducción de las pantallas propias de Devin aún no está terminada, y la instalación y aplicación reales del paquete de idioma todavía requieren más pruebas.
- No se ha verificado la aplicación real de un paquete de traducción del núcleo en Devin.
- No se ha confirmado en Devin la prioridad ni si hay conflictos cuando se instalan juntos el paquete de idioma coreano de Microsoft y un paquete de idioma propio. Al probar, use solo un paquete de idioma a la vez.
