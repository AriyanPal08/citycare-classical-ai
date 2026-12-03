
"""
CITYCARE HOSPITAL KNOWLEDGE BASE

Part A:
- 14 class frames
- 5 principal instance frames
- Inherited defaults and exceptions
- Frame-valued slots
- Three procedural attachments
- Multiple inheritance

All data is fictional and used for academic demonstration.
"""

from datetime import date

from src.frame_engine import Frame, Slot


# =====================================================
# PROCEDURAL ATTACHMENT FUNCTIONS
# =====================================================

def calculate_length_of_stay(patient):
    """Calculate billable stay from admission and discharge dates."""

    admission = patient.get("admission_date")
    discharge = patient.get("discharge_date")

    if not isinstance(admission, date):
        raise ValueError("Admission date is required")

    if not isinstance(discharge, date):
        raise ValueError("Discharge date is required")

    days = (discharge - admission).days

    if days < 0:
        raise ValueError("Discharge cannot precede admission")

    # Minimum one billable day for same-day admission/discharge.
    return max(1, days)


def calculate_co_pay(patient):
    """Conditional default based on insurance status."""

    if patient.get("insurance") is True:
        return 0.20

    return 1.00


def calculate_total_bill(patient):
    """Calculate the patient's total bed charge."""

    days = patient.get("length_of_stay")
    daily_charge = patient.get("daily_bed_charge")
    co_pay = patient.get("co_pay")

    return round(days * daily_charge * co_pay, 2)


def calculate_available_beds(ward):
    """Compute available beds from ward capacity and occupancy."""

    capacity = ward.get("capacity")
    occupied = len(ward.get("beds_occupied"))

    return capacity - occupied


def check_ward_capacity(ward, new_bed, current_beds):
    """
    if-added demon.

    Reject a bed addition when:
    - Ward capacity has been reached.
    - The proposed bed belongs to another ward.
    """

    capacity = ward.get("capacity")

    if len(current_beds) >= capacity:
        print(
            f"[REJECTED] {ward.name} has reached "
            f"its capacity of {capacity}."
        )
        return False

    if new_bed.get("located_in") is not ward:
        print("[REJECTED] Bed belongs to another ward.")
        return False

    print(
        f"[ACCEPTED] {new_bed.get('bed_id')} "
        f"can be assigned to {ward.name}."
    )

    new_bed.set("bed_status", "Occupied")

    return True


def release_bed(ward, removed_bed, remaining_beds):
    """
    if-removed demon.

    Release the bed and clear the patient's bed association.
    """

    removed_bed.set("bed_status", "Available")

    patient = removed_bed.get("occupied_by")

    if isinstance(patient, Frame):
        patient.set("assigned_bed", None)

    removed_bed.set("occupied_by", None)

    available = ward.get("capacity") - len(remaining_beds)

    print(f"[DISCHARGE] Bed {removed_bed.get('bed_id')} released.")
    print(f"[WARD] Available beds: {available}")


# =====================================================
# BUILD THE COMPLETE KNOWLEDGE BASE
# =====================================================

