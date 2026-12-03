"""
Classical Artificial Intelligence — Graded Assignment 1
Frames and Semantic Networks for a City Hospital

Student: Ariyan Pal
Roll Number: 2025EB1100270

Standalone, standard-library-only implementation.

Run the demonstration:
    python GA1_2025EB1100270_Ariyan_Pal.py

Run the embedded automated tests:
    python GA1_2025EB1100270_Ariyan_Pal.py --test

The hospital data are illustrative educational examples.
"""

from datetime import date
import sys
import unittest


# ============================================================================
# 1. FRAME ENGINE
# ============================================================================

_UNSET = object()


class Slot:
    """A slot stores a value/default and its descriptive/validation facets."""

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
        """Return (found, value), preferring an explicit value to a default."""
        if self.facets["value"] is not _UNSET:
            return True, self.facets["value"]
        if self.facets["default"] is not _UNSET:
            return True, self.facets["default"]
        return False, None

    def validate_filler(self, value):
        """Validate one member of a multi-valued slot."""
        if value is None:
            return True

        expected = self.facets.get("item_type")
        if expected is not None and not isinstance(value, expected):
            expected_name = (
                ", ".join(t.__name__ for t in expected)
                if isinstance(expected, tuple)
                else expected.__name__
            )
            raise TypeError(
                f"Expected list item of type {expected_name}; "
                f"received {type(value).__name__}."
            )
        return True

    def validate(self, value):
        """Apply the slot's runtime type, range, choice and cardinality facets."""
        if value is None:
            return True

        expected = self.facets.get("python_type")
        if expected is not None and not isinstance(value, expected):
            expected_name = (
                ", ".join(t.__name__ for t in expected)
                if isinstance(expected, tuple)
                else expected.__name__
            )
            raise TypeError(
                f"Slot expects {expected_name}; received {type(value).__name__}."
            )

        allowed = self.facets.get("allowed_values")
        if allowed is not None and value not in allowed:
            raise ValueError(
                f"{value!r} is not allowed. Permitted values: {allowed}."
            )

        bounds = self.facets.get("range")
        if (
            isinstance(bounds, tuple)
            and len(bounds) == 2
            and isinstance(value, (int, float))
            and not isinstance(value, bool)
        ):
            lower, upper = bounds
            if lower is not None and value < lower:
                raise ValueError(f"{value} is below the minimum {lower}.")
            if upper is not None and value > upper:
                raise ValueError(f"{value} exceeds the maximum {upper}.")

        if isinstance(value, list):
            cardinality = self.facets.get("cardinality")
            if cardinality is not None:
                minimum, maximum = cardinality
                if len(value) < minimum:
                    raise ValueError(
                        f"List requires at least {minimum} item(s)."
                    )
                if maximum is not None and len(value) > maximum:
                    raise ValueError(
                        f"List permits at most {maximum} item(s)."
                    )
            for filler in value:
                self.validate_filler(filler)

        return True

    def clone(self):
        """Copy facet metadata without copying referenced Frame objects."""
        return Slot(
            value=self.facets["value"],
            default=self.facets["default"],
            slot_type=self.facets["type"],
            value_range=self.facets["range"],
            cardinality=self.facets["cardinality"],
            python_type=self.facets["python_type"],
            item_type=self.facets["item_type"],
            allowed_values=self.facets["allowed_values"],
            if_needed=self.facets["if-needed"],
            if_added=self.facets["if-added"],
            if_removed=self.facets["if-removed"],
            **{
                key: value
                for key, value in self.facets.items()
                if key not in {
                    "value", "default", "type", "range", "cardinality",
                    "python_type", "item_type", "allowed_values",
                    "if-needed", "if-added", "if-removed"
                }
            }
        )


