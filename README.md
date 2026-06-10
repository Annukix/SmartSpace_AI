# SmartSpace AI

SmartSpace AI is a Windows desktop app for disk scanning, duplicate detection, large file analysis, safe cleanup planning, folder organization, and optional local AI recommendations.

## Run from source

```powershell
cd smartspace_ai_full_fixed
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m smartspace_ai
```

## Optional AI model

The app works without AI. To enable local AI:

```powershell
python download_model.py
```

The model is downloaded into `models/`.

## Build EXE

```powershell
.\build_exe.bat
```

Output:

```text
dist\SmartSpaceAI\SmartSpaceAI.exe
dist\download_model.exe
```

## Build installer

Install Inno Setup, open:

```text
installer\SmartSpaceAI.iss
```

Then press **Compile**.

The installer includes a checkbox:

```text
Install AI features
```

If checked, it runs `download_model.exe` after setup.


## Duplicate deletion

The Duplicates tab now includes:

- Move Selected Duplicate Groups to Recycle Bin
- Move All Duplicate Copies to Recycle Bin

SmartSpace AI keeps one file from every duplicate group and moves only the extra copies to the Windows Recycle Bin. It does not permanently delete duplicates.
