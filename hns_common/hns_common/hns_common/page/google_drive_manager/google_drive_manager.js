frappe.pages['google-drive-manager'].on_page_load = function(wrapper) {
	var page = frappe.ui.make_app_page({
		parent: wrapper,
		title: 'Google Drive File Manager',
		single_column: true
	});

	$(frappe.render_template("google_drive_manager"))
        .appendTo(page.body);

    let storage = frappe.boot.google_drive_storage;
	console.log("line 12",storage)
    // console.log("line 8", storage);
    // console.log("line 10", storage.total_gb);
	if(storage){
		$('#total-space').text(storage.total_gb + " GB");
		$('#used-space').text(storage.used_gb + " GB");
		$('#remaining-space').text(storage.remaining_gb + " GB");

		const usedPercent =
			(storage.used_gb / storage.total_gb) * 100;

		const remainingPercent =
			(storage.remaining_gb / storage.total_gb) * 100;

		$("#used-progress").css(
			"width",
			usedPercent + "%"
		);

		$("#remaining-progress").css(
			"width",
			remainingPercent + "%"
		);

		frappe.call({
			method: "hns_common.custom_file.get_all_drive_items",
			callback: function(res) {

				const items = res.message || [];

				// Group items by parent
				const children = {};
				
				items.forEach(item => {

					const parent =
						item.parents?.[0] || "root";
						
					if (!children[parent]) {
						children[parent] = [];
					}

					children[parent].push(item);
				});

				function renderTree(parentId) {

					let html = "";

					(children[parentId] || []).forEach(item => {

						const isFolder =
							item.mimeType ===
							"application/vnd.google-apps.folder";

						if (isFolder) {

							html += `
								<div class="folder-wrapper">

									<div class="folder-name" data-id="${item.id}">
										<div class="folder-left">
											<span class="folder-icon">
												<i class="fa fa-folder"></i>
											</span>
											<span>${item.name}</span>
										</div>
									</div>

									<div
										id="folder-${item.id}"
										class="folder-children"
									>
										${renderTree(item.id)}
									</div>

								</div>
							`;

						} else {

							html += `
								
								<div class="file-item">
									<div class="file-actions">
										<i
											class="fa fa-trash delete-file"
											data-id="${item.id}"
											data-name="${item.name}"
											title="Delete"
											style="padding-right:4px;"
										></i>
									</div>

									<div class="file-left">
										<i class="fa ${getFileIcon(item.name)}"></i>
										<span class="open-file" data-id="${item.id}">${item.name}</span>
									</div>								

								</div>
							`;
						}
					});

					return html;
				}

				// Find top-level items
				const rootItems = items.filter(item => {

					const parent =
						item.parents?.[0];

					return !items.some(
						x => x.id === parent
					);
				});

				let html = "";

				rootItems.forEach(item => {

					if (
						item.mimeType ===
						"application/vnd.google-apps.folder"
					) {

						html += `
							<div class="folder-wrapper">

								<div class="folder-name" data-id="${item.id}">
									<div class="folder-left">
										<span class="folder-icon">
											<i class="fa fa-folder"></i>
										</span>
										<span>${item.name}</span>
									</div>
								</div>

								<div
									id="folder-${item.id}"
									class="folder-children"
								>
									${renderTree(item.id)}
								</div>

							</div>
						`;

					} else {

						html += `
							<div class="file-item">

								<div class="file-actions">

									<i
										class="fa fa-trash delete-file"
										data-id="${item.id}"
										data-name="${item.name}"
										title="Delete"
										style="padding-right:4px;"
									></i>
								</div>

								<div class="file-left">
									<i class="fa ${getFileIcon(item.name)}"></i>
									<span class="open-file" data-id="${item.id}">${item.name}</span>
								</div>


							</div>
						`;
					}
				});

				$("#drive-files-list").html(html);
			}
		});
		$(document).on(
			"click",
			".folder-name",
			function() {

				const id = $(this).data("id");

				console.log("clicked", id);

				$(`#folder-${id}`).toggle();
			}
		);

		$(document).on("click", ".open-file", function() {

			const fileId = $(this).data("id");

			open_file(fileId);
		});


		$(document).on("click", ".delete-file", function(e) {

			e.stopPropagation();

			const fileId = $(this).data("id");
			const fileName = $(this).data("name");

			delete_file(fileId, fileName);
		});


		$(document).on("click", function() {
			$(".drive-dropdown").remove();
		});

		function getFileIcon(name) {
			if (name.endsWith(".xlsx"))
				return "fa-file-excel-o";

			if (name.endsWith(".png") ||
				name.endsWith(".jpg") ||
				name.endsWith(".jpeg"))
				return "fa-file-image-o";

			return "fa-file-o";
		}

		function open_file(fileId) {

			frappe.call({
				method: "hns_common.custom_file.get_drive_file_link",
				args: {
					file_id: fileId
				},
				callback: function(r) {

					if (r.message) {
						window.open(
							r.message,
							"_blank"
						);
					}
				}
			});
		}

		function delete_file(fileId, fileName) {

			frappe.confirm(
				`Delete ${fileName}?`,
				function() {

					frappe.call({
						method: "hns_common.custom_file.delete_drive_file",
						args: {
							file_id: fileId
						},
						callback: function() {

							frappe.show_alert({
								message: __("File Deleted"),
								indicator: "green"
							});

							location.reload();
						}
					});

				}
			);
		}
	}
}