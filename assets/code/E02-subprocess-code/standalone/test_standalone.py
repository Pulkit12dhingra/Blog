import subprocess, pathlib, sys, json
P=pathlib.Path(__file__).parent
def run(name):return subprocess.run([sys.executable,str(P/name)],capture_output=True,text=True,timeout=10)
def test_valid():
 r=run('parent.py');assert r.returncode==0 and r.stdout.splitlines()==['0','{"count": 4, "sum": 100}',''] and not r.stderr
def test_invalid():
 r=run('parent_invalid.py');assert r.returncode==0 and r.stdout.splitlines()==['7','','invalid report']
def test_check():
 r=run('parent_check.py');assert r.returncode!=0 and 'CalledProcessError' in r.stderr and 'returned non-zero exit status 7' in r.stderr
def test_popen():
 r=run('parent_popen.py');assert r.returncode==0 and r.stdout.splitlines()==['0',"{'count': 4, 'sum': 100}"]
def test_flood():
 r=run('parent_flood.py');assert r.returncode==0 and r.stdout.strip()=='131072 131072 0'
