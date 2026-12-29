try:
    from importlib.metadata import PackageNotFoundError, version
except ImportError:  # Python 3.7 and older
    __version__ = 'unknown'
else:
    try:
        __version__ = version('paystack4python')
    except PackageNotFoundError:  # Running from a copy that is not installed
        __version__ = 'unknown'

__title__ = 'paystack4python'
__author__ = 'Gift Mwaiseghe'
__license__ = 'MIT'
__copyright__ = 'Copyright 2024. Gift Mwaiseghe'
