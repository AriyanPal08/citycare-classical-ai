
_UNSET = object()


class Slot:
    """Represents a frame slot and its associated facets."""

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
            **extra_facets,
        }

    def resolve(self):
        """Return the explicit value, otherwise the default."""
        if self.facets["value"] is not _UNSET:
            return True, self.facets["value"]

        if self.facets["default"] is not _UNSET:
            return True, self.facets["default"]

        return False, None

    def validate_filler(self, value):
        """Validate an individual filler in a multi-valued slot."""
        if value is None:
            return True

        expected_type = self.facets.get("item_type")

        if expected_type is not None and not isinstance(value, expected_type):
            raise TypeError(
                f"Expected list item of type {expected_type}, "
                f"got {type(value).__name__}"
            )

        return True

    def validate(self, value):
        """Validate a slot value against its declared facets."""
        if value is None:
            return True

        expected_type = self.facets.get("python_type")

        if expected_type is not None and not isinstance(value, expected_type):
            raise TypeError(
                f"Expected {expected_type}, got {type(value).__name__}"
            )

        allowed = self.facets.get("allowed_values")

        if allowed is not None and value not in allowed:
            raise ValueError(
                f"{value!r} is not an allowed value. Allowed: {allowed}"
            )

        allowed_range = self.facets.get("range")

        if (
            isinstance(allowed_range, tuple)
            and len(allowed_range) == 2
            and isinstance(value, (int, float))
        ):
            lower, upper = allowed_range

            if lower is not None and value < lower:
                raise ValueError(f"{value} is below minimum {lower}")

            if upper is not None and value > upper:
                raise ValueError(f"{value} exceeds maximum {upper}")

        if isinstance(value, list):
            cardinality = self.facets.get("cardinality")

            if cardinality is not None:
                minimum, maximum = cardinality

                if len(value) < minimum:
                    raise ValueError(
                        f"Minimum cardinality is {minimum}"
                    )

                if maximum is not None and len(value) > maximum:
                    raise ValueError(
                        f"Maximum cardinality is {maximum}"
                    )

            for filler in value:
                self.validate_filler(filler)

        return True


