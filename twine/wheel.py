# Copyright 2013 Donald Stufft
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
from __future__ import absolute_import, division, print_function
from __future__ import unicode_literals

import os
import re
import zipfile

try:
    from StringIO import StringIO
except ImportError:
    from _io import StringIO

from pkginfo import distribution
from pkginfo.distribution import Distribution

# Monkeypatch Metadata 2.0 support
distribution.HEADER_ATTRS_2_0 = distribution.HEADER_ATTRS_1_2
distribution.HEADER_ATTRS.update({"2.0": distribution.HEADER_ATTRS_2_0})


wheel_file_re = re.compile(
    r"""^(?P<namever>(?P<name>.+?)(-(?P<ver>\d.+?))?)
        ((-(?P<build>\d.*?))?-(?P<pyver>.+?)-(?P<abi>.+?)-(?P<plat>.+?)
        \.whl|\.dist-info)$""",
    re.VERBOSE)


class Wheel(Distribution):

    def __init__(self, filename, metadata_version=None):
        """TODO: Implement this function"""
        self.filename = filename
        
        # Parse the wheel filename using the regex
        match = wheel_file_re.match(os.path.basename(filename))
        if not match:
            raise ValueError("Invalid wheel filename: {}".format(filename))
        
        self.name = match.group('name')
        self.version = match.group('ver')
        self.build = match.group('build')
        self.pyver = match.group('pyver')
        self.abi = match.group('abi')
        self.plat = match.group('plat')
        
        super(Wheel, self).__init__(metadata_version=metadata_version)

    @property
    def py_version(self):
        """TODO: Implement this function"""
        return self.pyver

    def read(self):
        """TODO: Implement this function"""
        with zipfile.ZipFile(self.filename, 'r') as zf:
            # Find the .dist-info directory
            dist_info_dir = None
            for name in zf.namelist():
                if name.endswith('.dist-info/'):
                    dist_info_dir = name
                    break
            
            if not dist_info_dir:
                # Try without trailing slash
                for name in zf.namelist():
                    if '.dist-info/' in name:
                        dist_info_dir = name.split('.dist-info/')[0] + '.dist-info/'
                        break
            
            if not dist_info_dir:
                raise ValueError("No .dist-info directory found in wheel")
            
            # Read the METADATA file
            metadata_path = dist_info_dir + 'METADATA'
            if metadata_path in zf.namelist():
                return zf.read(metadata_path)
            else:
                # Try alternative names
                for name in zf.namelist():
                    if name.startswith(dist_info_dir) and name.endswith('METADATA'):
                        return zf.read(name)
                
                raise ValueError("No METADATA file found in .dist-info directory")

    def parse(self, data):
        """TODO: Implement this function"""
        if isinstance(data, bytes):
            data = data.decode('utf-8')
        
        # Use StringIO to create a file-like object from the string data
        fp = StringIO(data)
        
        # Call the parent class's parse method
        return super(Wheel, self).parse(fp)
