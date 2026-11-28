"""duviz 私有内嵌的 CJK 终端排版原语。

让含中文/日文/韩文与 emoji 的文本在等宽终端里真正对齐::

    from duviz._vendor.cjktable import table, bars, width, pad, truncate

    print(table(
        ["商品", "数量", "单价"],
        [["键盘", 99, 514.32], ["显示器", 7, 1299]],
    ))
"""

from duviz._vendor.cjktable.core import char_width, pad, truncate, width
from duviz._vendor.cjktable.render import bars, table

__version__ = "0.1.0"

__all__ = [
    "bars",
    "char_width",
    "pad",
    "table",
    "truncate",
    "width",
    "__version__",
]
