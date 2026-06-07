#!/bin/bash
cd "$(dirname "$0")/.."
pip install pymupdf pymilvus requests
python 研发/hybrid_retrieval_demo.py
