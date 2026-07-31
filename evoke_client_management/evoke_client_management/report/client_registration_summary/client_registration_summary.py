
import frappe


def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data


def get_columns():
    return [
        {"label": "Client ID", "fieldname": "name", "fieldtype": "Link", "options": "Client Registration", "width": 140},
        {"label": "Client Name", "fieldname": "client_name", "fieldtype": "Data", "width": 180},
        {"label": "NIC", "fieldname": "nic", "fieldtype": "Data", "width": 140},
        {"label": "Gender", "fieldname": "gender", "fieldtype": "Data", "width": 90},
        {"label": "Office", "fieldname": "office", "fieldtype": "Link", "options": "Office", "width": 140},
        {"label": "Status", "fieldname": "registration_status", "fieldtype": "Data", "width": 110},
        {"label": "Submitted On", "fieldname": "submitted_on", "fieldtype": "Date", "width": 120},
    ]


def get_data(filters):
    conditions = build_conditions(filters)

    records = frappe.db.sql(
        f"""
        SELECT
            name,
            CONCAT_WS(' ', first_name, middle_name, last_name) AS client_name,
            nic,
            gender,
            office,
            registration_status,
            submitted_on
        FROM `tabClient Registration`
        WHERE 1=1 {conditions}
        ORDER BY submitted_on DESC
        """,
        as_dict=True,
    )

    return records


def build_conditions(filters):
    conditions = ""
    filters = filters or {}

    if filters.get("office"):
        conditions += " AND office = %(office)s"

    if filters.get("registration_status"):
        conditions += " AND registration_status = %(registration_status)s"

    if filters.get("gender"):
        conditions += " AND gender = %(gender)s"

    if filters.get("from_date"):
        conditions += " AND submitted_on >= %(from_date)s"

    if filters.get("to_date"):
        conditions += " AND submitted_on <= %(to_date)s"

    return conditions