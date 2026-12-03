
from src.frame_engine import Frame, Slot
from src.hospital_knowledge_base import build_hospital_knowledge_base


def print_section(title):
    print("\n" + "=" * 65)
    print(title)
    print("=" * 65)


def main():

    knowledge_base = build_hospital_knowledge_base()

    classes = knowledge_base["classes"]
    instances = knowledge_base["instances"]

    ravi = instances["Ravi_ICU"]
    doctor = instances["Dr_Mehta"]
    ward = instances["Ward_B2"]
    bed = instances["Bed_B2_01"]

    # ========================================================
    # 1. FRAME HIERARCHY
    # ========================================================

    print_section("1. HOSPITAL FRAME KNOWLEDGE BASE")

    print("Total class frames:", len(classes))
    print("Total instance frames:", len(instances))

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
    print("")
    print("StaffPatient inherits from HospitalStaff and Patient.")

    # ========================================================
    # 2. INHERITANCE AND DEFAULTS
    # ========================================================

    print_section("2. INHERITANCE AND DEFAULT VALUES")

    outpatient = Frame(
        "OutPatient_Example",
        parents=[classes["OutPatient"]]
    )

    inpatient = Frame(
        "InPatient_Example",
        parents=[classes["InPatient"]]
    )

    print(
        "Outpatient visitor allowance:",
        outpatient.get("visitors_allowed")
    )

    print(
        "Inpatient visitor allowance:",
        inpatient.get("visitors_allowed")
    )

    print(
        "ICU patient visitor allowance:",
        ravi.get("visitors_allowed")
    )

    print(
        "Default inpatient bed charge: Rs.",
        inpatient.get("daily_bed_charge")
    )

    print(
        "Outpatient consultation fee: Rs.",
        outpatient.get("consultation_fee")
    )

    # ========================================================
    # 3. PATIENT INFORMATION
    # ========================================================

    print_section("3. PATIENT INSTANCE: RAVI SHARMA")

    print("Patient name:", ravi.get("name"))
    print("Patient ID:", ravi.get("patient_id"))
    print("Age:", ravi.get("age"))
    print("Insurance:", ravi.get("insurance"))
    print("Admitted to:", ravi.get("admitted_to").get("ward_name"))
    print("Assigned doctor:", ravi.get("assigned_doctor").get("name"))
    print("Assigned bed:", ravi.get("assigned_bed").get("bed_id"))

    # ========================================================
    # 4. PART B(a): ICU VISITOR EXCEPTION
    # ========================================================

    print_section("4. PART B(a): ICU VISITOR POLICY")

    print(
        "Normal patient visitor limit:",
        outpatient.get("visitors_allowed")
    )

    print(
        "ICU patient visitor limit:",
        ravi.get("visitors_allowed")
    )

    print("Explanation:")
    print(
        "ICUPatient overrides the Patient default of 2 visitors "
        "with a more specific default of 1."
    )

    # ========================================================
    # 5. PART B(b): INSURANCE AND BILLING
    # ========================================================

    print_section("5. PART B(b): INSURANCE-BASED BILL CALCULATION")

    print("Insurance status:", ravi.get("insurance"))

    co_pay = ravi.get("co_pay")
    print("Conditional co-payment:", co_pay * 100, "%")

    length_of_stay = ravi.get("length_of_stay")
    print("Length of stay:", length_of_stay, "days")

    daily_charge = ravi.get("daily_bed_charge")
    print("Daily bed charge: Rs.", daily_charge)

    total_bill = ravi.get("total_bill")
    print("Total patient bill: Rs.", total_bill)

    # ========================================================
    # 6. PART B(c): MULTIPLE INHERITANCE
    # ========================================================

    print_section("6. PART B(c): MULTIPLE INHERITANCE")

    staff_patient = classes["StaffPatient"]

    print(
        "StaffPatient is a HospitalStaff:",
        staff_patient.is_a("HospitalStaff")
    )

    print(
        "StaffPatient is a Patient:",
        staff_patient.is_a("Patient")
    )

    print(
        "Record access permission:",
        staff_patient.get("can_view_records")
    )

    print(
        "Staff discount:",
        staff_patient.get("staff_discount") * 100,
        "%"
    )

    print("Conflict resolution:")
    print(
        "Both parent frames define can_view_records differently. "
        "StaffPatient explicitly overrides the inherited value "
        "with own_only, following the least-privilege principle."
    )

    # ========================================================
    # 7. IF-NEEDED DEMONSTRATION
    # ========================================================

    print_section("7. IF-NEEDED DEMON DEMONSTRATION")

    print("Requesting Ravi's total bill again:")
    print("Total bill: Rs.", ravi.get("total_bill"))

    print(
        "The if-needed demon calculates a value when the slot "
        "does not have an explicitly stored value."
    )

    # ========================================================
    # 8. IF-ADDED DEMONSTRATION
    # ========================================================

    print_section("8. IF-ADDED DEMON: WARD CAPACITY")

    bed_2 = Frame(
        "Bed_B2_02",
        parents=[classes["Bed"]],
        slots={
            "bed_id": Slot(value="B2-02"),
            "located_in": Slot(value=ward),
            "bed_status": Slot(value="Available"),
        }
    )

    bed_3 = Frame(
        "Bed_B2_03",
        parents=[classes["Bed"]],
        slots={
            "bed_id": Slot(value="B2-03"),
            "located_in": Slot(value=ward),
            "bed_status": Slot(value="Available"),
        }
    )

    print("Ward capacity:", ward.get("capacity"))

    print("\nAdding second bed:")
    ward.add_to_slot("beds_occupied", bed_2)

    print("\nAttempting to add third bed:")
    ward.add_to_slot("beds_occupied", bed_3)

    print(
        "\nBeds currently assigned:",
        [item.get("bed_id") for item in ward.get("beds_occupied")]
    )

    # ========================================================
    # 9. IF-REMOVED DEMON DEMONSTRATION
    # ========================================================

    print_section("9. IF-REMOVED DEMON: BED RELEASE")

    print("Removing the original bed B2-01:")

    ward.remove_from_slot("beds_occupied", bed)

    print(
        "Original bed status:",
        bed.get("bed_status")
    )

    print(
        "Ravi's assigned bed after removal:",
        ravi.get("assigned_bed")
    )

    print("\nAdding the previously rejected third bed:")
    ward.add_to_slot("beds_occupied", bed_3)

    print(
        "Current occupied beds:",
        [item.get("bed_id") for item in ward.get("beds_occupied")]
    )

    # ========================================================
    # 10. FRAME RELATIONSHIPS
    # ========================================================

    print_section("10. HOSPITAL RELATIONSHIPS")

    print("Doctor:", doctor.get("name"))
    print(
        "Doctor's department:",
        doctor.get("department").get("department_name")
    )

    treated_patients = doctor.get("treats")

    print(
        "Patients treated by Dr Mehta:",
        [patient.get("name") for patient in treated_patients]
    )

    print(
        "Ward:",
        ward.get("ward_name")
    )

    print(
        "Beds remaining in ward:",
        len(ward.get("beds_occupied"))
    )

    print_section("EXECUTION COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
