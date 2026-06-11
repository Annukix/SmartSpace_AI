# SmartSpace AI

<p align="center">
  <img src="branding/image1.png" alt="SmartSpace AI Screenshot" width="800">
</p>

<p align="center">
  <a href="https://www.gnu.org/licenses/gpl-3.0">
    <img src="https://img.shields.io/badge/License-GPLv3-blue.svg" alt="GPLv3 License">
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54" alt="Python">
  <img src="https://img.shields.io/badge/Bash_Script-121011?style=for-the-badge&logo=gnu-bash&logoColor=white" alt="Bash Script">
</p>

---

> [!WARNING] 
> SmartSpace AI and its optional AI features may make mistakes. Always review recommendations before taking action. By using this software, you accept full responsibility for any changes made to your files. The developers are not liable for data loss, file corruption, or any damages resulting from the use of this application.

## Overview

**SmartSpace AI** is a Windows desktop application designed to help you analyze, organize, and clean up disk space safely.

It provides powerful tools for:

* Disk usage analysis
* Duplicate file detection
* Large file discovery
* Cleanup planning
* Folder organization
* Optional local AI-powered recommendations

The application is fully functional without AI. AI features are completely optional and can be installed at any time.

---

## Features

### Storage Analysis

* Scan entire drives or selected folders
* Visualize disk usage
* Identify storage-heavy directories
* Find large files quickly

### Duplicate Detection

* Detect duplicate files across folders and drives
* Review duplicate groups before taking action
* Safe duplicate cleanup using the Windows Recycle Bin

### Organization Tools

* Analyze folder structure
* Identify cluttered locations
* Receive organization suggestions

### Optional AI Assistance

* Local AI recommendations
* No cloud dependency required
* Can be installed during setup or later

---

## Screenshots

<p align="center">
  <img src="branding/image1.png" alt="SmartSpace AI Screenshot">
</p>

---

## AI Model Installation

AI functionality is optional.

You can install the AI model:

* During application setup
* Later using `download_model.exe`
* From source using `download_model.py`

Downloaded models are stored in:

```text
models/
```

The application works normally even if no AI model is installed.

---

## Running From Source

```powershell
git clone https://github.com/Annukix/SmartSpace_AI
cd smartspace_ai

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt

python -m smartspace_ai
```

---

## Building the Executable

```powershell
.\build_exe.bat
```

Generated files:

```text
dist\
├── SmartSpaceAI\
│   └── SmartSpaceAI.exe
└── download_model.exe
```

---

## Building the Installer

1. Install Inno Setup
2. Open:

```text
installer\SmartSpaceAI.iss
```

3. Click **Compile**

The installer includes an optional checkbox:

```text
Install AI features
```

When enabled, the installer automatically runs:

```text
download_model.exe
```

after installation.

---

## Duplicate File Cleanup

The **Duplicates** tab includes:

* Move Selected Duplicate Groups to Recycle Bin
* Move All Duplicate Copies to Recycle Bin

### Safety Behavior

For every duplicate group:

* One copy is always preserved
* Only additional copies are moved
* Files are sent to the Windows Recycle Bin
* No permanent deletion is performed

This allows files to be restored if needed.

---

## License

This project is licensed under the GNU General Public License v3.0 (GPLv3).

See the [LICENSE](LICENSE) file for details.
