// Copyright (c) 2026, Janviere and contributors
// For license information, please see license.txt

frappe.ui.form.on("Flight Passenger", {
	refresh(frm) {
	},

    first_name(frm){
        setFullName(frm)
    },
    last_name(frm){
        setFullName(frm)
    }
});

function setFullName(frm){
    const First_Name = frm.doc.first_name 
    const Last_Name = frm.doc.last_name
    const Full_Name = `${First_Name} ${Last_Name}`
    frm.set_value("full_name", Full_Name)


}