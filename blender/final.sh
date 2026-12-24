# all layers of the given views, one process at a time; resumable
cd /h/Work/Personal/night-three/bahr; P=../.venv/Scripts/python
for v in $1; do
 case $v in living) X=skyS1,skyS2,skyW1,skyW2;; kitchen) X=skyK1,skyK2,skyW1,skyW2;; bedroom) X=skyS1,skyS2;; terrace) X=;; esac
 $P blender/passes.py all $v sun8,sun7,sun9,sky,glow,lamps,sun6,sun5,sun4,sun3,sun2,sun1,sun0,skyF1,skyF2${X:+,$X} 2>&1 | grep --line-buffered -E "RENDER|Error|error" 
done
