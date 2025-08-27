# Copyright 2013 Tres Seaver
# Copyright 2015 Ian Cordasco
# This code was originally licensed under the Python Software Foudation
# License by Tres Seaver. In order to facilitate finding the metadata of
# installed packages, part of the most current implementation of the
# pkginfo.Installed class is reproduced here with bug fixes from
# https://bugs.launchpad.net/pkginfo/+bug/1437570.
import glob
import os
import sys
import warnings

import pkginfo


class Installed(pkginfo.Installed):

    def read(self):
        """Read and return the contents of the metadata file."""
        if self.metadata_path is None:
            return None
            
        try:
            with open(self.metadata_path, 'r', encoding='utf-8') as f:
                return f.read()
        except (IOError, OSError):
            return None