class Frame:
    """A frame with local slots, IS-A parents, facets and demon execution."""

    def __init__(self, name, parents=None, slots=None):
        self.name = name
        self.parents = list(parents or [])
        self.slots = {}

        for parent in self.parents:
            if not isinstance(parent, Frame):
                raise TypeError("Every parent must be a Frame.")

        for slot_name, slot in (slots or {}).items():
            self.add_slot(slot_name, slot)

    def add_slot(self, slot_name, slot):
        if not isinstance(slot, Slot):
            raise TypeError("A slot definition must be a Slot object.")
        found, value = slot.resolve()
        if found:
            slot.validate(value)
        self.slots[slot_name] = slot

    def _lookup(self, slot_name, visited=None, requester=None):
        """
        Search locally, then through parents in declaration order.
        `requester` remains the original instance while inherited demons run.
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
                print(f"[IF-NEEDED] {requester.name}.{slot_name}")
                return True, demon(requester)

        for parent in self.parents:
            found, value = parent._lookup(
                slot_name, visited=visited, requester=requester
            )
            if found:
                return True, value

        return False, None

    def get(self, slot_name):
        found, value = self._lookup(slot_name)
        if not found:
            raise KeyError(
                f"Slot '{slot_name}' was not found in {self.name} "
                "or its parent frames."
            )
        return value

    def _find_definition(self, slot_name, visited=None):
        if visited is None:
            visited = set()
        if id(self) in visited:
            return None
        visited = visited | {id(self)}

        if slot_name in self.slots:
            return self.slots[slot_name]

        for parent in self.parents:
            definition = parent._find_definition(slot_name, visited)
            if definition is not None:
                return definition
        return None

    def _ensure_local_slot(self, slot_name):
        if slot_name in self.slots:
            return self.slots[slot_name]

        inherited = self._find_definition(slot_name)
        if inherited is None:
            raise KeyError(
                f"Cannot modify unknown slot '{slot_name}' on {self.name}."
            )

        self.slots[slot_name] = inherited.clone()
        return self.slots[slot_name]

    def set(self, slot_name, value):
        """Set a local value, overriding an inherited value/default."""
        slot = self._ensure_local_slot(slot_name)
        slot.validate(value)
        slot.facets["value"] = value
        slot.facets["default"] = _UNSET
        return value

    def add_to_slot(self, slot_name, filler):
        """Add a list filler; reject it if the if-added demon returns False."""
        slot = self._ensure_local_slot(slot_name)
        found, current = slot.resolve()

        if not found:
            current = []
        if not isinstance(current, list):
            raise TypeError(f"Slot '{slot_name}' is not multi-valued.")

        slot.validate_filler(filler)
        proposed = current + [filler]
        # Validate the proposed list before invoking a demon with side effects.
        slot.validate(proposed)

        demon = slot.facets.get("if-added")
        if demon is not None:
            print(f"[IF-ADDED] {self.name}.{slot_name}")
            accepted = demon(self, filler, current)
            if accepted is False:
                print(f"[REJECTED] Addition to {self.name}.{slot_name}")
                return False

        slot.facets["value"] = proposed
        slot.facets["default"] = _UNSET
        return True

    def remove_from_slot(self, slot_name, filler):
        """Remove a list filler, then execute the if-removed demon."""
        slot = self._ensure_local_slot(slot_name)
        found, current = slot.resolve()

        if not found or not isinstance(current, list):
            raise TypeError(f"Slot '{slot_name}' is not a populated list.")
        if filler not in current:
            return False

        updated = list(current)
        updated.remove(filler)
        slot.validate(updated)

        # Commit first: the if-removed demon sees the updated collection.
        slot.facets["value"] = updated
        slot.facets["default"] = _UNSET

        demon = slot.facets.get("if-removed")
        if demon is not None:
            print(f"[IF-REMOVED] {self.name}.{slot_name}")
            demon(self, filler, updated)
        return True

    def has_slot(self, slot_name):
        return self._find_definition(slot_name) is not None

    def is_a(self, frame_name):
        if self.name == frame_name:
            return True
        return any(parent.is_a(frame_name) for parent in self.parents)

    def validate_required_slots(self):
        """
        Check required facets on this frame and its ancestors.
        Required metadata is not automatically enforced during class creation,
        because class frames are templates; call this on completed instances.
        """
        definitions = {}
        visited = set()

        def collect(frame):
            if id(frame) in visited:
                return
            visited.add(id(frame))
            definitions.update(frame.slots)
            for parent in frame.parents:
                collect(parent)

        collect(self)

        missing = []
        for slot_name, definition in definitions.items():
            if definition.facets.get("required"):
                try:
                    value = self.get(slot_name)
                except KeyError:
                    missing.append(slot_name)
                    continue
                if value is None:
                    missing.append(slot_name)

        if missing:
            raise ValueError(
                f"{self.name} is missing required slot(s): "
                + ", ".join(sorted(missing))
            )
        return True

    def __repr__(self):
        return f"Frame({self.name!r})"


# ============================================================================
# 2. HOSPITAL DEMONS
# ============================================================================

def calculate_length_of_stay(patient):
    """IF-NEEDED: calculate billable days from admission/discharge dates."""
    admission = patient.get("admission_date")
    discharge = patient.get("discharge_date")

    if not isinstance(admission, date):
        raise ValueError("A valid admission_date is required.")
    if not isinstance(discharge, date):
        raise ValueError("A valid discharge_date is required.")

    days = (discharge - admission).days
    if days < 0:
        raise ValueError("Discharge date cannot precede admission date.")

    # The example uses a minimum of one billable day.
    return max(1, days)


def calculate_co_pay(patient):
    """IF-NEEDED: insured inpatients pay 20%; uninsured pay 100%."""
    return 0.20 if patient.get("insurance") is True else 1.0


def calculate_total_bill(patient):
    """IF-NEEDED: calculate the patient's total bed charge."""
    days = patient.get("length_of_stay")
    daily_charge = patient.get("daily_bed_charge")
    co_pay = patient.get("co_pay")
    return round(days * daily_charge * co_pay, 2)


