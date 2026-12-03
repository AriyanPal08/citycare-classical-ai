
from datetime import date

from src.frame_engine import Frame, Slot


# ============================================================
# PART 1: DEMONS
# ============================================================

def calculate_length_of_stay(patient):
    """Calculate the number of billable hospital days."""
    admission = patient.get("admission_date")
    discharge = patient.get("discharge_date")

    if not isinstance(admission, date):
        raise ValueError("A valid admission date is required.")

    if not isinstance(discharge, date):
        raise ValueError("A valid discharge date is required.")

    days = (discharge - admission).days

    if days < 0:
        raise ValueError("Discharge date cannot precede admission date.")

    return max(1, days)


def calculate_co_pay(patient):
    """Calculate the insured patient's co-payment percentage."""
    if patient.get("insurance") is True:
        return 0.20

    return 1.0


def calculate_total_bill(patient):
    """Calculate the patient's total bed charge."""
    days = patient.get("length_of_stay")
    daily_charge = patient.get("daily_bed_charge")
    co_pay = patient.get("co_pay")

    return round(days * daily_charge * co_pay, 2)


def calculate_available_beds(ward):
    """Calculate the number of unoccupied beds."""
    capacity = ward.get("capacity")
    occupied = ward.get("beds_occupied")

    return capacity - len(occupied)


def check_ward_capacity(ward, new_bed, current_beds):
    """IF-ADDED demon: prevent a ward from exceeding its capacity."""
    capacity = ward.get("capacity")

    if len(current_beds) >= capacity:
        print(
            f"[REJECTED] {ward.name} is full. "
            f"Capacity: {capacity} beds."
        )
        return False

    if new_bed.get("located_in") is not ward:
        print(
            f"[REJECTED] {new_bed.name} does not belong to "
            f"{ward.name}."
        )
        return False

    new_bed.set("bed_status", "Occupied")

    print(
        f"[ACCEPTED] {new_bed.name} can be assigned to {ward.name}."
    )
    return True


def release_bed(ward, removed_bed, remaining_beds):
    """IF-REMOVED demon: release a bed and update patient assignment."""
    removed_bed.set("bed_status", "Available")

    patient = removed_bed.get("occupied_by")

    if isinstance(patient, Frame):
        patient.set("assigned_bed", None)

    removed_bed.set("occupied_by", None)

    print(
        f"[RELEASED] {removed_bed.name} is now available in {ward.name}."
    )

    print(
        f"[AVAILABLE] Beds remaining: "
        f"{calculate_available_beds(ward)}"
    )


# ============================================================
# PART 2: CLASS FRAMES
# ============================================================

