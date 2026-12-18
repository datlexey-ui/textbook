#!/usr/bin/env bash
# Cloud (Ubuntu 24.04) toolchain install. Verified 2026-12-18 in a Claude Code cloud container.
set -euo pipefail
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq prusa-slicer xvfb admesh git cmake
pip install --break-system-packages -q build123d trimesh manifold3d numpy-stl matplotlib scipy rtree shapely networkx

# OpenSCAD: apt ships 2021.01 (too old for modern libs like Gridfinity/BOSL2).
# Build current master with the Manifold backend, headless (~25 min on 4 cores).
if ! command -v openscad >/dev/null || openscad --version 2>&1 | grep -q 2021; then
  sudo mkdir -p /opt/src && sudo chown "$USER" /opt/src
  [ -d /opt/src/openscad ] || git clone -q --depth 1 --recurse-submodules --shallow-submodules https://github.com/openscad/openscad.git /opt/src/openscad
  cd /opt/src/openscad
  sudo ./scripts/uni-get-dependencies.sh >/dev/null
  cmake -B build -DCMAKE_BUILD_TYPE=Release -DEXPERIMENTAL=ON -DENABLE_TESTS=OFF \
        -DUSE_BUILTIN_MANIFOLD=ON -DENABLE_GUI=OFF -DHEADLESS=ON >/dev/null
  cmake --build build -j"$(nproc)"
  sudo install -m755 build/openscad /usr/local/bin/openscad
fi
openscad --version; prusa-slicer --help | head -1
python3 -c "import build123d, trimesh, manifold3d; print('python CAD ok')"
