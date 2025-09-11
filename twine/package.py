# Copyright 2015 Ian Cordasco
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
from __future__ import absolute_import, unicode_literals, print_function
import hashlib
import os
import subprocess

import pkginfo
import pkg_resources

from twine.wheel import Wheel
from twine.wininst import WinInst

DIST_TYPES = {
    "bdist_wheel": Wheel,
    "bdist_wininst": WinInst,
    "bdist_egg": pkginfo.BDist,
    "sdist": pkginfo.SDist,
}

DIST_EXTENSIONS = {
    ".whl": "bdist_wheel",
    ".exe": "bdist_wininst",
    ".egg": "bdist_egg",
    ".tar.bz2": "sdist",
    ".tar.gz": "sdist",
    ".zip": "sdist",
}


class PackageFile(object):
    def __init__(self, filename, comment, metadata, python_version, filetype):
        self.filename = filename
        self.basefilename = os.path.basename(filename)
        self.comment = comment
        self.metadata = metadata
        self.python_version = python_version
        self.filetype = filetype
        self.safe_name = pkg_resources.safe_name(metadata.name)
        self.signed_filename = self.filename + '.asc'
        self.gpg_signature = None

        md5_hash = hashlib.md5()
        sha2_hash = hashlib.sha256()
        with open(filename, "rb") as fp:
            content = fp.read(4096)
            while content:
                md5_hash.update(content)
                sha2_hash.update(content)
                content = fp.read(4096)

        self.md5_digest = md5_hash.hexdigest()
        self.sha2_digest = sha2_hash.hexdigest()

    @classmethod
    def from_filename(cls, filename, comment):
        # Extract the metadata from the package
        for ext, dtype in DIST_EXTENSIONS.items():
            if filename.endswith(ext):
                meta = DIST_TYPES[dtype](filename)
                break
        else:
            raise ValueError(
                "Unknown distribution format: '%s'" %
                os.path.basename(filename)
            )

        if dtype == "bdist_egg":
            pkgd = pkg_resources.Distribution.from_filename(filename)
            py_version = pkgd.py_version
        elif dtype == "bdist_wheel":
            py_version = meta.py_version
        elif dtype == "bdist_wininst":
            py_version = meta.py_version
        else:
            py_version = None

        return cls(filename, comment, meta, py_version, dtype)

    def metadata_dictionary(self):
        """TODO: Implement this function"""
        meta_dict = {
            # Basic package information
            "name": self.metadata.name,
            "version": self.metadata.version,
        
            # File information
            "filetype": self.filetype,
            "pyversion": self.python_version or "source",
        
            # File hashes
            "md5_digest": self.md5_digest,
            "sha256_digest": self.sha2_digest,
        
            # Optional comment
            "comment": self.comment or "",
        }
    
        # Add optional metadata fields if they exist
        if hasattr(self.metadata, 'summary') and self.metadata.summary:
            meta_dict["summary"] = self.metadata.summary
    
        if hasattr(self.metadata, 'home_page') and self.metadata.home_page:
            meta_dict["home_page"] = self.metadata.home_page
    
        if hasattr(self.metadata, 'author') and self.metadata.author:
            meta_dict["author"] = self.metadata.author
    
        if hasattr(self.metadata, 'author_email') and self.metadata.author_email:
            meta_dict["author_email"] = self.metadata.author_email
    
        if hasattr(self.metadata, 'maintainer') and self.metadata.maintainer:
            meta_dict["maintainer"] = self.metadata.maintainer
    
        if hasattr(self.metadata, 'maintainer_email') and self.metadata.maintainer_email:
            meta_dict["maintainer_email"] = self.metadata.maintainer_email
    
        if hasattr(self.metadata, 'license') and self.metadata.license:
            meta_dict["license"] = self.metadata.license
    
        if hasattr(self.metadata, 'description') and self.metadata.description:
            meta_dict["description"] = self.metadata.description
    
        if hasattr(self.metadata, 'keywords') and self.metadata.keywords:
            meta_dict["keywords"] = self.metadata.keywords
    
        if hasattr(self.metadata, 'platform') and self.metadata.platform:
            meta_dict["platform"] = self.metadata.platform
    
        if hasattr(self.metadata, 'classifiers') and self.metadata.classifiers:
            meta_dict["classifiers"] = self.metadata.classifiers
    
        if hasattr(self.metadata, 'download_url') and self.metadata.download_url:
            meta_dict["download_url"] = self.metadata.download_url
    
        if hasattr(self.metadata, 'supported_platform') and self.metadata.supported_platform:
            meta_dict["supported_platform"] = self.metadata.supported_platform
    
        # Add GPG signature if present
        if self.gpg_signature:
            meta_dict["gpg_signature"] = self.gpg_signature
    
        return meta_dict

    def sign(self, sign_with, identity):
        print("Signing {0}".format(self.basefilename))
        gpg_args = (sign_with, "--detach-sign")
        if identity:
            gpg_args += ("--local-user", identity)
        gpg_args += ("-a", self.filename)
        subprocess.check_call(gpg_args)

        with open(self.signed_filename, "rb") as gpg:
            self.pg_signature = (self.signed_filename, gpg.read())
