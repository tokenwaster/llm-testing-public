"""Windows process boundary for model-authored Python. No persistent profiles."""
import ctypes as c
from ctypes import wintypes as w
import msvcrt
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import uuid
import zipfile
from contextlib import contextmanager, ExitStack

K = c.WinDLL("kernel32", use_last_error=True)
U = c.WinDLL("userenv", use_last_error=True)
A = c.WinDLL("advapi32", use_last_error=True)
P, D, S = c.c_void_p, w.DWORD, c.c_size_t
K.CreateJobObjectW.restype = P
K.LocalFree.argtypes = [P]
K.CloseHandle.argtypes = [P]
K.DeleteProcThreadAttributeList.argtypes = [P]
K.UpdateProcThreadAttribute.argtypes = [P, D, S, P, S, P, P]
K.SetInformationJobObject.argtypes = [P, c.c_int, P, D]
K.QueryInformationJobObject.argtypes = [P, c.c_int, P, D, P]
K.WaitForSingleObject.argtypes = [P, D]
K.GetExitCodeProcess.argtypes = [P, P]
K.TerminateJobObject.argtypes = [P, D]
A.FreeSid.argtypes = [P]
A.ConvertSidToStringSidW.argtypes = [P, P]


class Startup(c.Structure):
    _fields_ = [("cb", D), ("reserved", P), ("desktop", P), ("title", P),
                ("pos", D * 7), ("flags", D), ("show", w.WORD), ("size", w.WORD),
                ("data", P), ("stdin", P), ("stdout", P), ("stderr", P), ("attrs", P)]


class Process(c.Structure):
    _fields_ = [("handle", P), ("thread", P), ("pid", D), ("tid", D)]


class Capabilities(c.Structure):
    _fields_ = [("sid", P), ("capabilities", P), ("count", D), ("reserved", D)]


class Limits(c.Structure):
    _fields_ = [("times", c.c_longlong * 2), ("flags", D), ("min", S), ("max", S),
                ("active", D), ("affinity", S), ("priority", D), ("scheduling", D),
                ("io", c.c_ulonglong * 6), ("process_memory", S), ("job_memory", S),
                ("peak_process", S), ("peak_job", S)]


def check(ok):
    if not ok:
        raise c.WinError(c.get_last_error())


CPU_CORES = 2
SCRATCH_BYTES = 384 * 1024 * 1024
SCRATCH_ENTRIES = 8192
WRITE_BUDGET = 1024 * 1024 * 1024
DISK_EXIT = 0x534401
MONITOR_EXIT = 0x534402
_checker_job = None


class CpuRate(c.Structure):
    _fields_ = [("flags", D), ("rate", D)]


class Accounting(c.Structure):
    _fields_ = [("basic", c.c_ulonglong * 6), ("reads", c.c_ulonglong),
                ("writes", c.c_ulonglong), ("other", c.c_ulonglong),
                ("bytes_read", c.c_ulonglong), ("bytes_written", c.c_ulonglong),
                ("bytes_other", c.c_ulonglong)]