def calculate_available_beds(ward):
    return ward.get("capacity") - len(ward.get("beds_occupied"))


def check_ward_capacity(ward, new_bed, current_beds):
    """IF-ADDED: enforce capacity and confirm bed belongs to this ward."""
    if len(current_beds) >= ward.get("capacity"):
        print(
            f"[REJECTED] {ward.name} is full. "
            f"Capacity: {ward.get('capacity')} beds."
        )
        return False

    if new_bed.get("located_in") is not ward:
        print(
            f"[REJECTED] {new_bed.name} does not belong to {ward.name}."
        )
        return False

    new_bed.set("bed_status", "Occupied")
    print(f"[ACCEPTED] {new_bed.name} can be assigned to {ward.name}.")
    return True


def release_bed(ward, removed_bed, remaining_beds):
    """IF-REMOVED: release the bed and clear the patient's assignment."""
    removed_bed.set("bed_status", "Available")
    patient = removed_bed.get("occupied_by")

    if isinstance(patient, Frame):
        patient.set("assigned_bed", None)

    removed_bed.set("occupied_by", None)
    print(f"[RELEASED] {removed_bed.name} is now available in {ward.name}.")
    print(f"[AVAILABLE] Beds remaining: {calculate_available_beds(ward)}")


# ============================================================================
# 3. HOSPITAL KNOWLEDGE BASE: 14 CLASS FRAMES + 5 INSTANCE FRAMES
# ============================================================================

