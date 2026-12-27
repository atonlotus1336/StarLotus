#!/usr/bin/env bash
# Inside unshare -Urnmpf. Never run directly as host root.
set -euo pipefail
read -r inside outside count < /proc/self/uid_map
[[ $inside == 0 && $outside != 0 && $count == 1 && $# == 3 ]]
box=$(realpath "$1")
env_dir=$(realpath "$2")
[[ $box == /tmp/* && $env_dir == /tmp/* && $3 == tests/* && $3 != *..* ]]
mount --make-rprivate /
mkdir "$box"/{usr,env,tmp,dev,etc}
for dir in bin sbin lib lib64; do ln -s "usr/$dir" "$box/$dir"; done
for sub in bin lib64 lib/python3.12 lib/x86_64-linux-gnu lib/locale share/zoneinfo; do
    mkdir -p "$box/usr/$sub"
    mount --bind "/usr/$sub" "$box/usr/$sub"
    mount -o remount,bind,ro,nosuid,nodev "$box/usr/$sub"
done
mount --bind "$env_dir" "$box/env"
mount -o remount,bind,ro,nosuid,nodev "$box/env"
mount -t tmpfs -o size=64m,nosuid,nodev tmpfs "$box/tmp"
for device in null urandom; do
    touch "$box/dev/$device"
    mount --bind "/dev/$device" "$box/dev/$device"
done
printf 'root:x:0:0:root:/tmp:/bin/sh\n' > "$box/etc/passwd"
ulimit -f 16384 -t 14 -v 800000 -n 160
cd "$box"
exec env -i PATH=/usr/bin:/bin HOME=/tmp LC_ALL=C.UTF-8 PYTHONDONTWRITEBYTECODE=1 \
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=/code/src:/code PYTHONHASHSEED=0 \
    /usr/sbin/chroot "$box" /usr/bin/setpriv --no-new-privs --bounding-set=-all \
    --inh-caps=-all --ambient-caps=-all /bin/bash -c \
    'cd /code && exec /env/bin/python -B -m pytest -q --rootdir=/code -c /dev/null -p no:cacheprovider --junitxml=/code/result.xml "$1"' _ "$3"
