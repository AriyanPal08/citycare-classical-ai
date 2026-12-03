
"""
CITYCARE HOSPITAL KNOWLEDGE SYSTEM
Classical AI - Frame Engine

Features:
- Frames and slots with facets
- IS-A inheritance
- Multiple inheritance
- Ordered-parent conflict resolution
- if-needed procedural attachment
- if-added procedural attachment
- if-removed procedural attachment
- Slot validation
"""

_UNSET = object()


class Slot:
    """Represents a slot with its associated facets."""

    def __init__(
        self,
        value=_UNSET,
        default=_UNSET,
        slot_type="Any",
        value_range=None,
        cardinality=None,
        python_type=None,
        item_type=None,
        allowed_values=None,
        if_needed=None,
        if_added=None,
        if_removed=None,
        **extra_facets
    ):
        self.facets = {
            "value": value,
            "default": default,
            "type": slot_type,
            "range": value_range,
            "cardinality": cardinality,
            "python_type": python_type,
            "item_type": item_type,
            "allowed_values": allowed_values,
            "if-needed": if_needed,
            "if-added": if_added,
            "if-removed": if_removed,
            **extra_facets
        }

    def resolve(self):
        """Return (found, value), distinguishing missing from None."""

        if self.facets["value"] is not _UNSET:
            return True, self.facets["value"]

        if self.facets["default"] is not _UNSET:
            return True, self.facets["default"]

        return False, None

    def validate_filler(self, value):
        """Validate an individual slot filler."""

        if value is None:
            return True

        expected_type = self.facets.get("item_type")

        if expected_type is not None and not isinstance(
            value, expected_type
        ):
            raise TypeError(
                f"Expected filler of type {expected_type.__name__}"
            )

        return True

    def validate(self, value):
        """Validate a slot value using its type and range facets."""

        if value is None:
            return True

        expected_type = self.facets.get("python_type")

        if expected_type is not None and not isinstance(
            value, expected_type
        ):
            raise TypeError(
                f"Expected {expected_type.__name__}, "
                f"received {type(value).__name__}"
            )

        allowed = self.facets.get("allowed_values")

        if allowed is not None and value not in allowed:
            raise ValueError(
                f"{value!r} is not in permitted values {allowed}"
            )

        allowed_range = self.facets.get("range")

        if (
            isinstance(allowed_range, tuple)
            and len(allowed_range) == 2
            and isinstance(value, (int, float))
        ):
            lower, upper = allowed_range

            if lower is not None and value < lower:
                raise ValueError("Value is below permitted range")

            if upper is not None and value > upper:
                raise ValueError("Value is above permitted range")

        if isinstance(value, list):
            cardinality = self.facets.get("cardinality")

            if cardinality is not None:
                minimum, maximum = cardinality

                if len(value) < minimum:
                    raise ValueError("Minimum cardinality not satisfied")

                if maximum is not None and len(value) > maximum:
                    raise ValueError("Maximum cardinality exceeded")

            for filler in value:
                self.validate_filler(filler)

        return True


