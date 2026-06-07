#!/bin/bash
cd "$(dirname "$0")/.."
pip install pymupdf pymilvus requests
python 研发/rag_qa_demo.py