def build_hospital_knowledge_base():
    classes = {}

    # Person
    classes["Person"] = Frame("Person", slots={
        "person_id": Slot(slot_type="String", python_type=str),
        "name": Slot(slot_type="String", python_type=str),
        "age": Slot(default=0, slot_type="Integer",
                    value_range=(0, 120), python_type=int),
        "gender": Slot(slot_type="String", python_type=str),
        "contact": Slot(slot_type="String", python_type=str),
    })

    # Patient
    classes["Patient"] = Frame("Patient", parents=[classes["Person"]], slots={
        "patient_id": Slot(slot_type="String", python_type=str),
        "visitors_allowed": Slot(default=2, slot_type="Integer",
                                 value_range=(0, 20), python_type=int),
        "can_view_records": Slot(default="own_only", slot_type="String"),
        "medical_history": Slot(default=[], slot_type="List",
                                cardinality=(0, None), item_type=Frame),
        "assigned_doctor": Slot(slot_type="Frame", python_type=Frame),
        "admitted_to": Slot(slot_type="Frame", python_type=Frame),
    })

    # OutPatient
    classes["OutPatient"] = Frame(
        "OutPatient", parents=[classes["Patient"]], slots={
            "appointment_required": Slot(default=True, slot_type="Boolean",
                                         python_type=bool),
            "consultation_fee": Slot(default=500, slot_type="Currency",
                                     value_range=(0, None),
                                     python_type=(int, float)),
        }
    )

    # InPatient
    classes["InPatient"] = Frame(
        "InPatient", parents=[classes["Patient"]], slots={
            "daily_bed_charge": Slot(default=3000, slot_type="Currency",
                                     value_range=(0, None),
                                     python_type=(int, float)),
            "insurance": Slot(default=False, slot_type="Boolean",
                              python_type=bool),
            "co_pay": Slot(slot_type="Percentage", value_range=(0, 1),
                           python_type=(int, float),
                           if_needed=calculate_co_pay),
            "attending_doctor": Slot(slot_type="Frame", python_type=Frame),
            "assigned_bed": Slot(slot_type="Frame", python_type=Frame),
            "admission_date": Slot(slot_type="Date", python_type=date,
                                   required=True),
            "discharge_date": Slot(default=None, slot_type="Date"),
            "length_of_stay": Slot(slot_type="Integer",
                                   value_range=(1, None), python_type=int,
                                   if_needed=calculate_length_of_stay),
            "total_bill": Slot(slot_type="Currency",
                               value_range=(0, None),
                               python_type=(int, float),
                               if_needed=calculate_total_bill),
        }
    )

    # ICUPatient
    classes["ICUPatient"] = Frame(
        "ICUPatient", parents=[classes["InPatient"]], slots={
            "visitors_allowed": Slot(default=1, slot_type="Integer",
                                     value_range=(0, 20), python_type=int),
            "monitoring_required": Slot(default=True, slot_type="Boolean",
                                        python_type=bool),
            "nurse_assigned": Slot(slot_type="Frame", python_type=Frame),
            "life_support_required": Slot(default=False, slot_type="Boolean",
                                          python_type=bool),
        }
    )

    # HospitalStaff
    classes["HospitalStaff"] = Frame(
        "HospitalStaff", parents=[classes["Person"]], slots={
            "employee_id": Slot(slot_type="String", python_type=str),
            "department": Slot(slot_type="Frame", python_type=Frame),
            "can_view_records": Slot(default="all_patients", slot_type="String"),
            "salary": Slot(slot_type="Currency", value_range=(0, None),
                           python_type=(int, float)),
            "designation": Slot(slot_type="String", python_type=str),
        }
    )

    # Doctor
    classes["Doctor"] = Frame(
        "Doctor", parents=[classes["HospitalStaff"]], slots={
            "specialization": Slot(slot_type="String", python_type=str),
            "department": Slot(slot_type="Frame", python_type=Frame,
                               cardinality=(1, 1), required=True),
            "treats": Slot(default=[], slot_type="List",
                           cardinality=(0, None), item_type=Frame),
            "license_number": Slot(slot_type="String", python_type=str),
        }
    )

    # Nurse
    classes["Nurse"] = Frame(
        "Nurse", parents=[classes["HospitalStaff"]], slots={
            "shift": Slot(slot_type="String",
                          allowed_values=["Morning", "Evening", "Night"]),
            "assigned_ward": Slot(slot_type="Frame", python_type=Frame),
        }
    )

    # AdminStaff
    classes["AdminStaff"] = Frame(
        "AdminStaff", parents=[classes["HospitalStaff"]], slots={
            "administrative_role": Slot(slot_type="String", python_type=str),
        }
    )

    # StaffPatient: multiple inheritance; explicit conflict resolution.
    classes["StaffPatient"] = Frame(
        "StaffPatient",
        parents=[classes["HospitalStaff"], classes["Patient"]],
        slots={
            "can_view_records": Slot(default="own_only", slot_type="String"),
            "staff_discount": Slot(default=0.10, slot_type="Percentage",
                                   value_range=(0, 1),
                                   python_type=(int, float)),
        }
    )

    # Ward
    classes["Ward"] = Frame("Ward", slots={
        "ward_id": Slot(slot_type="String", python_type=str),
        "ward_name": Slot(slot_type="String", python_type=str),
        "capacity": Slot(default=2, slot_type="Integer",
                         value_range=(1, None), python_type=int),
        "beds_occupied": Slot(default=[], slot_type="List",
                              cardinality=(0, None), item_type=Frame,
                              if_added=check_ward_capacity,
                              if_removed=release_bed),
        "department": Slot(slot_type="Frame", python_type=Frame),
    })

    # Bed
    classes["Bed"] = Frame("Bed", slots={
        "bed_id": Slot(slot_type="String", python_type=str),
        "bed_status": Slot(default="Available", slot_type="String",
                           allowed_values=["Available", "Occupied",
                                           "Maintenance"]),
        "located_in": Slot(slot_type="Frame", python_type=Frame,
                           required=True),
        "occupied_by": Slot(slot_type="Frame", python_type=Frame),
    })

    # Department
    classes["Department"] = Frame("Department", slots={
        "department_id": Slot(slot_type="String", python_type=str),
        "department_name": Slot(slot_type="String", python_type=str),
        "doctors": Slot(default=[], slot_type="List",
                        cardinality=(0, None), item_type=Frame),
        "wards": Slot(default=[], slot_type="List",
                      cardinality=(0, None), item_type=Frame),
    })

    # Appointment
    classes["Appointment"] = Frame("Appointment", slots={
        "appointment_id": Slot(slot_type="String", python_type=str),
        "patient": Slot(slot_type="Frame", python_type=Frame, required=True),
        "doctor": Slot(slot_type="Frame", python_type=Frame, required=True),
        "appointment_date": Slot(slot_type="Date", python_type=date),
        "appointment_status": Slot(default="Scheduled", slot_type="String",
                                   allowed_values=["Scheduled", "Completed",
                                                   "Cancelled"]),
    })

    # ------------------------------------------------------------------------
    # Instance frames
    # ------------------------------------------------------------------------

    instances = {}

    instances["Cardiology"] = Frame(
        "Cardiology", parents=[classes["Department"]],
        slots={
            "department_id": Slot(value="D01"),
            "department_name": Slot(value="Cardiology"),
        }
    )

    instances["Dr_Mehta"] = Frame(
        "Dr_Mehta", parents=[classes["Doctor"]],
        slots={
            "person_id": Slot(value="P101"),
            "employee_id": Slot(value="E101"),
            "name": Slot(value="Dr Mehta"),
            "age": Slot(value=45),
            "designation": Slot(value="Senior Consultant"),
            "specialization": Slot(value="Cardiology"),
            "department": Slot(value=instances["Cardiology"]),
            "license_number": Slot(value="MED-101"),
        }
    )

    instances["Ward_B2"] = Frame(
        "Ward_B2", parents=[classes["Ward"]],
        slots={
            "ward_id": Slot(value="W-B2"),
            "ward_name": Slot(value="ICU Ward B2"),
            "capacity": Slot(value=2),
            "department": Slot(value=instances["Cardiology"]),
        }
    )

    instances["Ravi_ICU"] = Frame(
        "Ravi_ICU", parents=[classes["ICUPatient"]],
        slots={
            "person_id": Slot(value="P201"),
            "patient_id": Slot(value="PT201"),
            "name": Slot(value="Ravi Sharma"),
            "age": Slot(value=35),
            "insurance": Slot(value=True),
            "admission_date": Slot(value=date(2026, 12, 1)),
            "discharge_date": Slot(value=date(2026, 12, 3)),
            "assigned_doctor": Slot(value=instances["Dr_Mehta"]),
            "attending_doctor": Slot(value=instances["Dr_Mehta"]),
            "admitted_to": Slot(value=instances["Ward_B2"]),
        }
    )

    instances["Bed_B2_01"] = Frame(
        "Bed_B2_01", parents=[classes["Bed"]],
        slots={
            "bed_id": Slot(value="B2-01"),
            "located_in": Slot(value=instances["Ward_B2"]),
            "occupied_by": Slot(value=instances["Ravi_ICU"]),
        }
    )

    # Establish frame-valued relations.
    instances["Dr_Mehta"].add_to_slot("treats", instances["Ravi_ICU"])
    instances["Cardiology"].add_to_slot("doctors", instances["Dr_Mehta"])
    instances["Cardiology"].add_to_slot("wards", instances["Ward_B2"])
    instances["Ravi_ICU"].set("assigned_bed", instances["Bed_B2_01"])
    instances["Ward_B2"].add_to_slot(
        "beds_occupied", instances["Bed_B2_01"]
    )

    # Check required fields on completed instances.
    instances["Dr_Mehta"].validate_required_slots()
    instances["Bed_B2_01"].validate_required_slots()

    return {
        "classes": classes,
        "instances": instances,
        "all": {**classes, **instances},
    }


