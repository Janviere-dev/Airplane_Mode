# Copyright (c) 2026, Janviere and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class AirplaneTicket(Document):
    def validate(self):
        self.remove_duplicate_add_ons()
        self.set_total_amount()

    def remove_duplicate_add_ons(self):
        seen = set()
        unique_rows = []

        for row in self.add_ons or []:
            if not row.item:
                continue
            if row.item in seen:
                continue
            seen.add(row.item)
            unique_rows.append(row)

        self.set("add_ons", unique_rows)

    def set_total_amount(self):
        
        flight_price = self.filght_price or 0
        add_ons_total = sum((row.currency or 0) for row in (self.add_ons or []))
        self.total_amount = flight_price + add_ons_total
        

def before_submit_airplane_ticket(doc, method=None):
	if doc.status != "Boarded":
		frappe.throw("Cannot submit Airplane Ticket unless status is 'Boarded'.")