def build_hospital_knowledge_base():

    classes = {}

    # --------------------------------------------------------
    # Person
    # --------------------------------------------------------

    classes["Person"] = Frame(
        "Person",
        slots={
            "person_id": Slot(
                slot_type="String",
                python_type=str
            ),
            "name": Slot(
                slot_type="String",
                python_type=str
            ),
            "age": Slot(
                default=0,
                slot_type="Integer",
                value_range=(0, 120),
                python_type=int
            ),
            "gender": Slot(
                slot_type="String",
                python_type=str
            ),
            "contact": Slot(
                slot_type="String",
                python_type=str
            ),
        }
    )

    # --------------------------------------------------------
    # Patient
    # --------------------------------------------------------

    classes["Patient"] = Frame(
        "Patient",
        parents=[classes["Person"]],
        slots={
            "patient_id": Slot(
                slot_type="String",
                python_type=str
            ),
            "visitors_allowed": Slot(
                default=2,
                slot_type="Integer",
                value_range=(0, 20),
                python_type=int
            ),
            "can_view_records": Slot(
                default="own_only",
                slot_type="String"
            ),
            "medical_history": Slot(
                default=[],
                slot_type="List",
                cardinality=(0, None),
                item_type=Frame
            ),
            "assigned_doctor": Slot(
                slot_type="Frame",
                python_type=Frame
            ),
            "admitted_to": Slot(
                slot_type="Frame",
                python_type=Frame
            ),
        }
    )

    # --------------------------------------------------------
    # OutPatient
    # --------------------------------------------------------

    classes["OutPatient"] = Frame(
        "OutPatient",
        parents=[classes["Patient"]],
        slots={
            "appointment_required": Slot(
                default=True,
                slot_type="Boolean",
                python_type=bool
            ),
            "consultation_fee": Slot(
                default=500,
                slot_type="Currency",
                value_range=(0, None),
                python_type=(int, float)
            ),
        }
    )

    # --------------------------------------------------------
    # InPatient
    # --------------------------------------------------------

    classes["InPatient"] = Frame(
        "InPatient",
        parents=[classes["Patient"]],
        slots={
            "daily_bed_charge": Slot(
                default=3000,
                slot_type="Currency",
                value_range=(0, None),
                python_type=(int, float)
            ),
            "insurance": Slot(
                default=False,
                slot_type="Boolean",
                python_type=bool
            ),
            "co_pay": Slot(
                slot_type="Percentage",
                value_range=(0, 1),
                python_type=(int, float),
                if_needed=calculate_co_pay
            ),
            "attending_doctor": Slot(
                slot_type="Frame",
                python_type=Frame
            ),
            "assigned_bed": Slot(
                slot_type="Frame",
                python_type=Frame
            ),
            "admission_date": Slot(
                slot_type="Date",
                python_type=date,
                required=True
            ),
            "discharge_date": Slot(
                default=None,
                slot_type="Date"
            ),
            "length_of_stay": Slot(
                slot_type="Integer",
                value_range=(1, None),
                python_type=int,
                if_needed=calculate_length_of_stay
            ),
            "total_bill": Slot(
                slot_type="Currency",
                value_range=(0, None),
                python_type=(int, float),
                if_needed=calculate_total_bill
            ),
        }
    )

    # --------------------------------------------------------
    # ICUPatient
    # --------------------------------------------------------

    classes["ICUPatient"] = Frame(
        "ICUPatient",
        parents=[classes["InPatient"]],
        slots={
            "visitors_allowed": Slot(
                default=1,
                slot_type="Integer",
                value_range=(0, 20),
                python_type=int
            ),
            "monitoring_required": Slot(
                default=True,
                slot_type="Boolean",
                python_type=bool
            ),
            "nurse_assigned": Slot(
                slot_type="Frame",
                python_type=Frame
            ),
            "life_support_required": Slot(
                default=False,
                slot_type="Boolean",
                python_type=bool
            ),
        }
    )

    # --------------------------------------------------------
    # HospitalStaff
    # --------------------------------------------------------

    classes["HospitalStaff"] = Frame(
        "HospitalStaff",
        parents=[classes["Person"]],
        slots={
            "employee_id": Slot(
                slot_type="String",
                python_type=str
            ),
            "department": Slot(
                slot_type="Frame",
                python_type=Frame
            ),
            "can_view_records": Slot(
                default="all_patients",
                slot_type="String"
            ),
            "salary": Slot(
                slot_type="Currency",
                value_range=(0, None),
                python_type=(int, float)
            ),
            "designation": Slot(
                slot_type="String",
                python_type=str
            ),
        }
    )

    # --------------------------------------------------------
    # Doctor
    # --------------------------------------------------------

    classes["Doctor"] = Frame(
        "Doctor",
        parents=[classes["HospitalStaff"]],
        slots={
            "specialization": Slot(
                slot_type="String",
                python_type=str
            ),
            "department": Slot(
                slot_type="Frame",
                python_type=Frame,
                cardinality=(1, 1),
                required=True
            ),
            "treats": Slot(
                default=[],
                slot_type="List",
                cardinality=(0, None),
                item_type=Frame
            ),
            "license_number": Slot(
                slot_type="String",
                python_type=str
            ),
        }
    )

    # --------------------------------------------------------
    # Nurse
    # --------------------------------------------------------

    classes["Nurse"] = Frame(
        "Nurse",
        parents=[classes["HospitalStaff"]],
        slots={
            "shift": Slot(
                slot_type="String",
                allowed_values=["Morning", "Evening", "Night"]
            ),
            "assigned_ward": Slot(
                slot_type="Frame",
                python_type=Frame
            ),
        }
    )

    # --------------------------------------------------------
    # AdminStaff
    # --------------------------------------------------------

    classes["AdminStaff"] = Frame(
        "AdminStaff",
        parents=[classes["HospitalStaff"]],
        slots={
            "administrative_role": Slot(
                slot_type="String",
                python_type=str
            ),
        }
    )

    # --------------------------------------------------------
    # StaffPatient: multiple inheritance
    # --------------------------------------------------------

    classes["StaffPatient"] = Frame(
        "StaffPatient",
        parents=[
            classes["HospitalStaff"],
            classes["Patient"]
        ],
        slots={
            "can_view_records": Slot(
                default="own_only",
                slot_type="String"
            ),
            "staff_discount": Slot(
                default=0.10,
                slot_type="Percentage",
                value_range=(0, 1),
                python_type=(int, float)
            ),
        }
    )

    # --------------------------------------------------------
    # Ward
    # --------------------------------------------------------

    classes["Ward"] = Frame(
        "Ward",
        slots={
            "ward_id": Slot(
                slot_type="String",
                python_type=str
            ),
            "ward_name": Slot(
                slot_type="String",
                python_type=str
            ),
            "capacity": Slot(
                default=2,
                slot_type="Integer",
                value_range=(1, None),
                python_type=int
            ),
            "beds_occupied": Slot(
                default=[],
                slot_type="List",
                cardinality=(0, None),
                item_type=Frame,
                if_added=check_ward_capacity,
                if_removed=release_bed
            ),
            "department": Slot(
                slot_type="Frame",
                python_type=Frame
            ),
        }
    )

    # --------------------------------------------------------
    # Bed
    # --------------------------------------------------------

    classes["Bed"] = Frame(
        "Bed",
        slots={
            "bed_id": Slot(
                slot_type="String",
                python_type=str
            ),
            "bed_status": Slot(
                default="Available",
                slot_type="String",
                allowed_values=["Available", "Occupied", "Maintenance"]
            ),
            "located_in": Slot(
                slot_type="Frame",
                python_type=Frame,
                required=True
            ),
            "occupied_by": Slot(
                slot_type="Frame",
                python_type=Frame
            ),
        }
    )

    # --------------------------------------------------------
    # Department
    # --------------------------------------------------------

    classes["Department"] = Frame(
        "Department",
        slots={
            "department_id": Slot(
                slot_type="String",
                python_type=str
            ),
            "department_name": Slot(
                slot_type="String",
                python_type=str
            ),
            "doctors": Slot(
                default=[],
                slot_type="List",
                cardinality=(0, None),
                item_type=Frame
            ),
            "wards": Slot(
                default=[],
                slot_type="List",
                cardinality=(0, None),
                item_type=Frame
            ),
        }
    )

    # --------------------------------------------------------
    # Appointment
    # --------------------------------------------------------

    classes["Appointment"] = Frame(
        "Appointment",
        slots={
            "appointment_id": Slot(
                slot_type="String",
                python_type=str
            ),
            "patient": Slot(
                slot_type="Frame",
                python_type=Frame,
                required=True
            ),
            "doctor": Slot(
                slot_type="Frame",
                python_type=Frame,
                required=True
            ),
            "appointment_date": Slot(
                slot_type="Date",
                python_type=date
            ),
            "appointment_status": Slot(
                default="Scheduled",
                slot_type="String",
                allowed_values=[
                    "Scheduled",
                    "Completed",
                    "Cancelled"
                ]
            ),
        }
    )

    # ========================================================
    # PART 3: INSTANCE FRAMES
    # ========================================================

    instances = {}

    # Department instance

    instances["Cardiology"] = Frame(
        "Cardiology",
        parents=[classes["Department"]],
        slots={
            "department_id": Slot(value="D01"),
            "department_name": Slot(value="Cardiology"),
        }
    )

    # Doctor instance

    instances["Dr_Mehta"] = Frame(
        "Dr_Mehta",
        parents=[classes["Doctor"]],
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

    # ICU Ward instance

    instances["Ward_B2"] = Frame(
        "Ward_B2",
        parents=[classes["Ward"]],
        slots={
            "ward_id": Slot(value="W-B2"),
            "ward_name": Slot(value="ICU Ward B2"),
            "capacity": Slot(value=2),
            "department": Slot(value=instances["Cardiology"]),
        }
    )

    # ICU Patient instance

    instances["Ravi_ICU"] = Frame(
        "Ravi_ICU",
        parents=[classes["ICUPatient"]],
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

    # Bed instance

    instances["Bed_B2_01"] = Frame(
        "Bed_B2_01",
        parents=[classes["Bed"]],
        slots={
            "bed_id": Slot(value="B2-01"),
            "located_in": Slot(value=instances["Ward_B2"]),
            "occupied_by": Slot(value=instances["Ravi_ICU"]),
        }
    )

    # Establish relationships between instances.

    instances["Dr_Mehta"].add_to_slot(
        "treats",
        instances["Ravi_ICU"]
    )

    instances["Cardiology"].add_to_slot(
        "doctors",
        instances["Dr_Mehta"]
    )

    instances["Cardiology"].add_to_slot(
        "wards",
        instances["Ward_B2"]
    )

    instances["Ravi_ICU"].set(
        "assigned_bed",
        instances["Bed_B2_01"]
    )

    instances["Ward_B2"].add_to_slot(
        "beds_occupied",
        instances["Bed_B2_01"]
    )

    return {
        "classes": classes,
        "instances": instances,
        "all": {**classes, **instances}
    }
