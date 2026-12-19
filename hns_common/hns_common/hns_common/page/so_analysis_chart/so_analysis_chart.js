frappe.pages['so-analysis-chart'].on_page_load = function(wrapper) {
	var page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Sales Order Analysis"),
		single_column: true
	});
		$(wrapper).bind("show", () => {
			frappe.require("hierarchy-chart.bundle.js", () => {
				let selesOrder_chart;
				let method = "hns_common.hns_common.page.so_analysis_chart.so_analysis_chart.get_children";

				if (frappe.is_mobile()) {
					selesOrder_chart = new hns.HierarchyChartMobile("Employee", wrapper, method);
				}
				else {
					selesOrder_chart = new hns.HierarchyChart(page, method);
				}

				frappe.breadcrumbs.add("Hns Common");
				selesOrder_chart.show();
			});
		});
};

