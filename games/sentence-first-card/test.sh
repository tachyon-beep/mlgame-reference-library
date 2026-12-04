#!/bin/sh
# Sentence First: referee and web-table tests (standard library only).
set -e
cd "$(dirname "$0")"
python3 -m unittest discover -s tests -p "test_*.py"
