// Copyright (c) 2026, Janviere and contributors
// For license information, please see license.txt

frappe.ui.form.on("Airplane Ticket", {
	onload(frm) {
		frm.set_query("flight", () => ({
			filters: { status: "Scheduled" }
		}));
	},

	refresh(frm) {
		frm.add_custom_button(__("Register Passenger"), function () {
			frappe.new_doc("Flight Passenger", {}, function(new_frm) {
				new_frm.after_save = function() {
					frm.set_value("passenger", new_frm.doc.name);
					frappe.set_route("Form", "Airplane Ticket", frm.doc.name || "new-airplane-ticket-1");
				};
			});
		}, __("Passenger"));
	},
});

frappe.ui.form.on("Airplane Ticket Add-on Item", {
	item(frm, cdt, cdn) {
		const row = locals[cdt][cdn];
		if (!row.item) return;

		if (row.item.toLowerCase().includes("special seat")) {
			if (!frm.doc.flight) {
				frappe.msgprint(__("Please select a Flight first."));
				return;
			}

			frappe.call({
				method: "airplane_mode.airpalne_mode.doctype.airplane_ticket.airplane_ticket.get_available_seats",
				args: { flight: frm.doc.flight },
				callback(r) {
					const seats = r.message || [];
					if (!seats.length) {
						frappe.msgprint(__("No available seats on this flight."));
						return;
					}

					const dialog = new frappe.ui.Dialog({
						title: __("Choose Your Seat"),
						fields: [
							{
								fieldname: "seat",
								fieldtype: "Select",
								label: __("Available Seats"),
								options: ["", ...seats].join("\n"),
								reqd: 1,
								description: __(`${seats.length} seats available`)
							}
						],
						primary_action_label: __("Confirm Seat"),
						primary_action(values) {
							if (!values.seat) return;
							frappe.model.set_value(cdt, cdn, "seat_preference", values.seat);
							frm.set_value("seat", values.seat);
							frm.refresh_field("add_ons");
							frm.refresh_field("seat");
							dialog.hide();
						}
					});
					dialog.show();
				}
			});
		}
	}
});
