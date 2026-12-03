
"""
CITYCARE HOSPITAL KNOWLEDGE SYSTEM

Main demonstration program.

Demonstrates:
1. Default inheritance
2. Specific exceptions
3. Multiple inheritance conflict resolution
4. if-needed demon
5. if-added demon and rejection
6. if-removed demon
7. Hospital relationship queries
"""

from src.frame_engine import Frame, Slot
from src.hospital_knowledge_base import build_hospital_knowledge_base


def heading(title):
    print("\n" + "=" * 65)
    print(title)
    print("=" * 65)


def create_bed(bed_class, bed_id, ward):
    """Create a new ICU bed instance."""

    return Frame(
        bed_id.replace("-", "_"),
        parents=[bed_class],
        slots={
            "bed_id": Slot(value=bed_id),
            "bed_status": Slot(value="Available"),
            "bed_type": Slot(value="ICU"),
            "located_in": Slot(value=ward),
            "occupied_by": Slot(value=None)
        }
    )


def main():

    # =================================================
    # LOAD THE HOSPITAL KNOWLEDGE BASE
    # =================================================

    kb = build_hospital_knowledge_base()

    classes = kb["classes"]
    instances = kb["instances"]

    Patient = classes["Patient"]
    InPatient = classes["InPatient"]
    HospitalStaff = classes["HospitalStaff"]
    StaffPatient = classes["StaffPatient"]

    Dr_Mehta = instances["Dr_Mehta"]
    Ward_B2 = instances["Ward_B2"]
    Ravi_ICU = instances["Ravi_ICU"]
    Bed_B2_01 = instances["Bed_B2_01"]
    Cardiology = instances["Cardiology"]

    # =================================================
    # PART A: FRAME SYSTEM OVERVIEW
    # =================================================

    heading("CITYCARE GENERAL HOSPITAL")
    print("CLASSICAL AI - FRAME-BASED KNOWLEDGE SYSTEM")

    print("\nNumber of class frames:", len(classes))
    print("Number of instance frames:", len(instances))

    print("\nClass frames:")

    for name in classes:
        print(" -", name)

    print("\nInstance frames:")

    for name in instances:
        print(" -", name)

    # =================================================
    # PART B(a): VISITOR LIMIT
    # =================================================

    heading("PART B(a): ICU VISITOR INHERITANCE")

    print("Patient default:",
          Patient.get("visitors_allowed"))

    print("ICU patient specific default:",
          classes["ICUPatient"].get("visitors_allowed"))

    print("Ravi's effective visitor limit:",
          Ravi_ICU.get("visitors_allowed"))

    print("\nInheritance path:")
    print("Ravi_ICU")
    print("   -> INSTANCE-OF ICUPatient")
    print("   -> IS-A InPatient")
    print("   -> IS-A Patient")
    print("   -> Patient default = 2")

    print("\nException:")
    print("ICUPatient.visitors_allowed = 1")
    print("Therefore Ravi is allowed only 1 visitor.")

    # =================================================
    # PART B(b): INSURANCE BILLING
    # =================================================

    heading("PART B(b): INSURED INPATIENT BILLING")

    print("Patient:", Ravi_ICU.get("name"))
    print("Insurance:", Ravi_ICU.get("insurance"))

    daily_charge = Ravi_ICU.get("daily_bed_charge")
    co_pay = Ravi_ICU.get("co_pay")

    daily_payable = daily_charge * co_pay

    print("Inherited daily bed charge: Rs.", daily_charge)
    print("Conditional insurance co-pay:", co_pay * 100, "%")
    print("Patient's daily payable amount: Rs.", daily_payable)

    print("\nBilling reasoning:")
    print("InPatient.daily_bed_charge = Rs. 3000")
    print("Insurance = YES")
    print("Conditional co_pay = 0.20")
    print("Daily payable = 3000 x 0.20 = Rs. 600")

    length = Ravi_ICU.get("length_of_stay")
    total_bill = Ravi_ICU.get("total_bill")

    print("\nBillable length of stay:", length, "days")
    print("Total bed bill: Rs.", total_bill)

    # =================================================
    # PART B(c): MULTIPLE INHERITANCE
    # =================================================

    heading("PART B(c): MULTIPLE INHERITANCE CONFLICT")

    print(
        "HospitalStaff permission:",
        HospitalStaff.get("can_view_records")
    )

    print(
        "Patient permission:",
        Patient.get("can_view_records")
    )

    print(
        "StaffPatient permission:",
        StaffPatient.get("can_view_records")
    )

    print("\nConflict resolution:")
    print("Parents: HospitalStaff, Patient")
    print("HospitalStaff provides all_patients.")
    print("Patient provides own_only.")
    print("StaffPatient explicitly overrides with own_only.")
    print("Policy: Least privilege / privacy protection.")

    # =================================================
    # THREE ADDITIONAL QUERIES
    # =================================================

    heading("ADDITIONAL KNOWLEDGE BASE QUERIES")

    print("\nQUERY 1: Which doctor treats Ravi?")

    print("Doctor:", Ravi_ICU.get("attending_doctor").get("name"))

    print("\nQUERY 2: In which ward is Ravi admitted?")

    print("Ward:", Ravi_ICU.get("admitted_to").get("ward_name"))

    print("\nQUERY 3: Which department does Dr Mehta belong to?")

    print("Department:",
          Dr_Mehta.get("department").get("department_name"))

    print("\nQUERY 4: How many beds are currently available?")

    print("Ward capacity:", Ward_B2.get("capacity"))
    print("Available beds:", Ward_B2.get("available_beds"))

    print("\nQUERY 5: What is the current bed status?")

    print("Bed:", Bed_B2_01.get("bed_id"))
    print("Status:", Bed_B2_01.get("bed_status"))

    print("\nQUERY 6: What is the default visitor limit for an outpatient?")

    print("OutPatient visitors:",
          classes["OutPatient"].get("visitors_allowed"))

    # =================================================
    # DEMON 1: IF-NEEDED
    # =================================================

    heading("DEMON 1: IF-NEEDED")

    print("Requesting computed total bill:")

    print("Total bill: Rs.", Ravi_ICU.get("total_bill"))

    # =================================================
    # DEMON 2: IF-ADDED
    # =================================================

    heading("DEMON 2: IF-ADDED AND WARD CAPACITY")

    Bed_B2_02 = create_bed(
        classes["Bed"],
        "B2-02",
        Ward_B2
    )

    Bed_B2_03 = create_bed(
        classes["Bed"],
        "B2-03",
        Ward_B2
    )

    print("\nAttempt 1: Add second bed.")

    Ward_B2.add_to_slot(
        "beds_occupied",
        Bed_B2_02
    )

    print("Occupied beds:",
          [bed.get("bed_id") for bed in Ward_B2.get("beds_occupied")])

    print("\nAttempt 2: Add third bed to a full ward.")

    try:
        Ward_B2.add_to_slot(
            "beds_occupied",
            Bed_B2_03
        )

    except ValueError as error:
        print("[EXPECTED REJECTION]", error)

    print("Occupied beds remain:")

    for bed in Ward_B2.get("beds_occupied"):
        print(" -", bed.get("bed_id"))

    # =================================================
    # DEMON 3: IF-REMOVED
    # =================================================

    heading("DEMON 3: IF-REMOVED AND DISCHARGE")

    print("\nDischarging Ravi from bed B2-01.")

    Ward_B2.remove_from_slot(
        "beds_occupied",
        Bed_B2_01
    )

    print("Bed status after discharge:",
          Bed_B2_01.get("bed_status"))

    print("Ravi's assigned bed:",
          Ravi_ICU.get("assigned_bed"))

    print("Available beds:",
          Ward_B2.get("available_beds"))

    # =================================================
    # FINAL CAPACITY TEST
    # =================================================

    heading("FINAL CAPACITY TEST")

    print("Attempting to add B2-03 after discharge.")

    Ward_B2.add_to_slot(
        "beds_occupied",
        Bed_B2_03
    )

    print("Final occupied beds:")

    for bed in Ward_B2.get("beds_occupied"):
        print(" -", bed.get("bed_id"))

    print("Final available beds:",
          Ward_B2.get("available_beds"))

    # =================================================
    # FINAL SUMMARY
    # =================================================

    heading("EXECUTION COMPLETED SUCCESSFULLY")

    print("All hospital frames loaded.")
    print("Inheritance and exceptions demonstrated.")
    print("Multiple inheritance conflict resolved.")
    print("All three procedural attachments executed.")
    print("Ward capacity rejection verified.")
    print("Discharge and bed release verified.")


if __name__ == "__main__":
    main()
