#!/bin/sh
# चार भाषाएँ, एक इंजन: C (दुनिया, लोग, रस) + C++ (फ़िज़िक्स) + Rust (ट्रैफ़िक) -> engine.wasm
set -e
cd "$(dirname "$0")/src"
F="--target=wasm32 -O3 -ffast-math -fno-builtin -nostdlib -msimd128 -mbulk-memory -w"
clang $F -c engine.c -o /tmp/engine.o
clang++ $F -fno-exceptions -fno-rtti -c bhautik.cpp -o /tmp/bhautik.o
RUSTC_BOOTSTRAP=1 rustc --edition 2021 --crate-type lib --emit obj -O -C panic=abort --target wasm32-unknown-unknown --extern core=${RS:-./rs}/libcore.rlib -L ${RS:-./rs} yatayat.rs -o /tmp/yatayat.o
wasm-ld --no-entry --allow-undefined --export=trInit --export=trOut --export=trTake --export=trGreen --export=trStep --max-memory=1073741824 -z stack-size=1048576 /tmp/engine.o /tmp/bhautik.o /tmp/yatayat.o ${RS:-./rs}/libcore.rlib --gc-sections -o ../engine.wasm
ls -la ../engine.wasm
