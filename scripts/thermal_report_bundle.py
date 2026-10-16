"""Exclusive private report packages; separate bounds from the smaller figure writer."""
import os
from pathlib import Path, PurePosixPath

from private_io import ROOT, open_directory


def write_bundle(output, outputs, allowed):
    if set(outputs) != set(allowed) or not outputs or len(outputs) > 256:
        raise ValueError('Unexpected bundle inventory')
    total = 0
    for name, data in outputs.items():
        parts = PurePosixPath(name).parts
        if (not isinstance(name, str) or not parts or len(parts) > 8
                or name != '/'.join(parts) or any(p in ('.', '..', '/') for p in parts)
                or '\\' in name or not isinstance(data, bytes)):
            raise ValueError('Invalid bundle entry')
        total += len(data)
    if total > 128 * 1024 * 1024:
        raise ValueError('Bundle too large')
    parents = {str(parent) for name in outputs for parent in PurePosixPath(name).parents if str(parent) != '.'}
    if parents.intersection(outputs) or len(parents) + len(outputs) > 256:
        raise ValueError('Package entry count or prefix collision')
    output = Path(os.path.abspath(output))
    if output == ROOT or ROOT in output.parents:
        raise ValueError('Bundle must be outside source checkout')
    parent = open_directory(output.parent)
    directories = {}
    created = []

    def remember(owner, name, directory):
        info = os.stat(name, dir_fd=owner, follow_symlinks=False)
        created.append((owner, name, directory, info.st_dev, info.st_ino))

    try:
        os.mkdir(output.name, 0o700, dir_fd=parent)
        remember(parent, output.name, True)
        try:
            root = os.open(output.name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
            directories[()] = root
            for name, data in outputs.items():
                parts = PurePosixPath(name).parts
                for depth in range(1, len(parts)):
                    key = parts[:depth]
                    if key not in directories:
                        owner = directories[key[:-1]]
                        os.mkdir(key[-1], 0o700, dir_fd=owner)
                        remember(owner, key[-1], True)
                        directories[key] = os.open(key[-1], os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=owner)
                owner = directories[parts[:-1]]
                fd = os.open(parts[-1], os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=owner)
                info = os.fstat(fd)
                created.append((owner, parts[-1], False, info.st_dev, info.st_ino))
                with os.fdopen(fd, 'wb') as handle:
                    handle.write(data)
        except BaseException:
            # Never unlink a name replaced by another writer after our creation.
            for owner, name, directory, dev, ino in reversed(created):
                try:
                    current = os.stat(name, dir_fd=owner, follow_symlinks=False)
                    if (current.st_dev, current.st_ino) == (dev, ino):
                        (os.rmdir if directory else os.unlink)(name, dir_fd=owner)
                except (FileNotFoundError, OSError):
                    # Preserve any unexpected replacement or extra content.
                    pass
            raise
        finally:
            for fd in directories.values():
                os.close(fd)
    finally:
        os.close(parent)
