"""Run one of the skill's ExtendScript files inside the running After Effects and wait for it to finish.

    python run_ae.py <script-name.jsx> <job.json> [--timeout 900]

The job JSON is handed to the script (it reads it via ZPS_JOB_FILE). Every skill .jsx writes its log to
job["log"] and ends it with a line "DONE". This prints that log. If the log never appears, AE is almost
always blocked by a modal dialog: take a windows-mcp Screenshot, dismiss it, and run again.
"""
import argparse, glob, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(os.environ.get('LOCALAPPDATA', os.path.expanduser('~')), 'Temp', 'zps')


def afterfx_exe():
    try:
        out = subprocess.run(['powershell', '-NoProfile', '-Command',
                              '(Get-Process AfterFX -ErrorAction SilentlyContinue | Select-Object -First 1).Path'],
                             capture_output=True, text=True, timeout=30).stdout.strip()
        if out and os.path.exists(out):
            return out
    except Exception:
        pass
    c = sorted(glob.glob(r'C:\Program Files\Adobe\Adobe After Effects *\Support Files\AfterFX.exe'))
    if not c:
        sys.exit('After Effects not found')
    return c[-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('script')
    ap.add_argument('job')
    ap.add_argument('--timeout', type=float, default=900)
    a = ap.parse_args()
    os.makedirs(WORK, exist_ok=True)
    job = json.load(open(a.job, encoding='utf-8'))
    name = os.path.splitext(os.path.basename(a.script))[0]
    job.setdefault('log', os.path.join(WORK, name + '_log.txt').replace('\\', '/'))
    job_file = os.path.join(WORK, name + '_job.json')
    json.dump(job, open(job_file, 'w', encoding='utf-8'), indent=1)
    if os.path.exists(job['log']):
        os.remove(job['log'])
    js = lambda p: p.replace('\\', '/')
    wrapper = os.path.join(WORK, 'run_' + name + '.jsx')
    open(wrapper, 'w', encoding='utf-8').write(
        'var ZPS_JOB_FILE = "%s";\nvar ZPS_SCRIPTS = "%s/";\n$.evalFile(new File(ZPS_SCRIPTS + "%s"));\n'
        % (js(job_file), js(HERE), os.path.basename(a.script)))
    subprocess.Popen([afterfx_exe(), '-r', wrapper])
    t0 = time.time()
    while time.time() - t0 < a.timeout:
        time.sleep(3)
        if os.path.exists(job['log']):
            txt = open(job['log'], encoding='utf-8', errors='replace').read()
            if txt.rstrip().endswith('DONE'):
                time.sleep(4)   # AE is still unwinding the script; launching the next one now triggers a
                                # "second script while one was already running" modal that blocks everything
                print(txt)
                print('[%s finished in %.0fs]' % (name, time.time() - t0))
                return 1 if '\nFAIL' in '\n' + txt else 0
    print('TIMEOUT after %.0fs: no finished log at %s.' % (a.timeout, job['log']))
    print('AE is probably showing a modal dialog (error, "file exists", "second script while one was already '
          'running", missing fonts...). '
          'Take a windows-mcp Screenshot, dismiss it, then re-run.')
    return 2


if __name__ == '__main__':
    sys.exit(main())
