"""Turns a brief's facts into a draft caption.

The app only knows the CaptionGenerator interface. Today the fake model is plugged in;
a real AI model can replace it later without changing the endpoints or the tests.
"""

from dataclasses import dataclass
from typing import Protocol

MAX_CAPTION = 2200  # Instagram's limit


class CaptionGenerationError(Exception):
    """The model could not produce a caption (timeout, refusal, bad output)."""


@dataclass(frozen=True)
class Draft:
    caption: str
    model: str  # which generator wrote it, to be stored with the revision later


class CaptionGenerator(Protocol):
    def generate(self, facts: str) -> Draft: ...


class FakeCaptionGenerator:
    """Predictable and free. Uses only the given facts, so it cannot invent claims."""

    model = "fake-v1"
    closing = "\n\nTell us what you think in the comments."

    def generate(self, facts: str) -> Draft:
        body = facts.strip()[: MAX_CAPTION - len(self.closing)]
        return Draft(caption=body + self.closing, model=self.model)


def get_generator() -> CaptionGenerator:
    return FakeCaptionGenerator()
