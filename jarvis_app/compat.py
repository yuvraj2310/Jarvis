from __future__ import annotations

import sys


def ensure_distutils_compat() -> None:
    try:
        import distutils  # type: ignore  # noqa: F401
    except ModuleNotFoundError:
        try:
            import setuptools._distutils as _distutils  # type: ignore
            import setuptools._distutils.version as _distutils_version  # type: ignore

            sys.modules["distutils"] = _distutils
            sys.modules["distutils.version"] = _distutils_version
        except Exception:
            pass
