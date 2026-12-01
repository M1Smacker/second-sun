# T179: Petrova's name in Task Manager (Claude, 1 Dec 2026, 10:26 pm)

**PASS.** A small launcher, `Petrova.exe`, runs the same Python 3.12.10 and the same `.venv` inside itself. Nothing was installed, and no Python file or Petrova code was changed. Avast raised no alert that I saw.

| Check | Result |
|---|---|
| Same Python setup and arguments, with and without `-I -B` (`try_me.py info`) | the same |
| Work shared by 3 workers, no star data (`try_me.py pool`) | the same output |
| **Small real Petrova search** (`same_run.py`): 24 files of two T180 design stars that aren't in T174, both ways up, 2 workers | **exactly the same bytes** for python.exe, Petrova.exe and python.exe again (`d7e3df2c4eb69033`); some events were found |
| Name (`stop_test.ps1`) | the main job and its 3 workers have the process name `Petrova.exe`. The program's description is "Petrova" |
| Main job force-stopped | no workers left |

**Limits:** the search was small, and only one kind of Petrova job was tested. I checked the process names and the description, but **didn't look at Task Manager itself**. Windows may group the jobs or show them in another way. It doesn't have its own icon yet. The first python.exe run took longer, probably because the files had not been read yet. **This says nothing about speed.**

## Use
- Only for Petrova's own jobs, never for mono-cbp or other tools, and never for one that's already running. It runs script files only (`-c` and `-m` are refused).
- Use it like python.exe: `data\t179\Petrova.exe -B -X utf8 script.py ...`. It allows Python options such as `-I`.
- **Before a new kind of job uses it, or after any change to Python, the launcher or `petrova_boot.py`, run that kind of job both ways on a small sample first. If anything differs, use python.exe.** A frozen or sealed run needs this check written into its rules before it starts.
- The program isn't in Git. Build it with: `C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /nologo /platform:x64 /optimize /out:D:\second-sun\data\t179\Petrova.exe D:\second-sun\research\stage3\t179\Petrova.cs`
- If the main job stops for any reason, Windows stops its workers too. That is intended.
