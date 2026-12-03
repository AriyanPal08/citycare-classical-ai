
"""
CityCare Hospital Knowledge System
Classical AI - Frame Engine

Features:
1. Frames and slots with facets
2. IS-A inheritance
3. Multiple inheritance
4. Ordered-parent conflict resolution
5. if-needed demons
6. if-added demons
7. if-removed demons
"""

from copy import deepcopy


class Slot:
    """A slot containing a value and its associated facets."""

    def __init__(
        self,
        value=None,
        default=None,
        slot_type=None,
        value_range=None,
        cardinality=None,
        if_needed=None,
        if_added=None,
        if_removed=None,
        **facets
    ):
        self.facets = {
            "value": value,
            "default": default,
            "type": slot_type,
            "range": value_range,
            "cardinality": cardinality,
            "if-needed": if_needed,
            "if-added": if_added,
            "if-removed": if_removed,
            **facets
        }

    def resolve_value(self):
        """Explicit value takes precedence over default."""

        if self.facets["value"] is not None:
            return self.facets["value"]

        if self.facets["default"] is not None:
            return self.facets["default"]

        return None

    def validate(self, value):
        """Validate Python type and numerical range."""

        expected_type = self.facets.get("python_type")

        if expected_type is not None and not isinstance(value, expected_type):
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
                    f"{value} is outside permitted range "
                    f"{allowed_range}"
                )

        return True


class Frame:
    """
    A frame with IS-A parents and slot inheritance.

    Conflict resolution:
    1. Local slot value wins.
    2. First declared parent wins.
    3. Parent lookup proceeds recursively.
    """

    def __init__(self, name, parents=None, slots=None):
        self.name = name
        self.parents = parents or []
        self.slots = {}

        if slots:
            for slot_name, slot in slots.items():
                self.add_slot(slot_name, slot)

    def add_slot(self, slot_name, slot):
        if not isinstance(slot, Slot):
            raise TypeError("A slot must be a Slot object.")

        self.slots[slot_name] = slot

    def _find_slot(self, slot_name, visited=None):
        """Find the slot definition using ordered inheritance."""

        if visited is None:
            visited = set()

        if id(self) in visited:
            return None

        visited = visited | {id(self)}

        if slot_name in self.slots:
            return self.slots[slot_name]

        for parent in self.parents:
            result = parent._find_slot(slot_name, visited)

            if result is not None:
                return result

        return None

    def get(self, slot_name):
        """
        Retrieve a slot.

        If its value is absent and an if-needed demon exists,
        execute the demon automatically.
        """

        slot = self._find_slot(slot_name)

        if slot is None:
            raise KeyError(
                f"Slot '{slot_name}' not found in {self.name}"
            )

        value = slot.resolve_value()

        if value is not None:
            return value

        demon = slot.facets.get("if-needed")

        if demon is not None:
            print(f"[IF-NEEDED] Executing for {self.name}.{slot_name}")
            return demon(self)

        return None

    def add_to_slot(self, slot_name, filler):
        """
        Add a filler to a locally defined multi-valued slot.

        The if-added demon runs before the change is committed.
        A rejection leaves the original slot unchanged.
        """

        if slot_name not in self.slots:
            raise KeyError(
                f"Mutable slot '{slot_name}' must be defined locally "
                f"in frame '{self.name}'"
            )

        slot = self.slots[slot_name]
        current = slot.resolve_value()

        if current is None:
            current = []

        if not isinstance(current, list):
            raise TypeError(f"{slot_name} is not a multi-valued slot.")

        slot.validate(filler)

        cardinality = slot.facets.get("cardinality")

        if isinstance(cardinality, tuple):
            maximum = cardinality[1]

            if maximum is not None and len(current) + 1 > maximum:
                raise ValueError(
                    f"Maximum cardinality exceeded for {slot_name}"
                )

        demon = slot.facets.get("if-added")

        if demon is not None:
            print(f"[IF-ADDED] Executing for {self.name}.{slot_name}")

            accepted = demon(self, filler, current)

            if accepted is False:
                raise ValueError(
                    f"Addition rejected by if-added demon: "
                    f"{self.name}.{slot_name}"
                )

        updated = current.copy()
        updated.append(filler)
        slot.facets["value"] = updated

    def remove_from_slot(self, slot_name, filler):
        """
        Remove a filler.

        The if-removed demon executes after successful removal.
        """

        if slot_name not in self.slots:
            raise KeyError(
                f"Mutable slot '{slot_name}' must be defined locally."
            )

        slot = self.slots[slot_name]
        current = slot.resolve_value()

        if not isinstance(current, list):
            raise TypeError(f"{slot_name} is not a multi-valued slot.")

        if filler not in current:
            raise ValueError(
                f"{filler!r} is not present in {slot_name}"
            )

        updated = current.copy()
        updated.remove(filler)
        slot.facets["value"] = updated

        demon = slot.facets.get("if-removed")

        if demon is not None:
            print(f"[IF-REMOVED] Executing for {self.name}.{slot_name}")
            demon(self, filler, updated)

    def has_slot(self, slot_name):
        return self._find_slot(slot_name) is not None

    def __repr__(self):
        return f"Frame({self.name!r})"
