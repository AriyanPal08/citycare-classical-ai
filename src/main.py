
from src.frame_engine import Frame, Slot


# ==========================================
# DEMON 1: IF-NEEDED
# ==========================================

def calculate_total_bill(patient):
    """Calculate the patient's bed bill when requested."""

    days = patient.get("length_of_stay")
    charge = patient.get("daily_bed_charge")
    co_pay = patient.get("co_pay")

    return days * charge * co_pay


# ==========================================
# DEMON 2: IF-ADDED
# ==========================================

def check_ward_capacity(ward, new_bed, current_beds):
    """Reject a new bed if the ward is already full."""

    capacity = ward.get("capacity")

    if len(current_beds) >= capacity:
        print(f"[REJECTED] {ward.name} is full.")
        return False

    print(f"[ACCEPTED] Bed {new_bed} can be added.")
    return True


# ==========================================
# DEMON 3: IF-REMOVED
# ==========================================

def release_bed(ward, removed_bed, remaining_beds):
    """Update the ward after a bed is released."""

    capacity = ward.get("capacity")
    available = capacity - len(remaining_beds)

    print(f"[DISCHARGE] Bed {removed_bed} released.")
    print(f"[WARD] Available beds: {available}")


# ==========================================
# CREATE A PATIENT FRAME
# ==========================================

InPatient = Frame(
    "InPatient",
    slots={
        "length_of_stay": Slot(default=2),
        "daily_bed_charge": Slot(default=3000),
        "co_pay": Slot(default=0.20),
        "total_bill": Slot(if_needed=calculate_total_bill)
    }
)


# ==========================================
# CREATE A WARD FRAME
# ==========================================

Ward_B2 = Frame(
    "Ward_B2",
    slots={
        "capacity": Slot(value=2),
        "beds_occupied": Slot(
            value=["B2-01", "B2-02"],
            cardinality=(0, 2),
            if_added=check_ward_capacity,
            if_removed=release_bed
        )
    }
)


# ==========================================
# RUN THE DEMONSTRATIONS
# ==========================================

print("\nCITYCARE HOSPITAL - DEMON TESTING")
print("=" * 45)

# Test 1: if-needed
print("\n1. IF-NEEDED DEMON")

bill = InPatient.get("total_bill")
print("Calculated patient bill: Rs.", bill)


# Test 2: if-added rejection
print("\n2. IF-ADDED DEMON")

try:
    Ward_B2.add_to_slot("beds_occupied", "B2-03")
except ValueError as error:
    print("Exception:", error)

print("Current occupied beds:",
      Ward_B2.get("beds_occupied"))


# Test 3: if-removed
print("\n3. IF-REMOVED DEMON")

Ward_B2.remove_from_slot("beds_occupied", "B2-01")

print("Updated occupied beds:",
      Ward_B2.get("beds_occupied"))


# Test 4: adding after discharge
print("\n4. ADDING A BED AFTER DISCHARGE")

Ward_B2.add_to_slot("beds_occupied", "B2-03")

print("Final occupied beds:",
      Ward_B2.get("beds_occupied"))
