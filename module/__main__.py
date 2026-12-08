import os
import sys
import subprocess

from .__init__ import copy_self_to_venv, copy_to_venv

if len(sys.argv) >= 2:
  if sys.argv[1] == 'run-isolated':
    copy_self_to_venv()

    subprocess.run([sys.executable, "-S", os.path.dirname(__file__) + "/isolated-runner.py", *sys.argv[2:]], env={
      **os.environ,
      "PYTHONUSERBASE": "venv"
    }).stdout

    sys.exit()  # Incase no site, sys. required
  elif sys.argv[1] == 'add-isolated':
    copy_to_venv(sys.argv[1])

    sys.exit()

print()
print("grab | a virtualized, decentralized dependency management tool")
print("-----|--------------------------------------------------------")
print("                          Subcommands:")
print()
print(" > run-isolated [path]")
print(" | Runs Python with isolation to the current-dir .venv")
print()
print(" > add-isolated [module name]")
print(" | Copies the following module to the current-dir .venv")
print()
print("Running on Python %s" % sys.version.partition(" ")[0])
