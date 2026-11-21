"""支持 ``python -m duviz`` 直接运行。"""

import sys

from duviz.cli import main

if __name__ == "__main__":
    sys.exit(main())
