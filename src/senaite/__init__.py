# -*- coding: utf-8 -*-
# Namespace package __init__ for 'senaite'.
# Required by setuptools for Python 2.7 namespace packages.
try:
    __import__('pkg_resources').declare_namespace(__name__)
except ImportError:
    import pkgutil
    __path__ = pkgutil.extend_path(__path__, __name__)
