// main.js - App initialization and coordination
// Path: js/main.js

// ===============================
// APPLICATION INITIALIZATION
// ===============================

async function initApp() {
    console.log('Initializing Alumni Meet 2025...');
    console.log('API Base URL:', window.apiService.baseUrl);
    
    try {
        // Check API health first
        const healthResponse = await window.apiService.healthCheck();
        console.log('API connection successful:', healthResponse);
        showNotification('Connected to server!');
        
        // Show hero section by default
        showHero();
        
    } catch (error) {
        console.error('API connection failed:', error);
        showNotification('Unable to connect to server. Please ensure the backend is running.', true);
        showHero();
    }
}

// ===============================
// EVENT LISTENERS SETUP
// ===============================

function setupEventListeners() {
    console.log('Setting up event listeners...');
    
    // Search input listeners with debouncing
    const searchInputs = [
        { id: 'job-search', handler: window.debouncedJobSearch },
        { id: 'alumni-search', handler: window.debouncedAlumniSearch },
        { id: 'business-search', handler: window.debouncedBusinessSearch }
    ];
    
    searchInputs.forEach(({ id, handler }) => {
        const element = document.getElementById(id);
        if (element) {
            element.addEventListener('input', handler);
            console.log(`Added listener to ${id}`);
        }
    });

    // Filter change listeners
    const filters = [
        'location-filter', 'salary-filter', 'batch-filter', 'industry-filter', 
        'business-industry-filter', 'business-location-filter'
    ];
    
    filters.forEach(filterId => {
        const filterElement = document.getElementById(filterId);
        if (filterElement) {
            filterElement.addEventListener('change', () => {
                if (filterId.includes('business')) {
                    window.searchBusinesses();
                } else if (filterId.includes('batch') || filterId.includes('industry')) {
                    window.searchAlumni();
                } else {
                    window.searchJobs();
                }
            });
            console.log(`Added filter listener to ${filterId}`);
        }
    });
    
    // Escape key to close modals
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            document.querySelectorAll('.modal').forEach(modal => {
                if (modal.style.display === 'flex') {
                    modal.style.display = 'none';
                }
            });
        }
    });
    
    console.log('Event listeners setup complete!');
}

// ===============================
// DOM CONTENT LOADED
// ===============================

document.addEventListener('DOMContentLoaded', () => {
    console.log('DOM loaded, starting initialization...');
    initApp();
    
    // Add event listeners after a delay to ensure elements exist
    setTimeout(() => {
        setupEventListeners();
    }, 500);
});

// ===============================
// ERROR HANDLING
// ===============================

// Global error handling
window.addEventListener('error', (e) => {
    console.error('Application error:', e.error);
    showNotification('An unexpected error occurred. Please refresh the page if issues persist.', true);
});

// Smooth scrolling
document.documentElement.style.scrollBehavior = 'smooth';

console.log('Alumni Meet 2025 Frontend Loaded Successfully!');
console.log('Ready for user interaction...');