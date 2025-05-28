#!/bin/bash
source /home/raspberrypi/env_capteurs/bin/activate
pip install scipy
export PYTHONPATH=$(pwd)
python -m scripts.main