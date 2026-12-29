from pathlib import Path
import sys, subprocess, tempfile
from freefall.safety import gate
assert Path(gate.__file__).resolve()==Path('src/freefall/safety/gate.py').resolve()
ids=['tests/test_safety_tasks_capture.py::test_downloaded_script_check_stays_fast_at_the_type_cap']
ids += [f'tests/test_gate_backtracking.py::test_every_deny_pattern_stays_linear_on_adversarial_repeats[{i}]' for i in range(10)]
assert len(ids)==len(set(ids))==11
src=subprocess.check_output(['git','show','5b9a31d71fff04754663b4f573bf2adbe4296f3f:tests/test_gate_backtracking.py'])
assert subprocess.check_output(['git','diff','5b9a31d71fff04754663b4f573bf2adbe4296f3f','HEAD','--','clients/brain/gate/tests/fixtures/backtracking.json'])==b''
with tempfile.TemporaryDirectory(prefix='ff-pr-timing-') as temp, tempfile.NamedTemporaryFile(prefix='test_prior_sweep_',suffix='.py',dir='tests',delete_on_close=False) as copy:
 copy.write(src)
 copy.close()
 prior='tests/'+Path(copy.name).name
 cases=[case.replace('tests/test_gate_backtracking.py',prior) for case in ids]
 rc=subprocess.call([sys.executable,'-m','pytest','-p','no:cacheprovider','-o','addopts=','-vv','--tb=short','--durations=11','--basetemp',temp+'/cases',*cases])
 sys.exit(rc)
