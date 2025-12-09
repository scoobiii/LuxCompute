#!/usr/bin/env bash
python3 src/luxil/translator.py examples/split_merge.lux > /tmp/split_merge.json
python3 src/phasor_runtime/interference_engine.py /tmp/split_merge.json
