"""
FILE: services/common/weam_common/logging.py
DOES: Configures JSON-formatted logging once per process.
HOLDS: setup_logging(level, service) and a small JSON formatter.
"""
import json
import logging
import sys


class _Json(logging.Formatter):
    def __init__(self, service: str):
        super().__init__()
        self.service = service

    def format(self, record: logging.LogRecord) -> str:
        out = {"ts": self.formatTime(record), "level": record.levelname, "service": self.service,
               "logger": record.name, "msg": record.getMessage()}
        if record.exc_info:
            out["exc"] = self.formatException(record.exc_info)
        return json.dumps(out)


def setup_logging(level: str = "INFO", service: str = "service") -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(_Json(service))
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(level.upper())
    for noisy in ("httpx", "httpcore"):          # one INFO line per outbound call costs real throughput under load
        logging.getLogger(noisy).setLevel(max(root.level, logging.WARNING))
