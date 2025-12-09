#!/usr/bin/env bash
python3 src/luxil/translator.py examples/hello_world.lux > /tmp/hello.luxil.json
python3 src/phasor_runtime/interference_engine.py /tmp/hello.luxil.json
