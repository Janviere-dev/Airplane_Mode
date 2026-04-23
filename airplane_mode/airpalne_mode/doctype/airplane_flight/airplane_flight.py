# Copyright (c) 2026, Janviere and contributors
# For license information, please see license.txt

import frappe
from frappe.model.naming import make_autoname
from frappe.model.document import Document






class AirplaneFlight(Document):
	def autoname(self):
		date = frappe.utils.getdate(self.date_of_departure).strftime("%m-%Y")
		self.name = make_autoname(f"{self.airplane}-{date}-.#####")
