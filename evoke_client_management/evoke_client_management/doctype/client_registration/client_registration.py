from __future__ import annotations

import re
from datetime import date, timedelta

import frappe
from frappe import _
from frappe.model.document import Document


OLD_NIC_PATTERN = re.compile(r"^\d{9}[VX]$")
NEW_NIC_PATTERN = re.compile(r"^\d{12}$")


class ClientRegistration(Document):
    def validate(self) -> None:
        self.nic = normalize_nic(self.nic)

        nic_information = decode_sri_lankan_nic(self.nic)

        self.date_of_birth = nic_information["date_of_birth"]
        self.gender = nic_information["gender"]

        self.validate_duplicate_nic()

    def validate_duplicate_nic(self) -> None:
        duplicate_name = frappe.db.exists(
            "Client Registration",
            {
                "nic": self.nic,
                "name": ["!=", self.name or ""],
            },
        )

        if duplicate_name:
            frappe.throw(
                _("A client with NIC {0} already exists.").format(
                    frappe.bold(self.nic)
                )
            )

    def after_insert(self) -> None:
        values = {
            "client_code": self.name,
            "client_barcode": self.name,
        }

        frappe.db.set_value(
            self.doctype,
            self.name,
            values,
            update_modified=False,
        )

        self.client_code = self.name
        self.client_barcode = self.name


def normalize_nic(nic: str | None) -> str:
    normalized = (
        (nic or "")
        .replace(" ", "")
        .replace("-", "")
        .upper()
        .strip()
    )

    if not normalized:
        frappe.throw(_("NIC is required."))

    return normalized


def decode_sri_lankan_nic(nic: str) -> dict[str, str | date]:
    if NEW_NIC_PATTERN.fullmatch(nic):
        birth_year = int(nic[0:4])
        encoded_day = int(nic[4:7])

    elif OLD_NIC_PATTERN.fullmatch(nic):
        birth_year = 1900 + int(nic[0:2])
        encoded_day = int(nic[2:5])

    else:
        frappe.throw(
            _(
                "Enter a valid old NIC containing 9 digits followed "
                "by V or X, or a valid 12-digit new NIC."
            )
        )

    if encoded_day > 500:
        gender = "Female"
        day_of_year = encoded_day - 500
    else:
        gender = "Male"
        day_of_year = encoded_day

    if not 1 <= day_of_year <= 366:
        frappe.throw(_("The NIC contains an invalid birth-day value."))

    date_of_birth = date(birth_year, 1, 1) + timedelta(
        days=day_of_year - 1
    )

    if date_of_birth.year != birth_year:
        frappe.throw(
            _("The NIC contains an invalid date for the birth year.")
        )

    return {
        "date_of_birth": date_of_birth,
        "gender": gender,
    }