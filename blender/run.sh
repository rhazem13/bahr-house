cd /h/Work/Personal/night-three/bahr; P=../.venv/Scripts/python
$P blender/build.py living,kitchen,bedroom,terrace all > raw/build.log 2>&1; grep -E "Error|saved" raw/build.log
