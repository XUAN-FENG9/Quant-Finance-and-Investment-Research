"""Reproduce every simulated number in the article.

    python run_all.py                          # runs the simulations and writes outputs/
    python run_all.py path/to/manuscript.docx  # also checks the quoted numbers against the article

Runtime on a laptop: about 4 to 5 minutes, most of it in the planted-signal laboratory.
"""
import os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, 'outputs'), exist_ok=True)
env = dict(os.environ)
env['PYTHONPATH'] = HERE + os.pathsep + env.get('PYTHONPATH', '')
steps = [['max_sharpe.py'], ['case_world.py'], ['lab.py'], ['export_tables.py']]
if len(sys.argv) > 1:
    steps.append(['check_numbers.py', os.path.abspath(sys.argv[1])])
for st in steps:
    t0 = time.time()
    print(f'--- {" ".join(st)}', flush=True)
    r = subprocess.run([sys.executable] + st, cwd=HERE, env=env)
    print(f'--- {st[0]} finished in {time.time() - t0:.0f} s (exit {r.returncode})', flush=True)
    if r.returncode != 0:
        sys.exit(r.returncode)
