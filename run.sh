#!/bin/sh
# Mac/Linux: sh run.sh   -> installs Flask, runs tests, starts the web app
cd "$(dirname "$0")"
python3 -m pip install -r requirements.txt && python3 -m unittest discover && python3 app.py