class Frame:
    """A frame with inheritance, slots, facets and demons."""

    def __init__(self, name, parents=None, slots=None):
        self.name = name
        self.parents = list(parents or [])
        self.slots = {}

        for parent in self.parents:
            if not isinstance(parent, Frame):
                raise TypeError("Every parent must be a Frame")

        for slot_name, slot in (slots or {}).items():
            self.add_slot(slot_name, slot)

    def add_slot(self, slot_name, slot):
        """Add a locally defined slot."""
        if not isinstance(slot, Slot):
            raise TypeError("slot must be a Slot object")

        found, value = slot.resolve()

        if found:
            slot.validate(value)

        self.slots[slot_name] = slot

    def _lookup(self, slot_name, visited=None, requester=None):
        """
        Search locally and then through parent frames.

        requester preserves the original frame instance while searching
        inherited slot definitions. This is essential for inherited
        if-needed demons that depend on instance-specific values.
        """
        if requester is None:
            requester = self

        if visited is None:
            visited = set()

        if id(self) in visited:
            return False, None

        visited = visited | {id(self)}

        if slot_name in self.slots:
            slot = self.slots[slot_name]
            found, value = slot.resolve()

            if found:
                return True, value

            demon = slot.facets.get("if-needed")

            if demon is not None:
                print(
                    f"[IF-NEEDED] {requester.name}.{slot_name}"
                )
                return True, demon(requester)

        for parent in self.parents:
            found, value = parent._lookup(
                slot_name,
                visited,
                requester
            )

            if found:
                return True, value

        return False, None

    def get(self, slot_name):
        """Retrieve a slot using inheritance."""
        found, value = self._lookup(slot_name)

        if not found:
            raise KeyError(
                f"Slot '{slot_name}' not found in {self.name}"
            )

        return value

    def _find_definition(self, slot_name, visited=None):
        """Find the first inherited definition of a slot."""
        if visited is None:
            visited = set()

        if id(self) in visited:
            return None

        visited = visited | {id(self)}

        if slot_name in self.slots:
            return self.slots[slot_name]

        for parent in self.parents:
            definition = parent._find_definition(
                slot_name,
                visited
            )

            if definition is not None:
                return definition

        return None

    def _ensure_local_slot(self, slot_name):
        """
        Create a local copy of an inherited slot before modifying it.
        This prevents accidental modification of the parent frame.
        """
        if slot_name in self.slots:
            return self.slots[slot_name]

        inherited = self._find_definition(slot_name)

        if inherited is None:
            raise KeyError(
                f"Slot '{slot_name}' not found in {self.name}"
            )

        copied_facets = dict(inherited.facets)
        self.slots[slot_name] = Slot(**{
            "value": copied_facets["value"],
            "default": copied_facets["default"],
            "slot_type": copied_facets["type"],
            "value_range": copied_facets["range"],
            "cardinality": copied_facets["cardinality"],
            "python_type": copied_facets["python_type"],
            "item_type": copied_facets["item_type"],
            "allowed_values": copied_facets["allowed_values"],
            "if_needed": copied_facets["if-needed"],
            "if_added": copied_facets["if-added"],
            "if_removed": copied_facets["if-removed"],
            **{
                key: value
                for key, value in copied_facets.items()
                if key not in {
                    "value",
                    "default",
                    "type",
                    "range",
                    "cardinality",
                    "python_type",
                    "item_type",
                    "allowed_values",
                    "if-needed",
                    "if-added",
                    "if-removed",
                }
            },
        })

        return self.slots[slot_name]

    def set(self, slot_name, value):
        """Set or override a slot value."""
        slot = self._ensure_local_slot(slot_name)
        slot.validate(value)

        slot.facets["value"] = value
        slot.facets["default"] = _UNSET

        return value

    def add_to_slot(self, slot_name, filler):
        """Add a filler and execute the if-added demon."""
        slot = self._ensure_local_slot(slot_name)

        found, current = slot.resolve()

        if not found:
            current = []

        if not isinstance(current, list):
            raise TypeError(
                f"Slot '{slot_name}' is not multi-valued"
            )

        slot.validate_filler(filler)

        demon = slot.facets.get("if-added")

        if demon is not None:
            print(
                f"[IF-ADDED] {self.name}.{slot_name}"
            )

            accepted = demon(self, filler, current)

            if accepted is False:
                print(
                    f"[REJECTED] Addition to {self.name}.{slot_name}"
                )
                return False

        updated = current + [filler]
        slot.validate(updated)

        slot.facets["value"] = updated
        slot.facets["default"] = _UNSET

        return True

    def remove_from_slot(self, slot_name, filler):
        """Remove a filler and execute the if-removed demon."""
        slot = self._ensure_local_slot(slot_name)

        found, current = slot.resolve()

        if not found or not isinstance(current, list):
            raise TypeError(
                f"Slot '{slot_name}' is not a populated list"
            )

        if filler not in current:
            return False

        updated = list(current)
        updated.remove(filler)

        slot.validate(updated)

        slot.facets["value"] = updated
        slot.facets["default"] = _UNSET

        demon = slot.facets.get("if-removed")

        if demon is not None:
            print(
                f"[IF-REMOVED] {self.name}.{slot_name}"
            )
            demon(self, filler, updated)

        return True

    def has_slot(self, slot_name):
        """Check whether a slot exists locally or through inheritance."""
        return self._find_definition(slot_name) is not None

    def is_a(self, frame_name):
        """Check whether this frame belongs to a parent hierarchy."""
        if self.name == frame_name:
            return True

        return any(
            parent.is_a(frame_name)
            for parent in self.parents
        )

    def __repr__(self):
        return f"Frame({self.name!r})"
