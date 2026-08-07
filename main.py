"""Kaggriculture submission entry point.

    tar -czf submission.tar.gz main.py farmbot/
    kaggle competitions submit kaggriculture -f submission.tar.gz -m "v1"

Two things about how kaggle-environments loads a submitted agent file drive the
shape of this module (see ``kaggle_environments/agent.py::get_last_callable``):

1. The file is ``compile``d and ``exec``d against an empty globals dict, so
   ``__file__`` is **not** defined. Touching it raises NameError, the loader
   turns that into InvalidArgument, and the agent silently scores its starting
   money. Guard every use of it.
2. The loader picks ``[v for v in env.values() if callable(v)][-1]`` — the *last
   callable defined in module globals*, not something named ``agent``. So the
   real entry point must be the final callable defined in this file.

The loader does append this file's directory to ``sys.path`` before exec, so the
``farmbot`` package sitting next to it imports cleanly.
"""

import os
import sys

try:
    _ROOT = os.path.dirname(os.path.abspath(__file__))
except NameError:                      # exec'd without __file__ (the normal case)
    _ROOT = os.getcwd()

if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from farmbot.agent import agent as _agent  # noqa: E402


def agent(obs, config=None):
    """Entry point. Must remain the last callable defined in this module."""
    return _agent(obs, config)
