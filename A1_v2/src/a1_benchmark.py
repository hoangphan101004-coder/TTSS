"""Reproducible A1 experiment; raw measurements are flushed after every run."""
import argparse
import csv
import ctypes as ct
from datetime import datetime
import json
import os
from pathlib import Path
import platform
import random
import subprocess
import sys
from time import perf_counter
import winreg
from zoneinfo import ZoneInfo

import numpy as np
from .a1_dot import GPUDot, _sequential, validate, LOCAL_SIZES
from .opencl_runtime import OpenCLRuntime, select_device, _device_scalar, U

from .evidence import dataset, FIELDS, save
import hashlib

def head():
    try:
        return subprocess.check_output(['git','rev-parse','HEAD'],stderr=subprocess.DEVNULL,text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def environment(device):
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                        r'HARDWARE\DESCRIPTION\System\CentralProcessor\0') as key:
        cpu = winreg.QueryValueEx(key, 'ProcessorNameString')[0]
    # Native Windows API, independent of WMI/CIM access.
    class Memory(ct.Structure):
        _fields_ = [('length', ct.c_uint32), ('load', ct.c_uint32)] + [
            (n, ct.c_uint64) for n in ('total_phys', 'avail_phys', 'total_page',
                                      'avail_page', 'total_virtual', 'avail_virtual', 'extended')]
    mem = Memory(); mem.length = ct.sizeof(mem)
    if not ct.windll.kernel32.GlobalMemoryStatusEx(ct.byref(mem)):
        raise ct.WinError()
    size = ct.c_uint32()
    ct.windll.kernel32.GetLogicalProcessorInformation(None, ct.byref(size))
    topology = ct.create_string_buffer(size.value)
    if not ct.windll.kernel32.GetLogicalProcessorInformation(topology, ct.byref(size)):
        raise ct.WinError()
    cores = sum(int.from_bytes(topology.raw[i+8:i+12], 'little') == 0
                for i in range(0, size.value, 32))
    from .opencl_runtime import load_api
    units = _device_scalar(load_api(), device._device_handle, 0x1002, U)
    return dict(measured_at=datetime.now(ZoneInfo('Asia/Ho_Chi_Minh')).isoformat(),
                cpu=cpu, physical_cpu_cores=cores, logical_cpu_threads=os.cpu_count(),
                ram_bytes=mem.total_phys, os=platform.platform(), python=sys.version,
                python_compiler=platform.python_compiler(), numpy=np.__version__,
                gpu=device.to_dict(), gpu_compute_units=units,
                kernel_language='OpenCL C 1.2', build_flags='-cl-std=CL1.2',
                fast_math=False, cpu_reference='single Python thread, FP64 accumulator',
                numpy_baseline='np.multiply(dtype=float64) then np.sum(dtype=float64); SIMD may be used; no BLAS',
                resource_policy='GPU logical work-items varied; physical compute units not restricted',
                git_head=head())



def parse(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--sizes',type=int,nargs='+',default=[10000,1000000,16000000])
    parser.add_argument('--repeats',type=int,default=15)
    parser.add_argument('--threads',type=int,nargs='+',default=[1,2,4,8,14])
    parser.add_argument('--platform',type=int,default=0)
    parser.add_argument('--device',type=int,default=0)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--cpu',choices=['openmp','pilot'],default='openmp')
    args = parser.parse_args(argv)
    if len(set(args.sizes))!=len(args.sizes) or len(args.sizes)<3 or min(args.sizes)<1 or max(args.sizes)>2**32-1 or args.repeats<5:
        parser.error('need distinct sizes, at least three sizes and five trials')
    if len(set(args.threads))!=len(args.threads) or 1 not in args.threads or min(args.threads)<1 or max(args.threads)>os.cpu_count():
        parser.error('need unique worker counts including one and within CPU limits')
    return args

def main():
    args = parse()
    folder = args.output
    if folder.exists():
        raise FileExistsError(folder)
    device = select_device(args.platform,args.device)
    meta = environment(device)
    jobs = [('python',1,0,0),('numpy',1,0,0)]
    if args.cpu!='pilot':
        from .native_cpu import CPU
        from .cpu_benchmark import check
        if not Path('build-info.txt').is_file() or not Path('dot.dll').is_file():
            raise RuntimeError('Run scripts/build.ps1 first')
        check(args.threads)
        meta['compiler'] = Path('build-info.txt').read_text('utf-8-sig').strip()
        meta['cpu_reference'] = 'C++ serial, OpenMP fixed team requested and actual checked'
        jobs += [('serial',1,0,0)]+[('threads',p,0,0) for p in args.threads]
    jobs += [('gpu',0,l,g) for l in LOCAL_SIZES for g in (1,8,32,64)]
    meta.update(sizes=args.sizes,repeats=args.repeats,seed=20227051,jobs=jobs,
                cpu_method=args.cpu,warmups=2,generation_ms={},status='started',
                timing='ms, host wall including GPU event profiling and cleanup, inputs in RAM',
                precision='float32 inputs, float64 multiply and accumulate',
                resource_policy='p=0 GPU, CPU p denotes workers, no fixed physical core affinity')
    folder.mkdir(parents=True)
    root = Path(__file__).resolve().parents[1]
    save(folder/'source_manifest.json',{path.relative_to(root).as_posix():hashlib.sha256(path.read_bytes()).hexdigest()
        for pat in ('src/*.py','tests/*.py','native/*','kernels/*.cl','scripts/*.ps1','dot.dll','requirements.txt')
        for path in root.glob(pat) if path.is_file()})
    save(folder/'environment.json',meta)
    manifest = {}
    order_rng = random.Random(meta['seed'])
    start = perf_counter()
    with OpenCLRuntime(device) as rt, (folder/'raw.csv').open('x',newline='') as f:
        gpu = GPUDot(rt)
        meta['context_build_ms'] = (perf_counter()-start)*1000
        writer = csv.DictWriter(f,FIELDS)
        writer.writeheader()
        for n in args.sizes:
            start = perf_counter()
            a,b,d = dataset(n,meta['seed'])
            meta['generation_ms'][str(n)] = (perf_counter()-start)*1000
            manifest[str(n)] = d
            save(folder/'dataset_manifest.json',manifest)
            validate(a,b)
            cpu = CPU(a,b,args.threads) if args.cpu!='pilot' else None
            try:
                for i in range(1-meta['warmups'],args.repeats+1):
                    batch = jobs.copy()
                    order_rng.shuffle(batch)
                    for k,(name,p,l,g) in enumerate(batch,1):
                        actual = p
                        if name=='gpu':
                            value,times = gpu._run_validated(a,b,l,g)
                        elif name in ('serial','threads'):
                            value,actual,ms = cpu.run(name,p)
                            times = dict(total_ms=ms)
                        else:
                            start = perf_counter()
                            value = _sequential(a,b) if name=='python' else float(np.sum(np.multiply(a,b,dtype=np.float64),dtype=np.float64))
                            times = dict(total_ms=(perf_counter()-start)*1000)
                        if actual!=p or value!=d['expected']:
                            raise ValueError((name,n,i,p,actual,value,d['expected']))
                        if i>0:
                            writer.writerow(dict(n=n,repeat=i,order=k,backend=name,p=p,actual=actual,
                                L=l,G=g,W=l*g,dataset=d['sha256'],result=value,expected=d['expected'],
                                abs_error=abs(value-d['expected']),**times))
                            f.flush()
                print(n,len(jobs)*args.repeats,'verified',flush=True)
            finally:
                if cpu:
                    cpu.close()
    meta['status']='complete'
    save(folder/'environment.json',meta)

if __name__=='__main__':
    main()