class Frame:
    """
    Classical AI frame.

    Multiple inheritance policy:
    1. A local value takes precedence.
    2. Otherwise, the first declared parent takes precedence.
    3. Parent inheritance is searched recursively.
    """

    def __init__(self, name, parents=None, slots=None):
        self.name = name
        self.parents = list(parents or [])
        self.slots = {}

        for parent in self.parents:
            if not isinstance(parent, Frame):
                raise TypeError("Every parent must be a Frame")

        if slots:
            for slot_name, slot in slots.items():
                self.add_slot(slot_name, slot)

    def add_slot(self, slot_name, slot):
        """Add a local slot."""

        if not isinstance(slot, Slot):
            raise TypeError("Slot definition must be a Slot")

        found, value = slot.resolve()

        if found:
            slot.validate(value)

        self.slots[slot_name] = slot

    def _lookup(self, slot_name, visited=None):
        """Recursive slot lookup with cycle protection."""

        if visited is None:
            visited = set()

        if id(self) in visited:
            return False, None

        visited = visited | {id(self)}

        # First: inspect the current frame.
        if slot_name in self.slots:
            slot = self.slots[slot_name]

            found, value = slot.resolve()

            if found:
                return True, value

            # Execute if-needed when no stored/default value exists.
            demon = slot.facets.get("if-needed")

            if demon is not None:
                print(
                    f"[IF-NEEDED] {self.name}.{slot_name}"
                )
                return True, demon(self)

        # Second: inspect parents in declared order.
        for parent in self.parents:
            found, value = parent._lookup(slot_name, visited)

            if found:
                return True, value

        return False, None

    def get(self, slot_name):
        """Retrieve a local or inherited slot value."""

        found, value = self._lookup(slot_name)

        if not found:
            raise KeyError(
                f"Slot '{slot_name}' not found in {self.name}"
            )

        return value

    def _find_definition(self, slot_name, visited=None):
        """Find the nearest slot definition in the hierarchy."""

        if visited is None:
            visited = set()

        if id(self) in visited:
            return None

        visited = visited | {id(self)}

        if slot_name in self.slots:
            return self.slots[slot_name]

        for parent in self.parents:
            result = parent._find_definition(slot_name, visited)

            if result is not None:
                return result

        return None

    def _ensure_local_slot(self, slot_name):
        """Copy an inherited slot definition before modifying it."""

        if slot_name in self.slots:
            return self.slots[slot_name]

        inherited = self._find_definition(slot_name)

        if inherited is None:
            raise KeyError(
                f"Slot '{slot_name}' does not exist in {self.name}"
            )

        local_copy = Slot()
        local_copy.facets = inherited.facets.copy()

        self.slots[slot_name] = local_copy

        return local_copy

    def set(self, slot_name, value):
        """Set a local value or create a local override."""

        slot = self._ensure_local_slot(slot_name)

        slot.validate(value)

        slot.facets["value"] = value
        slot.facets["default"] = _UNSET

    def add_to_slot(self, slot_name, filler):
        """
        Add a filler to a multi-valued slot.

        Execution order:
        1. Validate filler type.
        2. Execute if-added demon.
        3. Check cardinality.
        4. Commit the addition.
        """

        slot = self._ensure_local_slot(slot_name)

        found, current = slot.resolve()

        if not found or current is None:
            current = []

        if not isinstance(current, list):
            raise TypeError(
                f"{slot_name} is not a multi-valued slot"
            )

        current = list(current)

        slot.validate_filler(filler)

        # Execute the procedural attachment before cardinality check.
        demon = slot.facets.get("if-added")

        if demon is not None:
            print(
                f"[IF-ADDED] {self.name}.{slot_name}"
            )

            accepted = demon(self, filler, current)

            if accepted is False:
                raise ValueError(
                    f"Addition rejected by if-added demon: "
                    f"{self.name}.{slot_name}"
                )

        updated = current + [filler]

        slot.validate(updated)

        slot.facets["value"] = updated
        slot.facets["default"] = _UNSET

    def remove_from_slot(self, slot_name, filler):
        """
        Remove a filler and execute if-removed automatically.
        """

        slot = self._ensure_local_slot(slot_name)

        found, current = slot.resolve()

        if not found or not isinstance(current, list):
            raise TypeError(
                f"{slot_name} is not a multi-valued slot"
            )

        if filler not in current:
            raise ValueError(
                f"Filler not found in {slot_name}"
            )

        updated = list(current)
        updated.remove(filler)

        slot.validate(updated)

        # Commit removal.
        slot.facets["value"] = updated
        slot.facets["default"] = _UNSET

        # Execute the procedural attachment.
        demon = slot.facets.get("if-removed")

        if demon is not None:
            print(
                f"[IF-REMOVED] {self.name}.{slot_name}"
            )

            demon(self, filler, updated)

    def has_slot(self, slot_name):
        """Check whether a slot exists in the inheritance hierarchy."""

        return self._find_definition(slot_name) is not None

    def is_a(self, frame_name):
        """Check whether this frame belongs to a class in its IS-A chain."""

        if self.name == frame_name:
            return True

        visited = set()

        def search(frame):
            if id(frame) in visited:
                return False

            visited.add(id(frame))

            if frame.name == frame_name:
                return True

            return any(search(parent) for parent in frame.parents)

        return any(search(parent) for parent in self.parents)

    def __repr__(self):
        parent_names = [parent.name for parent in self.parents]

        return (
            f"Frame(name={self.name!r}, "
            f"parents={parent_names!r})"
        )
