# -*- coding: utf-8 -*-
from setuptools import setup, find_packages

version = "1.0.0"

setup(
    name="senaite.calibration",
    version=version,
    description="ISO 17025 Calibration module for SENAITE LIMS",
    long_description=open("README.rst").read(),
    classifiers=[
        "Framework :: Plone",
        "Framework :: Plone :: 5.2",
        "Programming Language :: Python",
        "Programming Language :: Python :: 2.7",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    keywords="",
    author="SENAITE Foundation",
    author_email="info@senaite.com",
    url="https://github.com/senaite/senaite.calibration",
    license="GPLv2",
    packages=find_packages("src", exclude=["ez_setup"]),
    package_dir={"": "src"},
    namespace_packages=["senaite"],
    include_package_data=True,
    zip_safe=False,
    install_requires=[
        "setuptools",
        "senaite.core",
        "plone.api",
    ],
    extras_require={
        "test": [
            "plone.app.testing",
        ]
    },
    entry_points="""
      [z3c.autoinclude.plugin]
      target = plone
    """,
)
