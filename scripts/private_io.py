"""Bounded snapshots and exclusive private outputs for explicit offline imports."""
import json
import os
from pathlib import Path
import stat

ROOT = Path(__file__).resolve().parents[1]


def _pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def open_directory(path):
    """Open each path component without following symlinks."""
    path = Path(os.path.abspath(path))
    if os.open not in os.supports_dir_fd or not hasattr(os, "O_NOFOLLOW"):
        raise ValueError("Geometry import requires non-following directory file descriptors")
    fd = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for component in path.parts[1:]:
            child = os.open(component, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = child
        return fd
    except BaseException:
        os.close(fd)
        raise


def read_regular(path, limit):
    """Read a bounded immutable snapshot through non-symlink path components."""
    path = Path(os.path.abspath(path))
    parent = open_directory(path.parent)
    try:
        fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        try:
            before = os.fstat(fd)
            if not stat.S_ISREG(before.st_mode) or before.st_size > limit:
                raise ValueError("Input must be a bounded regular file")
            with os.fdopen(fd, "rb", closefd=False) as handle:
                content = handle.read(limit + 1)
            after = os.fstat(fd)
            if len(content) > limit or (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (
                    after.st_size, after.st_mtime_ns, after.st_ctime_ns):
                raise ValueError("Input changed or exceeded its size limit")
            return content
        finally:
            os.close(fd)
    finally:
        os.close(parent)


def load_json(data):
    def reject_constant(value):
        raise ValueError(f"Nonfinite JSON number: {value}")
    return json.loads(data, object_pairs_hook=_pairs, parse_constant=reject_constant)


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def write_outputs(output, outputs):
    if not outputs or any(not isinstance(name, str) or name in (".", "..") or Path(name).name != name or "/" in name or "\\" in name for name in outputs):
        raise ValueError("Output names must be simple filenames")
    output = Path(os.path.abspath(output))
    if output == ROOT or ROOT in output.parents:
        raise ValueError("Geometry output must stay outside the source checkout")
    parent_fd = open_directory(output.parent)
    try:
        # Exclusive creation preserves every existing output, including empty folders.
        os.mkdir(output.name, mode=0o700, dir_fd=parent_fd)
        output_fd = os.open(output.name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                            dir_fd=parent_fd)
        identity = os.fstat(output_fd)
        created = []
        try:
            for name, data in outputs.items():
                fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                             0o600, dir_fd=output_fd)
                created.append(name)
                with os.fdopen(fd, "wb") as handle:
                    handle.write(data)
        except BaseException:
            for name in created:
                os.unlink(name, dir_fd=output_fd)
            current = os.stat(output.name, dir_fd=parent_fd, follow_symlinks=False)
            if (current.st_dev, current.st_ino) == (identity.st_dev, identity.st_ino):
                os.rmdir(output.name, dir_fd=parent_fd)
            raise
        finally:
            os.close(output_fd)
    finally:
        os.close(parent_fd)
