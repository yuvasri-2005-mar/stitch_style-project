// Main JavaScript File

// Initialize on document ready
$(document).ready(function() {
    initializeTooltips();
    initializePopovers();
    initializeSelect2();
    initializeDatepickers();
    initializeFileInputs();
    setupAjaxCSRF();
});

// Initialize Bootstrap tooltips
function initializeTooltips() {
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// Initialize Bootstrap popovers
function initializePopovers() {
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function(popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
}

// Initialize Select2 for dropdowns
function initializeSelect2() {
    $('.select2').select2({
        theme: 'bootstrap-5',
        width: '100%'
    });
}

// Initialize datepickers
function initializeDatepickers() {
    $('.datepicker').each(function() {
        $(this).flatpickr({
            dateFormat: 'Y-m-d',
            allowInput: true
        });
    });
}

// Initialize file inputs with preview
function initializeFileInputs() {
    $('.custom-file-input').on('change', function() {
        var fileName = $(this).val().split('\\').pop();
        $(this).next('.custom-file-label').html(fileName);
        
        // Show preview for images
        if (this.files && this.files[0]) {
            var reader = new FileReader();
            var previewId = $(this).data('preview');
            
            reader.onload = function(e) {
                $('#' + previewId).attr('src', e.target.result).show();
            }
            
            reader.readAsDataURL(this.files[0]);
        }
    });
}

// Setup AJAX CSRF token
function setupAjaxCSRF() {
    $.ajaxSetup({
        beforeSend: function(xhr, settings) {
            if (!(/^http:.*/.test(settings.url) || /^https:.*/.test(settings.url))) {
                xhr.setRequestHeader('X-CSRFToken', getCookie('csrftoken'));
            }
        }
    });
}

// Get cookie by name
function getCookie(name) {
    var cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        var cookies = document.cookie.split(';');
        for (var i = 0; i < cookies.length; i++) {
            var cookie = jQuery.trim(cookies[i]);
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Show loading spinner
function showLoading() {
    $('#loadingSpinner').addClass('show');
}

// Hide loading spinner
function hideLoading() {
    $('#loadingSpinner').removeClass('show');
}

// Show toast notification
function showToast(message, type = 'info') {
    var toast = `
        <div class="toast align-items-center text-white bg-${type} border-0" role="alert">
            <div class="d-flex">
                <div class="toast-body">
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;
    
    var toastContainer = $('.toast-container');
    if (!toastContainer.length) {
        toastContainer = $('<div class="toast-container"></div>').appendTo('body');
    }
    
    var toastElement = $(toast).appendTo(toastContainer);
    var bsToast = new bootstrap.Toast(toastElement[0]);
    bsToast.show();
    
    toastElement.on('hidden.bs.toast', function() {
        $(this).remove();
    });
}

// Format currency
function formatCurrency(amount) {
    return '₹' + parseFloat(amount).toFixed(2).replace(/\d(?=(\d{3})+\.)/g, '$&,');
}

// Format date
function formatDate(date, format = 'DD MMM YYYY') {
    return moment(date).format(format);
}

// Confirm action
function confirmAction(message, callback) {
    if (confirm(message)) {
        callback();
    }
}

// Debounce function for search inputs
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Print element
function printElement(element) {
    var printContent = document.getElementById(element).innerHTML;
    var originalContent = document.body.innerHTML;
    
    document.body.innerHTML = printContent;
    window.print();
    document.body.innerHTML = originalContent;
    location.reload();
}

// Export table to CSV
function exportTableToCSV(tableId, filename) {
    var csv = [];
    var rows = document.querySelectorAll('#' + tableId + ' tr');
    
    for (var i = 0; i < rows.length; i++) {
        var row = [], cols = rows[i].querySelectorAll('td, th');
        
        for (var j = 0; j < cols.length; j++) {
            row.push(cols[j].innerText);
        }
        
        csv.push(row.join(','));
    }
    
    var csvFile = new Blob([csv.join('\n')], {type: 'text/csv'});
    var downloadLink = document.createElement('a');
    downloadLink.download = filename;
    downloadLink.href = window.URL.createObjectURL(csvFile);
    downloadLink.style.display = 'none';
    document.body.appendChild(downloadLink);
    downloadLink.click();
}

// Handle AJAX form submission
function ajaxFormSubmit(formId, successCallback, errorCallback) {
    $('#' + formId).on('submit', function(e) {
        e.preventDefault();
        
        var form = $(this);
        var url = form.attr('action');
        var method = form.attr('method');
        
        showLoading();
        
        $.ajax({
            type: method,
            url: url,
            data: new FormData(this),
            processData: false,
            contentType: false,
            success: function(response) {
                hideLoading();
                if (successCallback) {
                    successCallback(response);
                } else {
                    showToast('Operation completed successfully', 'success');
                }
            },
            error: function(xhr, status, error) {
                hideLoading();
                if (errorCallback) {
                    errorCallback(xhr.responseJSON);
                } else {
                    showToast('An error occurred: ' + error, 'danger');
                }
            }
        });
    });
}

// Drag and drop file upload
function initializeDropZone(elementId, uploadUrl) {
    var dropZone = document.getElementById(elementId);
    
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });
    
    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }
    
    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, highlight, false);
    });
    
    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, unhighlight, false);
    });
    
    function highlight(e) {
        dropZone.classList.add('highlight');
    }
    
    function unhighlight(e) {
        dropZone.classList.remove('highlight');
    }
    
    dropZone.addEventListener('drop', handleDrop, false);
    
    function handleDrop(e) {
        var dt = e.dataTransfer;
        var files = dt.files;
        
        handleFiles(files);
    }
    
    function handleFiles(files) {
        var formData = new FormData();
        
        for (var i = 0; i < files.length; i++) {
            formData.append('files[]', files[i]);
        }
        
        showLoading();
        
        $.ajax({
            url: uploadUrl,
            type: 'POST',
            data: formData,
            processData: false,
            contentType: false,
            success: function(response) {
                hideLoading();
                showToast('Files uploaded successfully', 'success');
            },
            error: function() {
                hideLoading();
                showToast('Error uploading files', 'danger');
            }
        });
    }
}

// Replace your existing DataTables initialization with this:
$(document).ready(function() {
    // Check if DataTable is already initialized
    if (!$.fn.DataTable.isDataTable('#your-table-id')) {
        $('#your-table-id').DataTable({
            pageLength: 25,
            order: [[1, 'desc']],
            language: {
                search: "_INPUT_",
                searchPlaceholder: "Search..."
            }
        });
    }
});