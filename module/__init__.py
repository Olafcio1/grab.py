from typing import Callable, TypeVar

__all__ = ("Function", "Annotation", "is_debug", "DEBUG", "get_pip_list", "get_module_name", "shell", "Grab", "Ignore", "copy_to_venv", "copy_self_to_venv",)

Function = TypeVar('T', bound=Callable)
Annotation = Callable[[Function], Function]

piplist = None

DEBUG = False
_debug_inited = False

def is_debug():
  global DEBUG, _debug_inited

  if not _debug_inited:
    if not DEBUG:
      import sys
      import os

      DEBUG = ("--grab-debug" in sys.argv) or (os.environ.get("GRABDEBUG", "") != "")

    _debug_inited = True

  return DEBUG

def get_pip_list():
  global piplist
  if piplist is not None:
    return piplist

  import subprocess
  import sys
  import os

  lines = subprocess.run([sys.executable, "-m", "pip", "--disable-pip-version-check", "freeze"], stdout=subprocess.PIPE, text=True, env={
    **os.environ,
    "PYTHONUSERBASE": "venv"
  }).stdout.splitlines()

  piplist = [line.split("==")[0].split(" @")[0] for line in lines]
  return piplist

def Ignore(func: Function) -> Function:
  func.__Grab_ignore__ = True
  return func

def Grab(**kwargs) -> Annotation:
  if (
    not ('repository' in kwargs and 'commit' in kwargs) and
    not ('pip' in kwargs)
  ):
    raise TypeError("Grab(...) has 2 overloads:\n - @Grab(repository = '...', commit = '...')\n - @Grab(pip = '...')\nYou provided keyword arguments: %r" % kwargs)

  def gen(func: Function) -> Function:
    nonlocal kwargs

    installed = False

    if 'repository' in kwargs:
      repository = kwargs['repository']
      commit = kwargs['commit']

      def install():
        nonlocal repository, commit

        # importing deferred as they may break in global site
        import os
        import sys

        from io import BytesIO
        from zipfile import ZipFile
        from urllib.request import urlopen

        modules = os.path.abspath(".venv/modules")
        if modules not in sys.path:
          sys.path.insert(2, modules)

        module = repository.split("/")[-1].replace("/", ".")
        dest = modules + "/" + module

        if not os.path.isdir(dest):
          os.makedirs(dest)

          http_response = urlopen(f"https://github.com/{repository}/archive/%s.zip" % commit)

          with ZipFile(BytesIO(http_response.read())) as zipfile:
            for file in zipfile.infolist():
              if '/' in file.filename:
                file.filename = file.filename.partition("/")[2]

                if file.filename:
                  zipfile.extract(file, path=dest)

          grabsetup = dest + "/__grab__.py"
          if os.path.isfile(grabsetup):
            with open(grabsetup) as f:
              script = f.read()

            store = {}
            exec(compile(script, grabsetup, 'exec'), {}, store)

            if "__module__" not in store:
              print(f"[Grab] [!] Module '{module}' contains __grab__.py file, doesn't declare __module__'")
            elif not isinstance(store['__module__'], dict) or 'name' not in store['__module__']:
              print(f"[Grab] [!] Module '{module}' contains __grab__.py file, has corrupted __module__'")
            else:
              module = store['__module__']['name']

            if os.name == 'nt':
              import subprocess
              # 'C:\\Windows\\System32\cmd.exe', '/c', 
              subprocess.run(['mklink', '/J', (modules + "/" + module).replace("/", "\\"), dest.replace("/", "\\")], shell=True, stdout=subprocess.DEVNULL)
            else:
              os.link(dest, modules + "/" + module)

          print(f"[Grab] Provided module '{module}'")

    else:
      pip = kwargs['pip']

      def install():
        nonlocal pip

        array = get_pip_list()

        if pip in array:  return
        else:             array.append(pip)

        import subprocess
        import sys
        import os

        if is_debug():
          print( "Installing: " + pip )

        text = subprocess.run([sys.executable, "-m", "pip", "--disable-pip-version-check", "install", "--user", pip, "--ignore-installed", "--no-input", "--no-warn-script-location"], env={
          **os.environ,
          "PYTHONUSERBASE": "venv"
        }, stdout=subprocess.STDOUT if DEBUG else subprocess.PIPE, text=True).stdout

        if f"Succesfully installed {pip}" in text:
          print(f"[Grab] Provided module '{module}'")

        sitePackages = "venv\\site-packages\\" + sys.prefix.rpartition("\\")[2].rpartition("/")[2]
        sitePackages = os.path.abspath(sitePackages)

        if sitePackages not in sys.path:
          sys.path.insert(2, sitePackages)

    if func.__name__ == 'install' and not hasattr(func, '__Grab_ignore__'):
      install()
      return func

    def wrap(*args, **kwargs):
      nonlocal func, installed

      if not installed:
        installed = True
        install()

      return func(*args, **kwargs)

    return wrap

  return gen

def getmodulename(path: str) -> str:
  import os

  grabsetup = path + "/__grab__.py"
  if os.path.isfile(grabsetup):
    with open(grabsetup) as f:
      script = f.read()

    store = {}
    exec(compile(script, grabsetup, 'exec'), {}, store)

    if "__module__" not in store:
      return path
    elif not isinstance(store['__module__'], dict) or 'name' not in store['__module__']:
      return path
    else:
      return store['__module__']['name']

from typing import Any

def shell(globals: dict[str, Any]) -> None:
  import traceback

  locals = {}
  globals = globals.copy()

  while True:
    try:
      try:
        text = input('>>> ')
      except ValueError:
        break

      try:
        val = eval(compile(text, '<input>', 'eval'), globals, locals)
      except:
        broken = True
      else:
        broken = False

      if broken:
        val = exec(compile(text, '<input>', 'exec'), globals, locals)

      if val is not None:
        print(val)
    except KeyboardInterrupt:
      print("\nKeyboardInterrupt")
    except SystemExit:
      break
    except BaseException as e:
      exc = traceback.format_exception(e)

      print(exc[0], end='')
      print("".join(exc[2:]), end='')

def copy_to_venv(module_name: str, *, output: str = 'venv/modules'):
  import importlib.util
  import shutil
  import os

  module = importlib.util.find_spec(module_name)
  if module is None:
    raise Exception("Module '%s' not found; cannot copy to venv" % module_name)

  for path in module.submodule_search_locations[::-1]:
    shutil.copytree(path, output + '/' + module_name + '/', dirs_exist_ok=True)
  else:
    os.makedirs(output, exist_ok=True)

    shutil.copy(module.origin, output + '/' + os.path.basename(module.origin))

def copy_self_to_venv(output: str = 'venv/isolated'):
  import shutil
  import os

  shutil.copytree(os.path.dirname(__file__), output + '/grab', dirs_exist_ok=True)
