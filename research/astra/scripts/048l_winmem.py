"""Read owned process-tree working sets with Win32, no optional packages."""
import ctypes as C
from ctypes import wintypes as W

K = C.WinDLL('kernel32', use_last_error=True)
PS = C.WinDLL('psapi', use_last_error=True)

class Entry(C.Structure):
    _fields_ = [('size',W.DWORD),('usage',W.DWORD),('pid',W.DWORD),
        ('heap',C.c_size_t),('module',W.DWORD),('threads',W.DWORD),
        ('parent',W.DWORD),('priority',W.LONG),('flags',W.DWORD),('exe',W.WCHAR*260)]

class Memory(C.Structure):
    _fields_ = [('cb',W.DWORD),('faults',W.DWORD)]+[(s,C.c_size_t) for s in (
        'peak_rss','rss','peak_paged','paged','peak_nonpaged','nonpaged',
        'pagefile','peak_pagefile','private')]

K.CreateToolhelp32Snapshot.argtypes = [W.DWORD,W.DWORD]
K.CreateToolhelp32Snapshot.restype = W.HANDLE
K.Process32FirstW.argtypes = K.Process32NextW.argtypes = [W.HANDLE,C.POINTER(Entry)]
K.OpenProcess.argtypes = [W.DWORD,W.BOOL,W.DWORD]
K.OpenProcess.restype = W.HANDLE
K.CloseHandle.argtypes = [W.HANDLE]
K.TerminateProcess.argtypes = [W.HANDLE,W.UINT]
PS.GetProcessMemoryInfo.argtypes = [W.HANDLE,C.POINTER(Memory),W.DWORD]


def children(parent):
    handle = K.CreateToolhelp32Snapshot(2,0)
    if handle == W.HANDLE(-1).value:
        raise C.WinError(C.get_last_error())
    parents = {}
    try:
        e = Entry()
        e.size = C.sizeof(e)
        ok = K.Process32FirstW(handle,C.byref(e))
        if not ok:
            raise C.WinError(C.get_last_error())
        while ok:
            parents[e.pid] = e.parent
            ok = K.Process32NextW(handle,C.byref(e))
    finally:
        K.CloseHandle(handle)
    owned = {parent}
    while True:
        more = {pid for pid,ppid in parents.items() if ppid in owned}
        if more <= owned:
            return owned-{parent}
        owned.update(more)


def memory(pid):
    handle = K.OpenProcess(0x410,False,pid)
    if not handle:
        return 0,0
    try:
        m = Memory()
        m.cb = C.sizeof(m)
        if not PS.GetProcessMemoryInfo(handle,C.byref(m),C.sizeof(m)):
            return 0,0
        return m.rss,m.private
    finally:
        K.CloseHandle(handle)


def terminate(pid, parent):
    if pid not in children(parent):
        raise PermissionError('Refusing to stop an unowned process')
    handle = K.OpenProcess(1,False,pid)
    if not handle:
        raise C.WinError(C.get_last_error())
    try:
        if not K.TerminateProcess(handle,1):
            raise C.WinError(C.get_last_error())
    finally:
        K.CloseHandle(handle)
