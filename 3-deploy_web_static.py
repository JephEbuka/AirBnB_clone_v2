#!/usr/bin/python3
"""Fabric script that creates and distributes an archive to the web servers."""
from datetime import datetime
from fabric.api import env, local, put, run
import os

env.hosts = ['3.11.13.117', '16.61.141.98']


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


def do_deploy(archive_path):
    """Upload an archive to the web servers and make it the live version.

    Returns True if every step succeeded, otherwise False.
    """
    if not os.path.exists(archive_path):
        return False
    try:
        file_name = os.path.basename(archive_path)
        name = file_name.split(".")[0]
        release = "/data/web_static/releases/{}/".format(name)

        put(archive_path, "/tmp/{}".format(file_name))
        run("mkdir -p {}".format(release))
        run("tar -xzf /tmp/{} -C {}".format(file_name, release))
        run("rm /tmp/{}".format(file_name))
        run("cp -r {0}web_static/* {0}".format(release))
        run("rm -rf {}web_static".format(release))
        run("rm -rf /data/web_static/current")
        run("ln -s {} /data/web_static/current".format(release))
        print("New version deployed!")
        return True
    except Exception:
        return False


def deploy():
    """Pack web_static and deploy it to the web servers."""
    archive_path = do_pack()
    if archive_path is None:
        return False
    return do_deploy(archive_path)
