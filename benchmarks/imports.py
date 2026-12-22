"""Cold import latency and peak memory benchmarks for FastAPI.

NOTE: fastapi is intentionally NOT imported at module scope so that ASV's
clean-subprocess peakmem runner measures the true memory footprint of
importing fastapi.
"""

import subprocess
import sys

from benchmarks.base import NoisyRunnerSuite


class ImportSuite(NoisyRunnerSuite):
    """Benchmark cold import time and peak memory of `import fastapi`."""

    def time_import_fastapi(self) -> None:
        subprocess.run(
            [sys.executable, "-c", "import fastapi"],
            check=True,
        )

    def peakmem_import_fastapi(self) -> None:
        # ASV runs each peakmem_* benchmark in a dedicated clean subprocess and
        # measures peak RSS of that process. Importing fastapi here captures the
        # cold-import peak memory directly.
        import fastapi  # noqa: F401
