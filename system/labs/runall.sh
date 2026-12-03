while pgrep -f "engine.py lab2" >/dev/null; do sleep 20; done
for l in lab3 lab4 lab5; do python3 engine.py $l > log_$l.txt 2>&1; done
