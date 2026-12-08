"""Connect the reviewed 048j amendments to the fixed production output.

Only runtime location and receipt ownership change. Science/scoring helpers
are the existing qualified loader, including FIX 116 and amendments 5 to 7.
Call after preflight and installation of the amendment-7 read guard.
"""
import importlib
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent


def install(output, *, qualification=False):
    Q = importlib.import_module('048j_qualification')
    U = Q.U
    U.OUT = output
    expected = U.ROOT/('data/astra/048l2/production-probe' if qualification else 'data/astra/045h')
    if output.resolve() != expected.resolve():
        raise PermissionError('Production loader cannot relocate to another output')

    def adapter():
        # Use the exact reviewed 045h relocation, with the 048j worktree fix.
        text = (HERE/'045h_runtime.py').read_text(encoding='utf-8')
        output_anchor = "U.OUT = U.ROOT/'data/astra/045h'"
        if text.count(output_anchor) != 1:
            raise RuntimeError('Runtime output anchor changed')
        text = text.replace(output_anchor, 'U.OUT = OUTPUT')
        anchor = "    module = types.ModuleType('runtime045h')"
        if text.count(anchor) != 1:
            raise RuntimeError('Runtime relocation anchor changed')
        text = text.replace(anchor,
            "    text = text.replace('second-sun-astra2', 'second-sun-astra')\n"+anchor)
        base = types.ModuleType('runtime048l_adapter')
        base.__file__ = str(HERE/'045h_runtime.py')
        base.OUTPUT = output
        sys.modules[base.__name__] = base
        exec(compile(text, base.__file__, 'exec'), base.__dict__)
        if base.U.OUT != output:
            raise RuntimeError('Runtime output changed')
        adapted = base.adapter()
        if qualification:
            # Relocate only the harness output constants, leaving all real
            # input paths, guards and scientific functions unchanged.
            make_module = adapted.module
            def qualified_module(name, source):
                if name == '033_harness':
                    source = source.replace('"astra" / "045h"',
                        '"astra" / "048l2" / "production-probe"')
                    source = source.replace('data/astra/045h', 'data/astra/048l2/production-probe')
                return make_module(name, source)
            adapted.module = qualified_module
        return adapted

    Q.D.adapter = adapter
    # 048j_runtime exports a function defined in another module namespace.
    # Updating the exported alias alone leaves open_runtime calling the old
    # adapter through its defining globals.
    Q.D.open_runtime.__globals__['adapter'] = adapter
    # The parent publishes once. Workers validate, avoiding a shared .pending race.
    exclusion = dict(status='applied', files=Q.EXCLUDED, recipes=['B', 'K'],
        signs=['real', 'flip'], stages='all inputs and archived event context',
        other_products_retained=True, seed_accessed=False)
    old_argv = sys.argv
    try:
        if (output/'amendment6-exclusions.json').exists():
            if U.read(output/'amendment6-exclusions.json') != exclusion:
                raise RuntimeError('Amendment 6 receipt differs')
            sys.argv = [old_argv[0], 'raw-worker']
        Q.install()
    finally:
        sys.argv = old_argv
    runtime = importlib.import_module('048jq_runtime')
    adapter_module = runtime.adapter()
    adapter_module.physical_guard()
    # Publish identical copies/receipt in the parent before seven children.
    # Existing receipts are compared by the unchanged runtime adapter.
    adapter_module.prepare_sources()
    return importlib.import_module('048jq_run')