# ============================================================================
# 4. DEMONSTRATION
# ============================================================================

def print_section(title):
    print("\n" + "=" * 67)
    print(title)
    print("=" * 67)


def run_demonstration():
    kb = build_hospital_knowledge_base()
    classes = kb["classes"]
    instances = kb["instances"]

    ravi = instances["Ravi_ICU"]
    doctor = instances["Dr_Mehta"]
    ward = instances["Ward_B2"]
    original_bed = instances["Bed_B2_01"]

    print_section("1. HOSPITAL FRAME KNOWLEDGE BASE")
    print(f"Total class frames: {len(classes)}")
    print(f"Total instance frames: {len(instances)}")
    print("\nClass hierarchy:")
    print("Person")
    print("  |-- Patient")
    print("  |     |-- OutPatient")
    print("  |     |-- InPatient")
    print("  |           |-- ICUPatient")
    print("  |")
    print("  |-- HospitalStaff")
    print("        |-- Doctor")
    print("        |-- Nurse")
    print("        |-- AdminStaff")
    print("\nStaffPatient inherits from HospitalStaff and Patient.")

    print_section("2. INHERITANCE AND DEFAULT VALUES")
    outpatient = Frame("OutPatient_Example", parents=[classes["OutPatient"]])
    inpatient = Frame("InPatient_Example", parents=[classes["InPatient"]])
    print("Outpatient visitor allowance:", outpatient.get("visitors_allowed"))
    print("Inpatient visitor allowance:", inpatient.get("visitors_allowed"))
    print("ICU patient visitor allowance:", ravi.get("visitors_allowed"))
    print("Default inpatient bed charge: Rs.", inpatient.get("daily_bed_charge"))
    print("Outpatient consultation fee: Rs.", outpatient.get("consultation_fee"))

    print_section("3. PATIENT INSTANCE: RAVI SHARMA")
    print("Patient name:", ravi.get("name"))
    print("Patient ID:", ravi.get("patient_id"))
    print("Age:", ravi.get("age"))
    print("Insurance:", ravi.get("insurance"))
    print("Admitted to:", ravi.get("admitted_to").get("ward_name"))
    print("Assigned doctor:", ravi.get("assigned_doctor").get("name"))
    print("Assigned bed:", ravi.get("assigned_bed").get("bed_id"))

    print_section("4. PART B(a): ICU VISITOR POLICY")
    print("Normal patient visitor limit:", outpatient.get("visitors_allowed"))
    print("ICU patient visitor limit:", ravi.get("visitors_allowed"))
    print("Explanation: ICUPatient's more specific default (1) overrides "
          "Patient's default (2).")

    print_section("5. PART B(b): INSURANCE-BASED BILL CALCULATION")
    print("Insurance status:", ravi.get("insurance"))
    copay = ravi.get("co_pay")
    print("Conditional co-payment:", copay * 100, "%")
    stay = ravi.get("length_of_stay")
    print("Length of stay:", stay, "days")
    daily_charge = ravi.get("daily_bed_charge")
    print("Daily bed charge: Rs.", daily_charge)
    print("Total patient bill: Rs.", ravi.get("total_bill"))

    print_section("6. PART B(c): MULTIPLE INHERITANCE")
    staff_patient = classes["StaffPatient"]
    print("StaffPatient is a HospitalStaff:", staff_patient.is_a("HospitalStaff"))
    print("StaffPatient is a Patient:", staff_patient.is_a("Patient"))
    print("Record access permission:", staff_patient.get("can_view_records"))
    print("Staff discount:", staff_patient.get("staff_discount") * 100, "%")
    print("Conflict resolution: local own_only override takes precedence "
          "over both inherited definitions (least privilege).")

    print_section("7. IF-NEEDED DEMON DEMONSTRATION")
    print("Requesting Ravi's total bill again:")
    print("Total bill: Rs.", ravi.get("total_bill"))
    print("The calculation runs when the slot is requested; it is not cached.")

    print_section("8. IF-ADDED DEMON: WARD CAPACITY")
    second_bed = Frame(
        "Bed_B2_02", parents=[classes["Bed"]],
        slots={
            "bed_id": Slot(value="B2-02"),
            "located_in": Slot(value=ward),
            "bed_status": Slot(value="Available"),
        }
    )
    third_bed = Frame(
        "Bed_B2_03", parents=[classes["Bed"]],
        slots={
            "bed_id": Slot(value="B2-03"),
            "located_in": Slot(value=ward),
            "bed_status": Slot(value="Available"),
        }
    )
    print("Ward capacity:", ward.get("capacity"))
    print("\nAdding second bed:")
    ward.add_to_slot("beds_occupied", second_bed)
    print("\nAttempting to add third bed:")
    ward.add_to_slot("beds_occupied", third_bed)
    print("Beds currently assigned:",
          [bed.get("bed_id") for bed in ward.get("beds_occupied")])

    print_section("9. IF-REMOVED DEMON: BED RELEASE")
    print("Removing the original bed B2-01:")
    ward.remove_from_slot("beds_occupied", original_bed)
    print("Original bed status:", original_bed.get("bed_status"))
    print("Ravi's assigned bed after removal:", ravi.get("assigned_bed"))
    print("\nAdding the previously rejected third bed:")
    ward.add_to_slot("beds_occupied", third_bed)
    print("Current occupied beds:",
          [bed.get("bed_id") for bed in ward.get("beds_occupied")])

    print_section("10. HOSPITAL RELATIONSHIPS")
    print("Doctor:", doctor.get("name"))
    print("Doctor's department:",
          doctor.get("department").get("department_name"))
    print("Patients treated by Dr Mehta:",
          [patient.get("name") for patient in doctor.get("treats")])
    print("Ward:", ward.get("ward_name"))
    print("Beds remaining in ward:", len(ward.get("beds_occupied")))

    print_section("EXECUTION COMPLETED SUCCESSFULLY")


