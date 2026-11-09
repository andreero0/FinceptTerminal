#!/bin/bash
# Build only the coordinated QtGui/Cocoa repair and their build dependencies.
# Does not install a runtime or replace an app. Keep build concurrency bounded.
set -euo pipefail
if [ "$#" -ne 2 ]; then
  echo 'Usage: build-runtime.sh EXTRACTED_QTBASE_6_8_3 BUILD_DIRECTORY' >&2
  exit 2
fi
recipe_dir="$(cd "$(dirname "$0")" && pwd)"
qt_source="$(cd "$1" && pwd)"
mkdir -p "$2"
qt_build="$(cd "$2" && pwd)"
python3 "$recipe_dir/../../patches/qt-6.8.3/apply.py" --source "$qt_source" --verify
cmake -S "$qt_source" -B "$qt_build" -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=arm64 \
  -DCMAKE_OSX_DEPLOYMENT_TARGET=12.0 -DCMAKE_INSTALL_PREFIX="$qt_build/install" \
  -DCMAKE_PROJECT_INCLUDE="$recipe_dir/modern-opengl.cmake" \
  -DCMAKE_C_FLAGS='-include arm_acle.h' -DCMAKE_CXX_FLAGS='-include arm_acle.h' \
  -DCMAKE_OBJC_FLAGS='-include arm_acle.h' -DCMAKE_OBJCXX_FLAGS='-include arm_acle.h' \
  -DQT_BUILD_TESTS=OFF -DQT_BUILD_EXAMPLES=OFF -DQT_BUILD_BENCHMARKS=OFF \
  -DFEATURE_framework=ON -DINPUT_opengl=desktop \
  -DFEATURE_sql_mysql=OFF -DFEATURE_sql_odbc=OFF -DFEATURE_sql_psql=OFF \
  -DFEATURE_sql_oci=OFF -DFEATURE_sql_db2=OFF -DFEATURE_sql_ibase=OFF
cmake --build "$qt_build" --target Gui QCocoaIntegrationPlugin --parallel 2
