"""Opt-in cuSOLVER XsyevBatched for complex Hermitian plane-wave blocks."""

import ctypes as ct
from functools import lru_cache


def _check(status):
    if status:
        raise RuntimeError(f"cuSOLVER XsyevBatched status {status}")


class _Context:
    def __init__(self, path):
        self.lib = ct.CDLL(path)
        self.handle, self.params = ct.c_void_p(), ct.c_void_p()
        _check(self.lib.cusolverDnCreate(ct.byref(self.handle)))
        _check(self.lib.cusolverDnCreateParams(ct.byref(self.params)))

    def __del__(self):
        if getattr(self, "params", None):
            self.lib.cusolverDnDestroyParams(self.params)
        if getattr(self, "handle", None):
            self.lib.cusolverDnDestroy(self.handle)


@lru_cache(maxsize=16)
def _context(path, device, stream):
    ctx = _Context(path)
    _check(ctx.lib.cusolverDnSetStream(ctx.handle, ct.c_void_p(stream)))
    return ctx


def batched_eigh(matrix, path):
    """Return ascending values and column eigenvectors using the lower triangle."""
    import torch

    if not matrix.is_cuda or matrix.dtype not in (torch.complex64, torch.complex128):
        raise ValueError("XsyevBatched requires complex CUDA input")
    if matrix.ndim < 2 or matrix.shape[-1] != matrix.shape[-2] or not matrix.numel():
        raise ValueError("Expected nonempty square matrices")
    with torch.cuda.device(matrix.device):
        stream = torch.cuda.current_stream()
        ctx = _context(path, matrix.device, stream.cuda_stream)
        # cuSOLVER overwrites A in column-major order. Preserve the caller's tensor.
        a = matrix.mT.clone(memory_format=torch.contiguous_format)
        n = ct.c_int64(matrix.shape[-1])
        count = ct.c_int64(matrix.numel() // (n.value**2))
        values = matrix.real.new_empty(matrix.shape[:-1])
        info = matrix.new_empty(count.value, dtype=torch.int32)
        # CUDA_R_32F / R_64F = 0 / 1, CUDA_C_32F / C_64F = 4 / 5.
        real = int(matrix.dtype == torch.complex128)
        ptr = ct.c_void_p
        args = (
            ctx.handle,
            ctx.params,
            1,
            0,
            n,
            4 + real,
            ptr(a.data_ptr()),
            n,
            real,
            ptr(values.data_ptr()),
            4 + real,
        )
        device_size, host_size = ct.c_size_t(), ct.c_size_t()
        _check(
            ctx.lib.cusolverDnXsyevBatched_bufferSize(
                *args, ct.byref(device_size), ct.byref(host_size), count
            )
        )
        work = matrix.new_empty(device_size.value, dtype=torch.uint8)
        host = ct.create_string_buffer(host_size.value)
        _check(
            ctx.lib.cusolverDnXsyevBatched(
                *args,
                ptr(work.data_ptr()),
                device_size,
                host,
                host_size,
                ptr(info.data_ptr()),
                count,
            )
        )
        if info.any():
            raise RuntimeError(f"cuSOLVER failed on {int(info.count_nonzero())} matrices")
        return values, a.mT
