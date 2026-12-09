"""Ordering for published semantic versions and revision releases."""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import total_ordering

_VERSION = re.compile(
    r"^v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-r(0|[1-9]\d*)|-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$",
    re.IGNORECASE,
)


@total_ordering
@dataclass(frozen=True, slots=True)
class AppVersion:
    major: int
    minor: int
    patch: int
    revision: int | None = None
    prerelease: tuple[str, ...] = ()

    @classmethod
    def parse(cls, value: str) -> AppVersion:
        match = _VERSION.fullmatch(value.strip())
        if match is None:
            raise ValueError(f"Unsupported release version: {value!r}")
        major, minor, patch, revision, prerelease = match.groups()
        return cls(
            int(major),
            int(minor),
            int(patch),
            int(revision) if revision is not None else None,
            tuple(prerelease.split(".")) if prerelease else (),
        )

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, AppVersion):
            return NotImplemented
        core = (self.major, self.minor, self.patch)
        other_core = (other.major, other.minor, other.patch)
        if core != other_core:
            return core < other_core
        if self.prerelease != other.prerelease:
            if not self.prerelease:
                return False
            if not other.prerelease:
                return True
            return self._prerelease_is_lower(other)
        return (self.revision or 0) < (other.revision or 0)

    def _prerelease_is_lower(self, other: AppVersion) -> bool:
        ranks = {"alpha": 0, "a": 0, "beta": 1, "b": 1, "rc": 2}
        for left, right in zip(self.prerelease, other.prerelease, strict=False):
            left_rank = ranks.get(left.casefold())
            right_rank = ranks.get(right.casefold())
            if left_rank is not None or right_rank is not None:
                left_order = (0, left_rank) if left_rank is not None else (1, left.casefold())
                right_order = (0, right_rank) if right_rank is not None else (1, right.casefold())
            elif left.isdigit() and right.isdigit():
                left_order = (0, int(left))
                right_order = (0, int(right))
            elif left.isdigit():
                left_order, right_order = (0, int(left)), (1, right.casefold())
            elif right.isdigit():
                left_order, right_order = (1, left.casefold()), (0, int(right))
            else:
                left_order, right_order = (0, left.casefold()), (0, right.casefold())
            if left_order != right_order:
                return left_order < right_order
        return len(self.prerelease) < len(other.prerelease)