def cpu_rate():
    return min(10000, max(1, CPU_CORES * 10000 // (os.cpu_count() or 1)))


def written(handle):
    info = Accounting()
    check(K.QueryInformationJobObject(handle, 8, c.byref(info), c.sizeof(info), None))
    return info.bytes_written


def scratch_exceeded(roots, size_limit, count_limit):
    size = count = 0
    pending = list(roots)
    while pending:
        try:
            folder = pending.pop()
            if os.lstat(folder).st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                continue
            with os.scandir(folder) as entries:
                for entry in entries:
                    try:
                        info = entry.stat(follow_symlinks=False)
                    except FileNotFoundError:
                        continue
                    count += 1
                    if count > count_limit:
                        return True
                    if info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                        continue
                    if stat.S_ISDIR(info.st_mode):
                        pending.append(entry.path)
                    else:
                        size += info.st_size
                    if size > size_limit:
                        return True
        except (FileNotFoundError, NotADirectoryError):
            continue
    return False


class DiskGuard:
    def __init__(self, handle, roots):
        self.handle = handle
        self.roots = roots
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self.watch, daemon=True)
        self.code = None

    def sample(self, scan):
        try:
            if written(self.handle) > WRITE_BUDGET or (
                    scan and scratch_exceeded(self.roots, SCRATCH_BYTES, SCRATCH_ENTRIES)):
                self.code = DISK_EXIT
        except (OSError, ValueError):
            self.code = MONITOR_EXIT
        if self.code:
            check(K.TerminateJobObject(self.handle, self.code))

    def watch(self):
        tick = 0
        while not self.stop.wait(.05):
            self.sample(tick % 5 == 0)
            if self.code:
                return
            tick += 1

    def finish(self):
        self.stop.set()
        self.thread.join()
        if not self.code:
            self.sample(True)
        if self.code:
            from .isolation import IsolationError
            raise IsolationError("Scratch disk budget exceeded" if self.code == DISK_EXIT
                                 else "Scratch disk monitor failed")


def configure(handle, memory_mb, processes):
    limits = Limits()
    limits.flags = 0x2000 | 0x8 | 0x200
    limits.active = processes
    limits.job_memory = memory_mb * 1024 * 1024
    check(K.SetInformationJobObject(handle, 9, c.byref(limits), c.sizeof(limits)))
    if _checker_job is None:
        rate = CpuRate(0x1 | 0x4, cpu_rate())
        check(K.SetInformationJobObject(handle, 15, c.byref(rate), c.sizeof(rate)))


@contextmanager
def job(memory_mb=512, processes=1):
    handle = K.CreateJobObjectW(None, None)
    check(handle)
    try:
        configure(handle, memory_mb, processes)
        yield handle
    finally:
        K.CloseHandle(handle)


def _runtime(folder):
    base = Path(sys.base_prefix)
    exe = folder / "python.exe"
    shutil.copyfile(base / "python.exe", exe)
    for dll in [*base.glob("*.dll"), *base.joinpath("DLLs").glob("*.dll"),
                *base.joinpath("DLLs").glob("*.pyd")]:
        shutil.copyfile(dll, folder / dll.name)
    lib = base / "Lib"
    with zipfile.ZipFile(folder / "stdlib.zip", "w") as archive:
        for path, dirs, files in os.walk(lib):
            dirs[:] = [n for n in dirs if n not in ("site-packages", "__pycache__", "test", "idlelib")]
            for filename in files:
                if filename.endswith(".py"):
                    f = Path(path) / filename
                    archive.write(f, f.relative_to(lib).as_posix())
    (folder / "python._pth").write_text("stdlib.zip\n.\n", encoding="ascii")
    return exe


@contextmanager
def profile():
    name = "LLMTesting." + uuid.uuid4().hex
    sid = P()
    hr = U.CreateAppContainerProfile(name, name, name, None, 0, c.byref(sid))
    if hr:
        raise OSError(f"Cannot create restricted process profile ({hr})")
    A.FreeSid(sid)
    try:
        yield name
    finally:
        hr = U.DeleteAppContainerProfile(name)
        if hr:
            raise OSError(f"Cannot remove restricted process profile ({hr})")


@contextmanager
def workspace():
    name = os.environ.get("SUITE_GRADING_PROFILE")
    with ExitStack() as owner:
        if not name:
            name = owner.enter_context(profile())
        sid = P()
        hr = U.DeriveAppContainerSidFromAppContainerName(name, c.byref(sid))
        if hr:
            raise OSError(f"Cannot derive restricted process SID ({hr})")
        with _workspace(sid) as runtime:
            yield runtime


@contextmanager
def _workspace(sid):
    with ExitStack() as stack:
        stack.callback(A.FreeSid, sid)
        text = c.c_wchar_p()
        check(A.ConvertSidToStringSidW(sid, c.byref(text)))
        stack.callback(K.LocalFree, text)
        base = Path(stack.enter_context(tempfile.TemporaryDirectory(
            prefix="suite-python-", dir=os.environ.get("SUITE_GRADING_TEMP"))))
        work = base / "work"
        work.mkdir()
        tool = str(Path(os.environ["SystemRoot"]) / "System32/icacls.exe")
        for root, options in [(base, ["/grant", f"*{text.value}:(OI)(CI)RX"]),
                              (work, ["/grant", f"*{text.value}:(OI)(CI)M"]),
                              (work, ["/setintegritylevel", "(OI)(CI)L"])]:
            subprocess.run([tool, str(root), *options], check=True, capture_output=True,
                           creationflags=subprocess.CREATE_NO_WINDOW)
        yield work, _runtime(base), sid


_spawn_lock = threading.Lock()


@contextmanager
def process(exe, args, cwd, sid, *, merge=False):
    """Start inside the job before the first instruction, inheriting only pipes."""
    with ExitStack() as stack:
        handle = stack.enter_context(job())
        roots = [cwd]
        if _checker_job is None:
            profile_path = c.c_wchar_p()
            sid_text = c.c_wchar_p()
            check(A.ConvertSidToStringSidW(sid, c.byref(sid_text)))
            stack.callback(K.LocalFree, sid_text)
            if U.GetAppContainerFolderPath(sid_text, c.byref(profile_path)):
                raise OSError("Cannot locate restricted profile for scratch monitoring")
            stack.callback(c.windll.ole32.CoTaskMemFree, profile_path)
            roots.append(Path(profile_path.value))
        watch = DiskGuard(handle, roots)
        watch.thread.start()
        stack.callback(watch.finish)
        rin, win = os.pipe()
        rout, wout = os.pipe()
        reader = stack.enter_context(os.fdopen(rout, "rb"))
        writer = stack.enter_context(os.fdopen(win, "wb", buffering=0))
        with _spawn_lock, ExitStack() as setup:
            setup.callback(os.close, rin)
            setup.callback(os.close, wout)
            err = wout if merge else setup.enter_context(open(os.devnull, "wb")).fileno()
            for fd in {rin, wout, err}:
                os.set_inheritable(fd, True)
            si = Startup(cb=c.sizeof(Startup), flags=0x100,
                         stdin=msvcrt.get_osfhandle(rin), stdout=msvcrt.get_osfhandle(wout),
                         stderr=msvcrt.get_osfhandle(err))
            size = S()
            K.InitializeProcThreadAttributeList(None, 3, 0, c.byref(size))
            attrs = c.create_string_buffer(size.value)
            check(K.InitializeProcThreadAttributeList(attrs, 3, 0, c.byref(size)))
            setup.callback(K.DeleteProcThreadAttributeList, attrs)
            si.attrs = c.addressof(attrs)
            handles = list({si.stdin, si.stdout, si.stderr})
            objects = [(0x20009, Capabilities(sid=sid)), (0x2000D, P(handle)),
                       (0x20002, (P * len(handles))(*handles))]
            for key, obj in objects:
                check(K.UpdateProcThreadAttribute(attrs, 0, key, c.byref(obj), c.sizeof(obj), None, None))
            pi = Process()
            command = c.create_unicode_buffer(subprocess.list2cmdline([str(exe), "-I", "-B", "-X", "utf8", *args]))
            env = c.create_unicode_buffer(f"APPDATA={cwd}\0LOCALAPPDATA={cwd}\0SystemDrive={os.environ['SystemDrive']}\0"
                                          f"SystemRoot={os.environ['SystemRoot']}\0TEMP={cwd}\0TMP={cwd}\0"
                                          f"USERPROFILE={cwd}\0windir={os.environ['SystemRoot']}\0")
            check(K.CreateProcessW(str(exe), command, None, None, True,
                                   0x80000 | 0x400 | subprocess.CREATE_NO_WINDOW,
                                   env, str(cwd), c.byref(si), c.byref(pi)))
            K.CloseHandle(pi.thread)
            stack.callback(K.CloseHandle, pi.handle)
        try:
            yield reader, writer, pi.handle
        finally:
            K.TerminateJobObject(handle, 1)
            if K.WaitForSingleObject(pi.handle, 5000) != 0:
                raise TimeoutError("Restricted process did not exit")


def limit_checker():
    """Keep the controller job alive until the OS closes its last handle."""
    global _checker_job
    K.AssignProcessToJobObject.argtypes = [P, P]
    handle = K.CreateJobObjectW(None, None)
    check(handle)
    try:
        configure(handle, 2048, 128)
        check(K.AssignProcessToJobObject(handle, P(-1)))
    except BaseException:
        K.CloseHandle(handle)
        raise
    _checker_job = handle
    roots = [Path(os.environ["SUITE_GRADING_TEMP"])]
    if name := os.environ.get("SUITE_GRADING_PROFILE"):
        roots.append(Path(os.environ["LOCALAPPDATA"]) / "Packages" / name)
    guard = DiskGuard(handle, roots)
    guard.thread.start()
    return guard


def run(exe, args, cwd, sid, timeout, limit=1048576):
    with process(exe, args, cwd, sid, merge=True) as (reader, writer, handle):
        writer.close()
        output = bytearray()

        def drain():
            while chunk := reader.read1(65536):
                output.extend(chunk)
                if len(output) > limit:
                    return

        pump = threading.Thread(target=drain, daemon=True)
        pump.start()
        pump.join(timeout)
        if len(output) > limit:
            return -1, "Output limit exceeded"
        if pump.is_alive() or K.WaitForSingleObject(handle, 250) != 0:
            return None, "Execution timed out"
        code = D()
        check(K.GetExitCodeProcess(handle, c.byref(code)))
        return code.value, output.decode("utf-8", "replace")
