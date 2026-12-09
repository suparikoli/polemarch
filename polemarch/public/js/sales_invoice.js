// Print format for Sales Invoice.
// - A Polemarch share-transfer invoice uses "Polemarch Sale Transfer Order", when that format exists on the site.
// - Every other invoice keeps the site's own default (Print Format "Set as default", stored as a Property Setter).
//   This script never replaces it with Standard and never forces a format on print.
// frm.meta is shared by every Sales Invoice in the browser tab, so the site default is kept once and restored,
// otherwise one Polemarch invoice would change the default for the next invoice opened.
const POLEMARCH_FORMAT = "Polemarch Sale Transfer Order";

function polemarch_format_available(frm) {
	return frappe.meta.get_print_formats(frm.doctype).includes(POLEMARCH_FORMAT);
}

frappe.ui.form.on("Sales Invoice", {
	refresh(frm) {
		if (frm.meta.__site_default_print_format === undefined) {
			frm.meta.__site_default_print_format = frm.meta.default_print_format || "";
		}
		if (frm.doc.custom_is_polemarch_invoice) {
			frm.dashboard.add_indicator(__("Polemarch"), "green");
		}
		if (frm.doc.custom_is_polemarch_invoice && polemarch_format_available(frm)) {
			frm.meta.default_print_format = POLEMARCH_FORMAT;
		} else {
			frm.meta.default_print_format = frm.meta.__site_default_print_format;
		}
	},
});
