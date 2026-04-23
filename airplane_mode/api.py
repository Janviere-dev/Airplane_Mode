import frappe
from frappe import _


@frappe.whitelist(allow_guest=True)
def create_account(full_name, email, password, role):
	allowed_roles = ["Travel Agent", "Airport Authority Personnel"]
	if role not in allowed_roles:
		frappe.throw(_("Invalid role selected."))

	if frappe.db.exists("User", email):
		frappe.throw(_("An account with this email already exists."))

	user = frappe.get_doc({
		"doctype": "User",
		"email": email,
		"first_name": full_name.split()[0],
		"last_name": " ".join(full_name.split()[1:]) if len(full_name.split()) > 1 else "",
		"enabled": 1,
		"new_password": password,
		"send_welcome_email": 0,
		"roles": [{"role": role}]
	})
	user.insert(ignore_permissions=True)
	frappe.db.commit()

	return {"message": "Account created successfully", "email": email}


@frappe.whitelist()
def get_my_roles():
	roles = frappe.get_roles(frappe.session.user)
	return roles
