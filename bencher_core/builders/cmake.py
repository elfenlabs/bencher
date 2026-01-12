"""CMake build system implementation."""

import os
from pathlib import Path

from bencher_core.builders.base import Builder
from bencher_core.git import run_cmd


class CMakeBuilder(Builder):
    """CMake build system implementation."""
    
    def build(self, source_dir: Path, build_dir: Path, config: dict, quiet: bool = True) -> None:
        """Build a CMake project."""
        # Configure if needed
        if not (build_dir / 'build.ninja').exists() and not (build_dir / 'Makefile').exists():
            cmake_args = [
                'cmake',
                '-S', str(source_dir),
                '-B', str(build_dir),
                f'-DCMAKE_BUILD_TYPE={config["build_type"]}',
            ]
            
            if config.get('cmake_generator'):
                cmake_args.extend(['-G', config['cmake_generator']])
            
            for flag in config.get('cmake_flags', []):
                cmake_args.append(flag)
            
            result = run_cmd(cmake_args, capture=True)
            if not quiet and result.stdout:
                print(result.stdout)
        
        # Build
        build_args = ['cmake', '--build', str(build_dir), '--config', config['build_type']]
        if config.get('benchmark_target'):
            build_args.extend(['--target', config['benchmark_target']])
        
        run_cmd(build_args, capture=True)
    
    def is_built(self, build_dir: Path, target: str) -> bool:
        """Check if the target is already built."""
        exe_path = build_dir / target
        return exe_path.exists() and os.access(exe_path, os.X_OK)
