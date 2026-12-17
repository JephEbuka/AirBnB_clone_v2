#!/usr/bin/python3
"""Fabric script that generates a .tgz archive from web_static."""
from datetime import datetime
from fabric.api import local
import os


def do_pack():
    """Create a .tgz archive of web_static in the versions folder.

    Returns the archive path on success, otherwise None.
    """
    try:
        if not os.path.isdir("versions"):
            local("mkdir -p versions")
        date = datetime.now().strftime("%Y%m%d%H%M%S")
        archive_path = "versions/web_static_{}.tgz".format(date)
        print("Packing web_static to {}".format(archive_path))
        result = local("tar -cvzf {} web_static".format(archive_path))
        if result.failed:
            return None
        size = os.path.getsize(archive_path)
        print("web_static packed: {} -> {}Bytes".format(archive_path, size))
        return archive_path
    except Exception:
        return None
