"""Storage package for bencher."""

from bencher_core.storage.base import Storage
from bencher_core.storage.filesystem import FileSystemStorage

__all__ = ['Storage', 'FileSystemStorage']
