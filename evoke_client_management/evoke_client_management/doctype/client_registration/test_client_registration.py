import frappe
from frappe.tests import IntegrationTestCase

from evoke_client_management.evoke_client_management.doctype.client_registration.client_registration import (
    decode_sri_lankan_nic,
    normalize_nic,
)


class TestClientRegistration(IntegrationTestCase):
    def setUp(self):
        frappe.set_user("Administrator")
        if not frappe.db.exists("Office", "Test Office"):
            office = frappe.get_doc({
                "doctype": "Office",
                "office_name": "Test Office",
                "office_code": "TST",
            })
            office.insert(ignore_permissions=True)
            frappe.db.commit()

    def test_valid_old_nic(self):
        result = decode_sri_lankan_nic("857501234V")  # day 750 -> female, day 250
        self.assertEqual(result["gender"], "Female")
        self.assertEqual(str(result["date_of_birth"]).startswith("1985"), True)

    def test_valid_new_nic(self):
        result = decode_sri_lankan_nic("200234567890")
        self.assertEqual(result["gender"], "Male")
        self.assertEqual(str(result["date_of_birth"]).startswith("2002"), True)

    def test_invalid_nic_format(self):
        with self.assertRaises(frappe.ValidationError):
            decode_sri_lankan_nic("12345")

    def test_invalid_encoded_day(self):
        with self.assertRaises(frappe.ValidationError):
            decode_sri_lankan_nic("200290067890")  # day 900 is invalid

    def test_normalize_nic_strips_spaces_and_dashes(self):
        self.assertEqual(normalize_nic(" 8536-4123 4v "), "853641234V")

    def test_duplicate_nic_rejected(self):
        client = frappe.get_doc({
            "doctype": "Client Registration",
            "first_name": "Test",
            "last_name": "One",
            "nic": "853641234V",
            "office": "Test Office",
        }).insert(ignore_permissions=True)

        duplicate = frappe.get_doc({
            "doctype": "Client Registration",
            "first_name": "Test",
            "last_name": "Two",
            "nic": "853641234V",
            "office": "Test Office",
        })

        with self.assertRaises(frappe.ValidationError):
            duplicate.insert(ignore_permissions=True)

        client.delete(ignore_permissions=True)

    def test_default_registration_status_is_draft(self):
        client = frappe.get_doc({
            "doctype": "Client Registration",
            "first_name": "Draft",
            "last_name": "Test",
            "nic": "200234567891",
            "office": "Test Office",
        }).insert(ignore_permissions=True)

        self.assertEqual(client.registration_status, "Draft")
        client.delete(ignore_permissions=True)

    def test_client_code_set_after_insert(self):
        client = frappe.get_doc({
            "doctype": "Client Registration",
            "first_name": "Code",
            "last_name": "Test",
            "nic": "200234567892",
            "office": "Test Office",
        }).insert(ignore_permissions=True)

        self.assertEqual(client.client_code, client.name)
        self.assertEqual(client.client_barcode, client.name)
        client.delete(ignore_permissions=True)