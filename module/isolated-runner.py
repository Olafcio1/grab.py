#
# [             part of grab.py            ]
# [ github.com/Olafcio1/grab.py ]
#

#
# This file is ran without site (-S).
# It bootstraps a virtual environment.
#

import os
import sys
import runpy

##------##
## UTIL ##
##------##

offset = 2

def appendPath(key: str):
  global offset

  if key not in sys.path:
    sys.path.insert(offset, key)
    offset += 1

##----------------##
## VENV PIP SITE ##
##----------------##

sitePackages = "venv\\site-packages\\" + sys.prefix.rpartition("\\")[2].rpartition("/")[2]
sitePackages = os.path.abspath(sitePackages)

appendPath(sitePackages)

##------------------##
## VENV MODULES ##
##------------------##

sitePackages = "venv\\modules"
sitePackages = os.path.abspath(sitePackages)

appendPath(sitePackages)

##-----------------------------##
## VENV ISOLATED MODULES ##
##-----------------------------##

sitePackages = "venv\\isolated"
sitePackages = os.path.abspath(sitePackages)

appendPath(sitePackages)

##------##
## RUN ##
##------##

del sys.path[0]   # site-packages\\grab

if sys.argv[1] == "-c":
  command = sys.argv[2]

  del sys.argv[2]
  del sys.argv[0]

  exec(command)
else:
  runpy.run_path(sys.argv[1], run_name='__main__')


#== Leaving it here just in case, but now that I solved the issue by 'del sys.path[0]'
#      I don't think this code piece should be kept here anymore

#import importlib
#module = importlib.import_module(sys.argv[1][:-1].replace("/", ".").replace("\\", "."))
#sys.modules['__main__'] = module

