# Copyright (c) 2026, Janviere and contributors
# For license information, please see license.txt

import frappe
import random
import math
from frappe.model.document import Document

SEAT_LETTERS = "ABCDE"
SEATS_PER_ROW = len(SEAT_LETTERS)


def _get_max_rows(flight):
	airplane = frappe.db.get_value("Airplane Flight", flight, "airplane")
	capacity = frappe.db.get_value("Airplane", airplane, "capacity") or 100
	return math.ceil(capacity / SEATS_PER_ROW)


class AirplaneTicket(Document):
	def validate(self):
		self.remove_duplicate_add_ons()
		self.set_total_amount()
		self.apply_special_seat()

	def remove_duplicate_add_ons(self):
		seen = set()
		unique_rows = []
		for row in self.add_ons or []:
			if not row.item or row.item in seen:
				continue
			seen.add(row.item)
			unique_rows.append(row)
		self.set("add_ons", unique_rows)

	def set_total_amount(self):
		flight_price = self.filght_price or 0
		add_ons_total = sum((row.currency or 0) for row in (self.add_ons or []))
		self.total_amount = flight_price + add_ons_total

	def apply_special_seat(self):
		for row in self.add_ons or []:
			if row.item and "special seat" in row.item.lower() and row.seat_preference:
				self.seat = row.seat_preference
				break

	def before_insert(self):
		special_seat = None
		for row in self.add_ons or []:
			if row.item and "special seat" in row.item.lower() and row.seat_preference:
				special_seat = row.seat_preference
				break
		self.seat = special_seat or self.generate_unique_seat()

	def after_insert(self):
		self._update_flight_status_if_full()

	def _update_flight_status_if_full(self):
		available = get_available_seats(self.flight)
		if len(available) == 0:
			frappe.db.set_value("Airplane Flight", self.flight, "status", "Completed")
			frappe.db.commit()

	def generate_unique_seat(self):
		max_rows = _get_max_rows(self.flight)
		while True:
			row_num = random.randint(1, max_rows)
			letter = random.choice(SEAT_LETTERS)
			candidate = f"{row_num}{letter}"
			if not frappe.db.exists("Airplane Ticket", {"flight": self.flight, "seat": candidate}):
				return candidate


@frappe.whitelist()
def get_available_seats(flight):
	max_rows = _get_max_rows(flight)
	all_seats = [f"{r}{l}" for r in range(1, max_rows + 1) for l in SEAT_LETTERS]
	taken = frappe.db.get_all(
		"Airplane Ticket",
		filters={"flight": flight, "docstatus": ["!=", 2]},
		pluck="seat"
	)
	taken_set = set(filter(None, taken))
	return [s for s in all_seats if s not in taken_set]
