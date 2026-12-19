#!/bin/bash
# Builds classic_export with MSYS2 (UCRT64, or MinGW64 where it is still installed); ENet, and ALURE where MSYS2 has none,
# come from the engine source (windows/):
#   C:\msys64\usr\bin\bash.exe -lc "/c/Projekte/machines/tools/classic-export/build.sh /c/Projekte/nightdivestudio/machines"
set -e
# The MSYS2 tree: UCRT64 if its gcc is installed, else MinGW64. MSYS2 dropped SDL2_image from MinGW64 in
# December 2026, so new setups (and CI) use UCRT64; an older MinGW64 install that still has it keeps working.
TREE=/ucrt64; [ -x $TREE/bin/gcc.exe ] || TREE=/mingw64
export PATH=$TREE/bin:$PATH
SOURCE="${1:?path to the original engine source}"
# ALURE: MSYS2's own (mingw-w64-ucrt-x86_64-alure) where installed. The engine's static libALURE32 was built against an
# older C++ runtime and no longer links with UCRT64's GCC ("undefined reference to std::istream::seekg(std::fpos<int>)").
ALURE_INC="$SOURCE/windows/include/AL"; ALURE_LIB="$SOURCE/windows/lib64/libALURE32-static.a"
if [ -f $TREE/lib/libALURE32.dll.a ]; then ALURE_INC=$TREE/include/AL; ALURE_LIB=$TREE/lib/libALURE32.dll.a; fi
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$HERE/build"
cd "$HERE/build"
cmake -G Ninja "$HERE" -DCMAKE_BUILD_TYPE=Release -DMACHINES_SOURCE="$SOURCE" -DDEV_BUILD=OFF \
  -DENET_INCLUDE_DIRS="$SOURCE/windows/include" -DENET_LIBRARY="$SOURCE/windows/lib64/libenet.dll.a" \
  -DALURE_INCLUDE_DIR="$ALURE_INC" -DALURE_LIBRARY="$ALURE_LIB" \
  > configure.log 2>&1 \
  || { tail -30 configure.log; exit 1; }
ninja classic_export > build.log 2>&1 || { grep -E ': error|undefined reference' build.log | sort -u | head -40; exit 1; }
echo "built $HERE/build/classic_export.exe"
