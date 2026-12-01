frappe.ui.form.on("Security Sale", {
	setup(frm) {
		frm.set_query("wallet_transaction", "payment_details", () => ({ filters: { customer: frm.doc.party } }));
		frm.set_query("journal_entry", "payment_details", () => ({ filters: { docstatus: 1, company: frm.doc.company } }));
	},
	refresh(frm) {
		frappe.require("/assets/polemarch/css/payment_details.css");
		const grid = frm.fields_dict.payment_details.grid;
		$(frm.fields_dict.payment_details.wrapper).addClass("pd-details");
		const can_edit = frm.doc.docstatus < 2 && frm.perm[0]?.write;
		if (can_edit && !frm.is_new() && frm.doc.party_type === "Customer") {
			grid.add_custom_button(__("Fill from wallet"), () => fill_from_wallet(frm));
		}
		show_totals(frm);
	},
	payment_details_remove: show_totals,
});

frappe.ui.form.on("Security Payment Detail", {
	amount_in: show_totals,
	amount_out: show_totals,
	step: show_totals,
});

async function fill_from_wallet(frm) {
	if (frm.is_dirty()) return frappe.msgprint(__("Save the sale first."));
	const { message: rows } = await frappe.call({
		method: "polemarch.polemarch_trading.payment_details.wallet_rows",
		args: { sale: frm.doc.name },
		freeze: true,
		freeze_message: __("Loading wallet entries"),
	});
	if (!rows?.length) return frappe.msgprint(__("No wallet entries for this customer."));
	const label = (r) =>
		[frappe.datetime.str_to_user(r.row_date), __(r.step), r.reference, format_currency(r.amount_in || r.amount_out, "INR")]
			.filter(Boolean).join(" · ");
	const d = new frappe.ui.Dialog({
		title: __("Fill from wallet"),
		fields: [{
			fieldname: "picked", fieldtype: "MultiCheck", label: __("Wallet entries"), columns: 1, sort_options: false,
			options: rows.map((r) => ({ label: frappe.utils.escape_html(label(r)), value: r.wallet_transaction, checked: 0 })),
		}],
		primary_action_label: __("Add rows"),
		primary_action({ picked }) {
			rows.filter((r) => (picked || []).includes(r.wallet_transaction)).forEach((r) => frm.add_child("payment_details", { ...r, print_row: 1 }));
			frm.refresh_field("payment_details");
			frm.dirty();
			show_totals(frm);
			d.hide();
		},
	});
	d.show();
}

// Display only: the server and the print work these out again.
function show_totals(frm) {
	const sum = (rows, f) => rows.reduce((t, r) => t + Math.round(flt(r[f]) * 100), 0);
	const all = frm.doc.payment_details || [];
	const bank = all.filter((r) => r.step === "Bank receipt");
	const wallet = all.filter((r) => r.step !== "Bank receipt");
	const money = (p) => format_currency(p / 100, "INR");
	const text = !all.length
		? __("No payment details")
		: [
			__("Wallet balance: {0}", [money(sum(wallet, "amount_in") - sum(wallet, "amount_out"))]),
			bank.length ? __("Reached bank: {0}", [money(sum(bank, "amount_in") - sum(bank, "amount_out"))]) : "",
		].filter(Boolean).join(" · ");
	const $w = $(frm.fields_dict.payment_details.wrapper);
	let $t = $w.find(".pd-totals");
	if (!$t.length) $t = $('<div class="pd-totals" role="status" aria-live="polite"></div>').appendTo($w);
	$t.text(text);
}
