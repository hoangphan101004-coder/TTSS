import ctypes as c
import os
import shutil
from pathlib import Path
from time import perf_counter
from .a1_dot import validate

class CPU:
    def __init__(self, a,b,threads):
        validate(a,b)
        self.arrays = a,b
        self.ptrs = a.ctypes.data,b.ctypes.data
        self.n = a.size
        if any(type(t) is not int or not 1 <= t <= (os.cpu_count() or 1) for t in threads):
            raise ValueError('invalid thread count')
        portable = Path(__file__).resolve().parents[2]/'.tools/a1-gcc/mingw64/bin/g++.exe'
        compiler = str(portable) if portable.is_file() else shutil.which('g++.exe')
        self.dll_path = os.add_dll_directory(str(Path(compiler).parent)) if compiler else None
        self.lib = c.CDLL(str(Path(__file__).resolve().parents[1]/'dot.dll'))
        self.fn = self.lib.dot
        self.fn.argtypes = [c.c_void_p,c.c_void_p,c.c_int64,c.c_int,c.POINTER(c.c_int)]
        self.fn.restype = c.c_double
        self.threads = threads

    def run(self, name, p):
        if self.arrays is None:
            raise RuntimeError('closed CPU session')
        if type(p) is not int or (name == 'serial' and p != 1) or p not in self.threads or name not in ('serial','threads'):
            raise ValueError('unsupported job')
        actual = c.c_int()
        start = perf_counter()
        result = self.fn(*self.ptrs,self.n,0 if name=='serial' else p,c.byref(actual))
        return result,actual.value,(perf_counter()-start)*1000

    def close(self):
        self.arrays = None
        if self.dll_path:
            self.dll_path.close()
            self.dll_path = None

