
"""
CityCare Hospital Knowledge System
Part C: Classical AI - Frame Engine

Implements:
- Frames and slots with facets
- IS-A inheritance
- Multiple inheritance
- Local-value precedence
- Ordered-parent conflict resolution
"""

from copy import deepcopy


class Slot:
    """Represents a slot and its associated facets."""

    def __init__(
        self,
        value=None,
        default=None,
        slot_type=None,
        value_range=None,
        cardinality=None,
        **facets
    ):
        self.facets = {
            "value": value,
            "default": default,
            "type": slot_type,
            "range": value_range,
            "cardinality": cardinality,
            **facets
        }

    def resolve_value(self):
        """An explicit value takes precedence over a default."""
        if self.facets["value"] is not None:
            return self.facets["value"]

        if self.facets["default"] is not None:
            return self.facets["default"]

        return None

    def validate(self, value):
        """Validate a filler when Python type/range facets are supplied."""

        expected_type = self.facets.get("python_type")
        if expected_type is not None:
            if not isinstance(value, expected_type):
                raise TypeError(
                    f"Expected {expected_type.__name__}, "
                    f"received {type(value).__name__}"
                )

        allowed_range = self.facets.get("range")

        if (
            isinstance(allowed_range, tuple)
            and len(allowed_range) == 2
            and isinstance(value, (int, float))
        ):
            lower, upper = allowed_range

            if not lower <= value <= upper:
                raise ValueError(
                    f"Value {value} is outside range "
                    f"{allowed_range}"
                )

        return True

    def __repr__(self):
        return f"Slot({self.facets})"


class Frame:
    """
    Represents a Classical AI frame.

    Conflict-resolution policy:
    1. Local slot value wins.
    2. Otherwise, the first declared parent wins.
    3. Search continues recursively through that parent.
    """

    def __init__(self, name, parents=None, slots=None):
        self.name = name
        self.parents = parents or []
        self.slots = {}

        if slots:
            for slot_name, slot in slots.items():
                self.add_slot(slot_name, slot)

    def add_slot(self, slot_name, slot):
        """Add or replace a local slot."""

        if not isinstance(slot, Slot):
            raise TypeError("Slot definition must be a Slot object.")

        self.slots[slot_name] = slot

    def _lookup(self, slot_name, visited):
        """Internal recursive lookup with cycle protection."""

        if self.name in visited:
            return False, None

        visited = visited | {self.name}

        # Step 1: Search the current frame.
        if slot_name in self.slots:
            value = self.slots[slot_name].resolve_value()

            if value is not None:
                return True, value

        # Step 2: Search parents in declared order.
        for parent in self.parents:
            found, value = parent._lookup(slot_name, visited)

            if found:
                return True, value

        return False, None

    def get(self, slot_name):
        """
        Retrieve a slot locally or through the IS-A hierarchy.

        The most specific available value wins.
        """

        found, value = self._lookup(slot_name, set())

        if not found:
            raise KeyError(
                f"Slot '{slot_name}' not found in frame '{self.name}'"
            )

        return value

    def has_slot(self, slot_name):
        """Check whether a slot exists locally or in an ancestor."""

        try:
            self.get(slot_name)
            return True
        except KeyError:
            return False

    def __repr__(self):
        parent_names = [p.name for p in self.parents]

        return (
            f"Frame(name={self.name!r}, "
            f"parents={parent_names!r})"
        )
