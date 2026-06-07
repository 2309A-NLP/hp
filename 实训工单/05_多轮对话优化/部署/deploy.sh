#!/bin/bash
cd "$(dirname "$0")/.."
pip install pymupdf pymilvus requests
python 研发/multi_turn_demo.py
