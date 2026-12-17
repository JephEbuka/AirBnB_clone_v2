#!/usr/bin/python3
"""Fabric script that distributes an archive to the web servers."""
from fabric.api import env, put, run
import os

env.hosts = ['3.11.13.117', '16.61.141.98']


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
        run("mv {0}web_static/* {0}".format(release))
        run("rm -rf {}web_static".format(release))
        run("rm -rf /data/web_static/current")
        run("ln -s {} /data/web_static/current".format(release))
        print("New version deployed!")
        return True
    except Exception:
        return False
