frappe.query_reports["Client Registration Summary"] = {
    filters: [
        { fieldname: "office", label: "Office", fieldtype: "Link", options: "Office" },
        { fieldname: "registration_status", label: "Registration Status", fieldtype: "Select", options: "\nDraft\nPending\nApproved\nRejected" },
        { fieldname: "gender", label: "Gender", fieldtype: "Select", options: "\nMale\nFemale" },
        { fieldname: "from_date", label: "From Date", fieldtype: "Date" },
        { fieldname: "to_date", label: "To Date", fieldtype: "Date" },
    ]
};