
import unittest

from src.frame_engine import Frame, Slot
from src.hospital_knowledge_base import build_hospital_knowledge_base


class TestHospitalFrameSystem(unittest.TestCase):

    def setUp(self):
        self.kb = build_hospital_knowledge_base()
        self.classes = self.kb["classes"]
        self.instances = self.kb["instances"]

        self.ravi = self.instances["Ravi_ICU"]
        self.ward = self.instances["Ward_B2"]
        self.bed = self.instances["Bed_B2_01"]

    # --------------------------------------------------------
    # TEST 1: Knowledge base structure
    # --------------------------------------------------------

    def test_knowledge_base_structure(self):
        self.assertEqual(len(self.classes), 14)
        self.assertEqual(len(self.instances), 5)

    # --------------------------------------------------------
    # TEST 2: Inheritance
    # --------------------------------------------------------

    def test_inheritance(self):
        self.assertTrue(
            self.classes["ICUPatient"].is_a("Patient")
        )

        self.assertTrue(
            self.classes["ICUPatient"].is_a("Person")
        )

        self.assertTrue(
            self.classes["Doctor"].is_a("HospitalStaff")
        )

    # --------------------------------------------------------
    # TEST 3: Default values
    # --------------------------------------------------------

    def test_default_visitor_policy(self):
        outpatient = Frame(
            "Outpatient_Test",
            parents=[self.classes["OutPatient"]]
        )

        self.assertEqual(
            outpatient.get("visitors_allowed"), 2
        )

        self.assertEqual(
            self.ravi.get("visitors_allowed"), 1
        )

    # --------------------------------------------------------
    # TEST 4: Inherited bed charge
    # --------------------------------------------------------

    def test_default_bed_charge(self):
        inpatient = Frame(
            "Inpatient_Test",
            parents=[self.classes["InPatient"]]
        )

        self.assertEqual(
            inpatient.get("daily_bed_charge"), 3000
        )

    # --------------------------------------------------------
    # TEST 5: Insurance co-payment demon
    # --------------------------------------------------------

    def test_insurance_copay(self):
        self.assertEqual(
            self.ravi.get("co_pay"), 0.20
        )

        uninsured = Frame(
            "Uninsured_Test",
            parents=[self.classes["InPatient"]],
            slots={
                "insurance": Slot(value=False),
                "admission_date": Slot(
                    value=self.ravi.get("admission_date")
                ),
                "discharge_date": Slot(
                    value=self.ravi.get("discharge_date")
                ),
            }
        )

        self.assertEqual(
            uninsured.get("co_pay"), 1.0
        )

    # --------------------------------------------------------
    # TEST 6: Length of stay and total bill
    # --------------------------------------------------------

    def test_patient_billing(self):
        self.assertEqual(
            self.ravi.get("length_of_stay"), 2
        )

        self.assertEqual(
            self.ravi.get("total_bill"), 1200.0
        )

    # --------------------------------------------------------
    # TEST 7: Multiple inheritance
    # --------------------------------------------------------

    def test_multiple_inheritance(self):
        staff_patient = self.classes["StaffPatient"]

        self.assertTrue(
            staff_patient.is_a("HospitalStaff")
        )

        self.assertTrue(
            staff_patient.is_a("Patient")
        )

        self.assertEqual(
            staff_patient.get("can_view_records"),
            "own_only"
        )

    # --------------------------------------------------------
    # TEST 8: IF-ADDED demon and capacity restriction
    # --------------------------------------------------------

    def test_ward_capacity(self):

        second_bed = Frame(
            "Bed_Test_02",
            parents=[self.classes["Bed"]],
            slots={
                "bed_id": Slot(value="B2-02"),
                "located_in": Slot(value=self.ward),
            }
        )

        third_bed = Frame(
            "Bed_Test_03",
            parents=[self.classes["Bed"]],
            slots={
                "bed_id": Slot(value="B2-03"),
                "located_in": Slot(value=self.ward),
            }
        )

        self.assertTrue(
            self.ward.add_to_slot(
                "beds_occupied", second_bed
            )
        )

        self.assertFalse(
            self.ward.add_to_slot(
                "beds_occupied", third_bed
            )
        )

        self.assertEqual(
            len(self.ward.get("beds_occupied")), 2
        )

    # --------------------------------------------------------
    # TEST 9: IF-REMOVED demon
    # --------------------------------------------------------

    def test_bed_release(self):

        self.assertTrue(
            self.ward.remove_from_slot(
                "beds_occupied", self.bed
            )
        )

        self.assertEqual(
            self.bed.get("bed_status"), "Available"
        )

        self.assertIsNone(
            self.ravi.get("assigned_bed")
        )

    # --------------------------------------------------------
    # TEST 10: Slot validation
    # --------------------------------------------------------

    def test_slot_range_validation(self):

        with self.assertRaises(ValueError):
            Frame(
                "Invalid_Person",
                slots={
                    "age": Slot(
                        value=150,
                        slot_type="Integer",
                        value_range=(0, 120),
                        python_type=int
                    )
                }
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