def build_hospital_knowledge_base():

    # -------------------------------------------------
    # 1. PERSON
    # -------------------------------------------------

    Person = Frame(
        "Person",
        slots={
            "person_id": Slot(
                slot_type="String",
                python_type=str,
                required=True
            ),
            "name": Slot(
                slot_type="String",
                python_type=str,
                required=True
            ),
            "age": Slot(
                default=0,
                slot_type="Integer",
                python_type=int,
                value_range=(0, 120)
            ),
            "gender": Slot(
                default="Unspecified",
                slot_type="String",
                python_type=str
            ),
            "contact_number": Slot(
                default="Not provided",
                slot_type="String",
                python_type=str
            )
        }
    )

    # -------------------------------------------------
    # 2. PATIENT
    # -------------------------------------------------

    Patient = Frame(
        "Patient",
        parents=[Person],
        slots={
            "patient_id": Slot(
                slot_type="String",
                python_type=str,
                required=True
            ),
            "visitors_allowed": Slot(
                default=2,
                slot_type="Integer",
                python_type=int,
                value_range=(0, 10)
            ),
            "can_view_records": Slot(
                default="own_only",
                slot_type="AccessPolicy",
                allowed_values=["own_only", "all_patients"]
            ),
            "medical_history": Slot(
                default=[],
                slot_type="List of medical records",
                item_type=str,
                cardinality=(0, None)
            ),
            "assigned_doctor": Slot(
                default=None,
                slot_type="Doctor frame",
                python_type=Frame,
                cardinality=(0, 1)
            ),
            "admitted_to": Slot(
                default=None,
                slot_type="Ward frame",
                python_type=Frame,
                cardinality=(0, 1)
            )
        }
    )

    # -------------------------------------------------
    # 3. OUTPATIENT
    # -------------------------------------------------

    OutPatient = Frame(
        "OutPatient",
        parents=[Patient],
        slots={
            "appointment_required": Slot(
                default=True,
                slot_type="Boolean",
                python_type=bool
            ),
            "consultation_fee": Slot(
                default=500,
                slot_type="Integer",
                python_type=int,
                value_range=(0, None)
            )
        }
    )

    # -------------------------------------------------
    # 4. INPATIENT
    # -------------------------------------------------

    InPatient = Frame(
        "InPatient",
        parents=[Patient],
        slots={
            "daily_bed_charge": Slot(
                default=3000,
                slot_type="Integer",
                python_type=int,
                value_range=(0, None)
            ),
            "insurance": Slot(
                default=False,
                slot_type="Boolean",
                python_type=bool
            ),
            "co_pay": Slot(
                slot_type="Percentage",
                value_range=(0.0, 1.0),
                if_needed=calculate_co_pay
            ),
            "attending_doctor": Slot(
                default=None,
                slot_type="Doctor frame",
                python_type=Frame,
                cardinality=(0, 1)
            ),
            "assigned_bed": Slot(
                default=None,
                slot_type="Bed frame",
                python_type=Frame,
                cardinality=(0, 1)
            ),
            "admission_date": Slot(
                slot_type="Date",
                python_type=date,
                required=True
            ),
            "discharge_date": Slot(
                default=None,
                slot_type="Date",
                python_type=date
            ),
            "length_of_stay": Slot(
                slot_type="Computed Integer",
                python_type=int,
                value_range=(1, None),
                if_needed=calculate_length_of_stay
            ),
            "total_bill": Slot(
                slot_type="Computed Currency",
                python_type=float,
                value_range=(0, None),
                if_needed=calculate_total_bill
            )
        }
    )

    # -------------------------------------------------
    # 5. ICU PATIENT
    # -------------------------------------------------

    ICUPatient = Frame(
        "ICUPatient",
        parents=[InPatient],
        slots={
            "visitors_allowed": Slot(
                default=1,
                slot_type="Integer",
                python_type=int,
                value_range=(0, 1)
            ),
            "monitoring_required": Slot(
                default=True,
                slot_type="Boolean",
                python_type=bool
            ),
            "nurse_assigned": Slot(
                default=None,
                slot_type="Nurse frame",
                python_type=Frame
            ),
            "life_support_required": Slot(
                default=False,
                slot_type="Boolean",
                python_type=bool
            )
        }
    )

    # -------------------------------------------------
    # 6. HOSPITAL STAFF
    # -------------------------------------------------

    HospitalStaff = Frame(
        "HospitalStaff",
        parents=[Person],
        slots={
            "employee_id": Slot(
                slot_type="String",
                python_type=str,
                required=True
            ),
            "department": Slot(
                default=None,
                slot_type="Department frame",
                python_type=Frame
            ),
            "can_view_records": Slot(
                default="all_patients",
                slot_type="AccessPolicy",
                allowed_values=["own_only", "all_patients"]
            ),
            "salary": Slot(
                default=0,
                slot_type="Number",
                python_type=(int, float),
                value_range=(0, None)
            ),
            "designation": Slot(
                default="Staff",
                slot_type="String",
                python_type=str
            )
        }
    )

    # -------------------------------------------------
    # 7. DOCTOR
    # -------------------------------------------------

    Doctor = Frame(
        "Doctor",
        parents=[HospitalStaff],
        slots={
            "specialization": Slot(
                default="General Medicine",
                slot_type="String",
                python_type=str
            ),
            "department": Slot(
                slot_type="Department frame",
                python_type=Frame,
                cardinality=(1, 1),
                required=True
            ),
            "treats": Slot(
                default=[],
                slot_type="List of Patient frames",
                item_type=Frame,
                cardinality=(0, None)
            ),
            "license_number": Slot(
                slot_type="String",
                python_type=str,
                required=True
            )
        }
    )

    # -------------------------------------------------
    # 8. NURSE
    # -------------------------------------------------

    Nurse = Frame(
        "Nurse",
        parents=[HospitalStaff],
        slots={
            "assigned_ward": Slot(
                default=None,
                slot_type="Ward frame",
                python_type=Frame
            ),
            "shift": Slot(
                default="Day",
                slot_type="String",
                allowed_values=["Day", "Night", "Rotational"]
            ),
            "assigned_patients": Slot(
                default=[],
                slot_type="List of Patient frames",
                item_type=Frame,
                cardinality=(0, None)
            )
        }
    )

    # -------------------------------------------------
    # 9. ADMIN STAFF
    # -------------------------------------------------

    AdminStaff = Frame(
        "AdminStaff",
        parents=[HospitalStaff],
        slots={
            "administrative_role": Slot(
                default="Reception",
                slot_type="String",
                python_type=str
            ),
            "manages_appointments": Slot(
                default=True,
                slot_type="Boolean",
                python_type=bool
            ),
            "manages_billing": Slot(
                default=False,
                slot_type="Boolean",
                python_type=bool
            )
        }
    )

    # -------------------------------------------------
    # 10. STAFF PATIENT - MULTIPLE INHERITANCE
    # -------------------------------------------------

    StaffPatient = Frame(
        "StaffPatient",
        parents=[HospitalStaff, Patient],
        slots={
            "can_view_records": Slot(
                default="own_only",
                slot_type="AccessPolicy",
                allowed_values=["own_only", "all_patients"],
                conflict_resolution="Explicit local override"
            ),
            "staff_discount": Slot(
                default=0.10,
                slot_type="Percentage",
                value_range=(0.0, 1.0)
            )
        }
    )

    # -------------------------------------------------
    # 11. WARD
    # -------------------------------------------------

    Ward = Frame(
        "Ward",
        slots={
            "ward_id": Slot(
                slot_type="String",
                python_type=str,
                required=True
            ),
            "ward_name": Slot(
                slot_type="String",
                python_type=str,
                required=True
            ),
            "ward_type": Slot(
                default="General",
                slot_type="String",
                python_type=str
            ),
            "capacity": Slot(
                default=20,
                slot_type="Integer",
                python_type=int,
                value_range=(1, None)
            ),
            "beds_occupied": Slot(
                default=[],
                slot_type="List of Bed frames",
                item_type=Frame,
                cardinality=(0, None),
                if_added=check_ward_capacity,
                if_removed=release_bed
            ),
            "available_beds": Slot(
                slot_type="Computed Integer",
                python_type=int,
                value_range=(0, None),
                if_needed=calculate_available_beds
            ),
            "department": Slot(
                default=None,
                slot_type="Department frame",
                python_type=Frame
            )
        }
    )

    # -------------------------------------------------
    # 12. BED
    # -------------------------------------------------

    Bed = Frame(
        "Bed",
        slots={
            "bed_id": Slot(
                slot_type="String",
                python_type=str,
                required=True
            ),
            "bed_status": Slot(
                default="Available",
                slot_type="String",
                allowed_values=["Available", "Occupied"]
            ),
            "bed_type": Slot(
                default="Standard",
                slot_type="String",
                allowed_values=["Standard", "ICU"]
            ),
            "located_in": Slot(
                slot_type="Ward frame",
                python_type=Frame,
                cardinality=(1, 1)
            ),
            "occupied_by": Slot(
                default=None,
                slot_type="InPatient frame",
                python_type=Frame,
                cardinality=(0, 1)
            )
        }
    )

    # -------------------------------------------------
    # 13. DEPARTMENT
    # -------------------------------------------------

    Department = Frame(
        "Department",
        slots={
            "department_id": Slot(
                slot_type="String",
                python_type=str,
                required=True
            ),
            "department_name": Slot(
                slot_type="String",
                python_type=str,
                required=True
            ),
            "doctors": Slot(
                default=[],
                slot_type="List of Doctor frames",
                item_type=Frame,
                cardinality=(0, None)
            ),
            "nurses": Slot(
                default=[],
                slot_type="List of Nurse frames",
                item_type=Frame,
                cardinality=(0, None)
            ),
            "head_doctor": Slot(
                default=None,
                slot_type="Doctor frame",
                python_type=Frame
            )
        }
    )

    # -------------------------------------------------
    # 14. APPOINTMENT
    # -------------------------------------------------

    Appointment = Frame(
        "Appointment",
        slots={
            "appointment_id": Slot(
                slot_type="String",
                python_type=str,
                required=True
            ),
            "patient": Slot(
                slot_type="Patient frame",
                python_type=Frame,
                cardinality=(1, 1)
            ),
            "doctor": Slot(
                slot_type="Doctor frame",
                python_type=Frame,
                cardinality=(1, 1)
            ),
            "appointment_date": Slot(
                slot_type="Date",
                python_type=date,
                required=True
            ),
            "status": Slot(
                default="Scheduled",
                slot_type="String",
                allowed_values=[
                    "Scheduled", "Completed", "Cancelled"
                ]
            )
        }
    )

    # =================================================
    # INSTANCE FRAMES
    # =================================================

    # Instance 1: Cardiology Department

    Cardiology = Frame(
        "Cardiology",
        parents=[Department],
        slots={
            "department_id": Slot(value="D01", python_type=str),
            "department_name": Slot(value="Cardiology", python_type=str)
        }
    )

    # Instance 2: Dr Mehta

    Dr_Mehta = Frame(
        "Dr_Mehta",
        parents=[Doctor],
        slots={
            "person_id": Slot(value="P101", python_type=str),
            "employee_id": Slot(value="E101", python_type=str),
            "name": Slot(value="Dr Mehta", python_type=str),
            "age": Slot(value=45, python_type=int),
            "specialization": Slot(
                value="Cardiology",
                python_type=str
            ),
            "department": Slot(value=Cardiology, python_type=Frame),
            "license_number": Slot(value="MED101", python_type=str)
        }
    )

    # Instance 3: Ward B2

    Ward_B2 = Frame(
        "Ward_B2",
        parents=[Ward],
        slots={
            "ward_id": Slot(value="W02", python_type=str),
            "ward_name": Slot(value="ICU Ward B2", python_type=str),
            "ward_type": Slot(value="ICU", python_type=str),
            "capacity": Slot(
                value=2,
                python_type=int,
                value_range=(1, None)
            ),
            "department": Slot(value=Cardiology, python_type=Frame)
        }
    )

    # Instance 4: Ravi Sharma - ICU Patient

    Ravi_ICU = Frame(
        "Ravi_ICU",
        parents=[ICUPatient],
        slots={
            "person_id": Slot(value="P201", python_type=str),
            "patient_id": Slot(value="PAT201", python_type=str),
            "name": Slot(value="Ravi Sharma", python_type=str),
            "age": Slot(value=35, python_type=int),
            "insurance": Slot(value=True, python_type=bool),
            "attending_doctor": Slot(value=Dr_Mehta, python_type=Frame),
            "assigned_bed": Slot(default=None, python_type=Frame),
            "admitted_to": Slot(value=Ward_B2, python_type=Frame),
            "admission_date": Slot(
                value=date(2026, 12, 1),
                python_type=date
            ),
            "discharge_date": Slot(
                value=date(2026, 12, 3),
                python_type=date
            )
        }
    )

    # Instance 5: Bed B2-01

    Bed_B2_01 = Frame(
        "Bed_B2_01",
        parents=[Bed],
        slots={
            "bed_id": Slot(value="B2-01", python_type=str),
            "bed_status": Slot(value="Available"),
            "bed_type": Slot(value="ICU"),
            "located_in": Slot(value=Ward_B2, python_type=Frame),
            "occupied_by": Slot(value=Ravi_ICU, python_type=Frame)
        }
    )

    # =================================================
    # ESTABLISH RELATIONSHIPS
    # =================================================

    # Doctor treats Ravi.
    Dr_Mehta.add_to_slot("treats", Ravi_ICU)

    # Department contains Dr Mehta.
    Cardiology.add_to_slot("doctors", Dr_Mehta)

    # Ward contains Bed B2-01.
    Ward_B2.add_to_slot("beds_occupied", Bed_B2_01)

    # Ravi is assigned to Bed B2-01.
    Ravi_ICU.set("assigned_bed", Bed_B2_01)

    # =================================================
    # RETURN ALL FRAMES
    # =================================================

    classes = {
        "Person": Person,
        "Patient": Patient,
        "OutPatient": OutPatient,
        "InPatient": InPatient,
        "ICUPatient": ICUPatient,
        "HospitalStaff": HospitalStaff,
        "Doctor": Doctor,
        "Nurse": Nurse,
        "AdminStaff": AdminStaff,
        "StaffPatient": StaffPatient,
        "Ward": Ward,
        "Bed": Bed,
        "Department": Department,
        "Appointment": Appointment
    }

    instances = {
        "Dr_Mehta": Dr_Mehta,
        "Ward_B2": Ward_B2,
        "Ravi_ICU": Ravi_ICU,
        "Bed_B2_01": Bed_B2_01,
        "Cardiology": Cardiology
    }

    return {
        "classes": classes,
        "instances": instances,
        "all": {**classes, **instances}
    }
