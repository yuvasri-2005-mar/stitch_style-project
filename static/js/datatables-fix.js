// static/js/datatables-fix.js
(function($) {
    // Store original DataTable function
    var originalDataTable = $.fn.dataTable;
    
    // Override to prevent multiple initializations
    $.fn.dataTable = function(options) {
        var tableId = this.selector;
        
        // Check if already initialized
        if (this.length && $.fn.DataTable.isDataTable(this)) {
            console.warn(`DataTable already initialized on ${tableId}, destroying and reinitializing...`);
            this.DataTable().destroy();
        }
        
        // Initialize with options
        return originalDataTable.call(this, options);
    };
    
    // Helper function for safe initialization
    $.fn.safeDataTable = function(options) {
        if (this.length && !$.fn.DataTable.isDataTable(this)) {
            return this.DataTable(options);
        }
        return this.DataTable();
    };
})(jQuery);