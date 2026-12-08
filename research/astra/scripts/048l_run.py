"""K execution entry candidate. Incomplete execution seals refuse all modes.

Fresh run and identical resume are distinct. Every child rechecks both seals
in its own process before any science import or opening the existing seed.
"""
import argparse
import importlib
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
P = importlib.import_module('048l_preflight')
PY = r'D:\second-sun\.venv\Scripts\python.exe'


def main():
    if not sys.flags.isolated or not sys.dont_write_bytecode:
        raise RuntimeError('Use project Python -I -B')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('run', 'background', 'trials', 'summary'))
    parser.add_argument('--merged-ref', required=True)
    parser.add_argument('--execution-seal', required=True)
    parser.add_argument('--seal-sha256', required=True)
    parser.add_argument('--output', default='data/astra/045h')
    parser.add_argument('--workers', type=int, choices=(7,), default=7)
    parser.add_argument('--campaign', choices=('g2', 'g3'))
    parser.add_argument('--slot', type=int, choices=range(7), default=0)
    parser.add_argument('--resume', action='store_true')
    parser.add_argument('--rehearsal', action='store_true')
    args = parser.parse_args()
    output = P.output_boundary(args.output, rehearsal=args.rehearsal)
    print('ROOT='+str(P.ROOT), 'OUTPUT='+str(output), flush=True)
    if args.mode != 'run' and args.campaign is None:
        raise RuntimeError('Worker campaign required')
    if args.rehearsal:
        F = importlib.import_module('048l_fixture')
        F.guard(output)
        seal = F.authority(args, output)
    else:
        if args.execution_seal != 'data/astra/048l2/execution-seal.json':
            raise PermissionError('Only the 048l2 execution seal path is permitted')
    # No runtime, science, seed or output mutation precedes authority checks.
        seal_path = P.member(P.ROOT, args.execution_seal)
        seal = P.authority(seal_path, args.seal_sha256, args.merged_ref)
    P.seed_state(output, args.mode, args.resume)
    P.memory_floor()
    if args.mode != 'run' and os.environ.get('NUMBA_NUM_THREADS') != '1':
        raise RuntimeError('Workers require NUMBA_NUM_THREADS=1')
    output.mkdir(parents=True, exist_ok=True)
    destination = output/'execution-seal.json'
    raw = P.member(P.ROOT, args.execution_seal).read_bytes()
    if destination.exists():
        if destination.read_bytes() != raw:
            raise RuntimeError('Output contains another execution seal')
    else:
        with destination.open('xb') as stream:
            stream.write(raw)
    if args.rehearsal:
        Run = F.install(output)
    else:
        U = importlib.import_module('045c_common')
        U.OUT = output
        importlib.import_module('048j_dump_guard').install(U, seal)
        Run = importlib.import_module('048l_loader').install(output)
    Run.sources = lambda: dict(seal['sources'])
    Run.authorize = lambda ref: seal if ref == args.merged_ref else (_ for _ in ()).throw(
        RuntimeError('Execution authority reference changed'))
    # The guard was installed before loader/science imports in this process.
    Run.read_guard = lambda candidate: None

    def launch_stage(mode, campaign):
        env = dict(os.environ, NUMBA_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1',
                   MKL_NUM_THREADS='1', OMP_NUM_THREADS='1')
        processes, streams = [], []
        started = time.monotonic()
        try:
            for slot in range(1 if mode == 'summary' else 7):
                handles = [(output/f'{mode}-{campaign}-{slot}.{arm}.log').open('ab')
                           for arm in ('stdout', 'stderr')]
                streams.extend(handles)
                command = [PY, '-I', '-B', str(Path(__file__).resolve()), mode,
                    '--campaign', campaign, '--slot', str(slot), '--merged-ref', args.merged_ref,
                    '--execution-seal', args.execution_seal, '--seal-sha256', args.seal_sha256,
                    '--output', args.output, '--workers', '7']
                if args.rehearsal:
                    command.append('--rehearsal')
                processes.append(subprocess.Popen(command, cwd=P.ROOT, env=env,
                    creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
                    stdout=handles[0], stderr=handles[1]))
            codes = [child.wait() for child in processes]
        finally:
            # Only owned children. Never leave a worker writing after parent failure.
            for child in processes:
                if child.poll() is None:
                    child.terminate()
                    child.wait()
            for stream in streams:
                stream.close()
        if any(codes):
            raise RuntimeError('Worker stage failed; identical resume only')
        return time.monotonic()-started

    Run.launch_stage = launch_stage
    if args.mode == 'run':
        Run.run(args.merged_ref)
    else:
        # Regenerate the deterministic plan from the existing seed and compare.
        # seed_state already required both seed and journal, so this cannot draw.
        Run.seed_and_plan(args.merged_ref, seal)
        if args.mode == 'background':
            Run.background_worker(args.campaign, args.slot)
        elif args.mode == 'trials':
            Run.trial_worker(args.campaign, args.slot)
        else:
            Run.summary_worker(args.campaign)
    if args.rehearsal:
        U = importlib.import_module('045c_common')
        U.save(f'cli-completed-{args.mode}-{args.campaign}-{args.slot}.json',
            dict(mode=args.mode,campaign=args.campaign,slot=args.slot,pid=os.getpid(),
                 numba_threads=os.environ.get('NUMBA_NUM_THREADS'),authority_verified=True))


if __name__ == '__main__':
    main()
