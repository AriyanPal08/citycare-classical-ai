
from src.frame_engine import Frame, Slot


# 1. Create the Person frame
Person = Frame(
    "Person",
    slots={
        "name": Slot(slot_type=str),
        "age": Slot(default=30, slot_type=int,
                    value_range=(0, 120),
                    python_type=int)
    }
)

# 2. Patient inherits Person
Patient = Frame(
    "Patient",
    parents=[Person],
    slots={
        "visitors_allowed": Slot(
            default=2,
            slot_type=int,
            value_range=(0, 10),
            python_type=int
        ),
        "can_view_records": Slot(default="own_only")
    }
)

# 3. ICU Patient inherits Patient
ICUPatient = Frame(
    "ICUPatient",
    parents=[Patient],
    slots={
        "visitors_allowed": Slot(
            default=1,
            slot_type=int,
            value_range=(0, 1),
            python_type=int
        )
    }
)

# 4. Test inheritance and exception
print("CLASSICAL AI - FRAME ENGINE TEST")
print("-" * 40)

print("Patient visitor limit:",
      Patient.get("visitors_allowed"))

print("ICU visitor limit:",
      ICUPatient.get("visitors_allowed"))

print("Inherited patient access:",
      ICUPatient.get("can_view_records"))

print("Inherited person age:",
      ICUPatient.get("age"))

print("-" * 40)

# 5. Test multiple inheritance
HospitalStaff = Frame(
    "HospitalStaff",
    parents=[Person],
    slots={
        "can_view_records": Slot(default="all_patients")
    }
)

StaffPatient = Frame(
    "StaffPatient",
    parents=[HospitalStaff, Patient],
    slots={
        "can_view_records": Slot(default="own_only")
    }
)

print("StaffPatient access:",
      StaffPatient.get("can_view_records"))