# ============================================================================
# 5. EMBEDDED AUTOMATED TESTS (OPTIONAL: --test)
# ============================================================================

class HospitalFrameSystemTests(unittest.TestCase):
    def setUp(self):
        self.kb = build_hospital_knowledge_base()
        self.classes = self.kb["classes"]
        self.instances = self.kb["instances"]
        self.ravi = self.instances["Ravi_ICU"]
        self.ward = self.instances["Ward_B2"]
        self.original_bed = self.instances["Bed_B2_01"]

    def test_knowledge_base_counts(self):
        self.assertEqual(len(self.classes), 14)
        self.assertEqual(len(self.instances), 5)

    def test_inheritance_chain(self):
        icu = self.classes["ICUPatient"]
        self.assertTrue(icu.is_a("Patient"))
        self.assertTrue(icu.is_a("Person"))
        self.assertTrue(self.classes["Doctor"].is_a("HospitalStaff"))

    def test_visitor_defaults_and_exception(self):
        outpatient = Frame("OP_Test", parents=[self.classes["OutPatient"]])
        self.assertEqual(outpatient.get("visitors_allowed"), 2)
        self.assertEqual(self.ravi.get("visitors_allowed"), 1)

    def test_inpatient_bed_charge_default(self):
        inpatient = Frame("IP_Test", parents=[self.classes["InPatient"]])
        self.assertEqual(inpatient.get("daily_bed_charge"), 3000)

    def test_insurance_copay(self):
        self.assertEqual(self.ravi.get("co_pay"), 0.20)
        uninsured = Frame(
            "Uninsured_Test",
            parents=[self.classes["InPatient"]],
            slots={
                "insurance": Slot(value=False),
                "admission_date": Slot(value=date(2026, 12, 1)),
                "discharge_date": Slot(value=date(2026, 12, 3)),
            },
        )
        self.assertEqual(uninsured.get("co_pay"), 1.0)

    def test_length_of_stay_and_bill(self):
        self.assertEqual(self.ravi.get("length_of_stay"), 2)
        self.assertEqual(self.ravi.get("total_bill"), 1200.0)

    def test_multiple_inheritance_conflict_resolution(self):
        staff_patient = self.classes["StaffPatient"]
        self.assertTrue(staff_patient.is_a("HospitalStaff"))
        self.assertTrue(staff_patient.is_a("Patient"))
        self.assertEqual(staff_patient.get("can_view_records"), "own_only")

    def test_if_added_capacity_rejection(self):
        second = Frame(
            "Test_Bed_02", parents=[self.classes["Bed"]],
            slots={
                "bed_id": Slot(value="T-02"),
                "located_in": Slot(value=self.ward),
            },
        )
        third = Frame(
            "Test_Bed_03", parents=[self.classes["Bed"]],
            slots={
                "bed_id": Slot(value="T-03"),
                "located_in": Slot(value=self.ward),
            },
        )
        self.assertTrue(self.ward.add_to_slot("beds_occupied", second))
        self.assertFalse(self.ward.add_to_slot("beds_occupied", third))
        self.assertEqual(len(self.ward.get("beds_occupied")), 2)

    def test_if_removed_releases_bed(self):
        self.assertTrue(
            self.ward.remove_from_slot("beds_occupied", self.original_bed)
        )
        self.assertEqual(self.original_bed.get("bed_status"), "Available")
        self.assertIsNone(self.ravi.get("assigned_bed"))

    def test_range_validation(self):
        with self.assertRaises(ValueError):
            Frame(
                "Invalid_Person",
                slots={
                    "age": Slot(
                        value=150,
                        slot_type="Integer",
                        value_range=(0, 120),
                        python_type=int,
                    )
                },
            )


def run_tests():
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(
        HospitalFrameSystemTests
    )
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return result.wasSuccessful()


if __name__ == "__main__":
    if "--test" in sys.argv:
        success = run_tests()
        sys.exit(0 if success else 1)
    run_demonstration()
