import os
import sys
import subprocess
import importlib.util

def ask(text):
  if "-auto" in sys.argv:
    return True
  else:
    return input(text).startswith('y')

if importlib.util.find_spec('colorama') is None:
  try:
    if not ask("[!] grab.py requires 'colorama' (from pip). Install (y/n)? "):
      raise Exception()
  except:
    print("\nAborting.")
    sys.exit(1)

  if "no such option" in subprocess.run([sys.executable, "-m", "pip", "--no-input", "--no-color", "--no-clean", "install", "colorama"], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True).stderr:
    subprocess.run([sys.executable, "-m", "pip", "--no-input", "--no-color", "install", "colorama"], stdout=subprocess.DEVNULL)

import colorama

colorama.just_fix_windows_console()

if "-auto" not in sys.argv:
  print("---------------------------------------------------------------------")
  print("Grab.py is a dependency management tool for Python."                        )
  print("To use it, installation is required. This will modify your Python stdlib.")
  print("Do you want to install (y/n)? "                                                                      )
  print("---------------------------------------------------------------------")

  CSI =  "\x1b["

  print(f"{CSI}2F",   end='')  # move 2 lines up
  print(f"{CSI}31G", end='')  # move 10 right

  try:
    if not input().startswith('y'):
      raise Exception()
  except:
    print("\n\nAborting.")
    sys.exit(1)
else:
  print("Running auto installation")

print()
print("--- patching stdlib ---")

#region installation
import site
import shutil

site_folder = site.getsitepackages()[-1]
legacy_path = site_folder + "/grab.py"

if os.path.isfile(legacy_path):
  os.rename(legacy_path, site_folder + "/-legacy-grab-.py")

shutil.copytree('module', site_folder + "/grab", dirs_exist_ok=True)

try:
  with open(site_folder + "/sitecustomize.py", "rb") as f:
    content = f.read()
except FileNotFoundError:
  content = b""

sep = b"\n# grab.py\n"

if sep in content:
  seploc = content.index(sep)
  content = content[:seploc].rstrip() + content[seploc + len(sep):].partition(b"\n")[2]

with open(site_folder + "/sitecustomize.py", "wb") as f:
  f.write(content)
  f.write(b"\n")
  f.write(sep)
  f.write(b"from grab import Ignore, Grab; import builtins; builtins.Ignore = Ignore; builtins.Grab = Grab")
  f.write(b"\n")
#endregion
