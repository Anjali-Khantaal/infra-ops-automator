import subprocess
from typing import Tuple, List

class Executor:
    def run(self, cmd: List[str]) -> Tuple[int, str]:
        raise NotImplementedError

class ShellExecutor(Executor):
    def run(self, cmd: List[str]) -> Tuple[int, str]:
        try:
            out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True)
            return 0, out
        except subprocess.CalledProcessError as e:
            return e.returncode, e.output

class SimExecutor(Executor):
    def run(self, cmd: List[str]) -> Tuple[int, str]:
        return 0, f"SIMULATED: {' '.join(cmd)}"
