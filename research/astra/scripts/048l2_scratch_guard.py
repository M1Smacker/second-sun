"""Python audit fence for rehearsal reads and filesystem mutations.

This is a guard on reviewed Python paths, not an OS sandbox against native
code. The CLI separately verifies source identity before installing services.
"""
import os
from pathlib import Path
import sys


def install(output, data):
    output, data = output.resolve(), data.resolve()
    def check(value, write):
        if isinstance(value,int):
            return
        path = Path(os.path.abspath(os.fsdecode(value))).resolve()
        if write and not path.is_relative_to(output):
            raise PermissionError('Rehearsal write outside scratch refused: '+str(path)+'; allowed='+str(output))
        if path.is_relative_to(data) and not path.is_relative_to(output):
            raise PermissionError('Rehearsal real data read refused')
    def audit(event,args):
        if event=='open':
            check(args[0],args[2] & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))
        elif event in ('os.mkdir','os.remove','os.rmdir','os.chmod','os.utime'):
            check(args[0],True)
        elif event=='os.rename':
            for value in args[:2]:
                check(value,True)
        elif event in ('os.listdir','os.scandir'):
            check(args[0] if args[0] is not None else os.getcwd(),False)
        elif event in ('os.link','os.symlink'):
            raise PermissionError('Rehearsal filesystem links refused')
    sys.addaudithook(audit)
