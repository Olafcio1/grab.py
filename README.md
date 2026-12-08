<div align="center">

# grab.py

virtualized workspace framework

</div>

<br/>

**🧩 Quickstart:** See [Wiki - Making a grab.py project](https://github.com/Olafcio1/grab.py/wiki/Making-a-grab.py-project).

<br/>

## Fetching dependencies
grab.py allows you to fetch dependencies from any source, including PIP and GitHub.<br/>
You can follow standard conventions, or use the `@Grab` method.

Per script:
```python
@Grab(repository = "Olafcio1/powershell.py", commit = "1.0")
@Grab(pip = "webview")
def install():
  ...  # (literal)

# your script
```

Per method:
```python
@Grab(repository = "Olafcio1/powershell.py", commit = "1.0")
@Grab(pip = "webview")
def yourMethod():
  # your method
```

<br/>

## Virtual environments
grab.py includes its own virtual environment setup.<br/>
If you want to fully isolate your project, use:
- `python -m grab run-isolated [script]` to run your script (e.g. `.` / `main.py`);
- `python -m grab run-isolated -c [command]` to run your inline script;
- `python -m grab add-isolated [module]` to copy an installed pip module to your current-dir virtual environment.
