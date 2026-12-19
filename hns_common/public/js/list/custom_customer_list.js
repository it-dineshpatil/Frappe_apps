frappe.listview_settings['Customer'] = {
    refresh: function(listview) {
        // Save original make_quick_entry function
        const original_make_quick_entry = frappe.ui.form.make_quick_entry;

        frappe.ui.form.make_quick_entry = function(doctype, after_insert) {
            const quick_entry = original_make_quick_entry(doctype, after_insert);
            console.log(quick_entry);
            window.quick_entry = quick_entry;

            // Use a MutationObserver to watch for the dialog's appearance
            const observer = new MutationObserver(function(mutations) {
                mutations.forEach(function(mutation) {
                    if (mutation.type === 'childList') {
                        // Find the quick entry dialog
                        const dialogElement = document.querySelector('.modal-dialog');

                        // if (dialogElement) {
                        //     // Use a more adaptable selector or inspect attributes
                        //     const saveBtn = Array.from(dialogElement.querySelectorAll('button'))
                        //         .find(btn => btn.textContent.includes('Save'));

                        //     if (saveBtn) {
                        //         saveBtn.classList.remove('btn-primary');
                        //         saveBtn.classList.add('btn-info');
                        //         // saveBtn.classList.add('hide');
                        //         console.log('Save button class removed.');


                                const primaryBtn = $('.modal-dialog .btn-modal-primary');
                        
                                if (primaryBtn.length) {
                                    primaryBtn.addClass('hide');
                                    primaryBtn.removeClass('btn-primary');
                                    primaryBtn.addClass('btn-info');
                                    primaryBtn && $(primaryBtn).prop("disabled", true);
                                } else {
                                    console.log('Primary button not found.');
                                }
                            // } else {
                            //     console.log('Save button not found.');
                            // }
                        // }

                        // const primaryBtn = $('.modal-dialog .btn-primary');
                        
                        // if (primaryBtn.length) {
                        //     primaryBtn.hide();
                        //     primaryBtn && $(primaryBtn).prop("disabled", true);
                        // } else {
                        //     console.log('Primary button not found.');
                        // }

                        // if (dialogElement && dialogElement.style.display !== 'none') {
                        //     // Hide the save button if it exists
                        //     const primaryBtn = dialogElement.querySelector('.btn-primary');
                        //     if (primaryBtn) {
                        //         primaryBtn.style.display = 'none';
                        //     }

                        //     // Disconnect the observer once the button is hidden
                        //     observer.disconnect();
                        // }
                    }
                });
            });

            // Start observing the document body for changes
            observer.observe(document.body, { childList: true, subtree: true });

            return quick_entry;
        };
    }
};

// document.addEventListener('keydown', function(event) {
//     if (event.ctrlKey && event.key === 's') {
//         event.preventDefault();

//         console.log(window.quick_entry)
//         // Ensure the quick entry form and method are available
//         if (window.quick_entry && typeof window.quick_entry.render_edit_in_full_page_link === 'function') {
//             window.quick_entry.render_edit_in_full_page_link();
//             console.log('Custom action triggered for Ctrl + S.');
//         } else {
//             console.log('Quick entry or function not available.');
//         }
        
//         return false;
//     }
// });



// frappe.listview_settings['Customer'] = {
//     refresh: function(listview) {
//         // Save the original make_quick_entry function
//         const original_make_quick_entry = frappe.ui.form.make_quick_entry;

//         frappe.ui.form.make_quick_entry = function(doctype, after_insert) {
//             const quick_entry = original_make_quick_entry(doctype, after_insert);

//             // Hook into the dialog's 'shown' event
//             $(document).on('shown.bs.modal', function() {
//                 // Delay to ensure the button is available
//                 setTimeout(function() {
//                     const primaryBtn = $('.modal-dialog .btn-primary');
//                     if (primaryBtn.length) {
//                         primaryBtn.hide();
//                     } else {
//                         console.log('Primary button not found.');
//                     }
//                 }, 1);
//             });

//             return quick_entry;
//         };
//     }
// };
