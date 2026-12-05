"""agentboard - a zero-dependency dashboard for what your AI agents actually did."""

from .core import Event, load_events, summarize, validate_event
from .recorder import Recorder

__all__ = ["Event", "Recorder", "load_events", "summarize", "validate_event"]
__version__ = "0.1.0"
