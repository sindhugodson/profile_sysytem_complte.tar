// business.js - Business listing, search, actions
// Path: js/business.js

// ===============================
// BUSINESS DATA LOADING
// ===============================

async function loadBusinesses(searchParams = {}) {
    const container = document.getElementById('business-grid');
    if (!container) return;

    container.innerHTML = '<div style="grid-column: 1 / -1; text-align: center; padding: 50px; color: #7f8c8d;"><div class="loading-spinner" style="margin: 0 auto 20px;"></div>Loading businesses...</div>';

    try {
        const response = await window.apiService.getBusinesses(searchParams);
        
        if (response.success && response.businesses) {
            displayBusinesses(response.businesses);
        } else {
            container.innerHTML = '<div style="grid-column: 1 / -1; text-align: center; padding: 50px; color: #7f8c8d;"><div style="font-size: 4rem; margin-bottom: 20px;">🏢</div><h3>No businesses found</h3><p>Try adjusting your search criteria</p></div>';
        }
    } catch (error) {
        container.innerHTML = '<div style="grid-column: 1 / -1; text-align: center; padding: 50px; color: #f44336;"><div style="font-size: 4rem; margin-bottom: 20px;">⚠️</div><h3>Error loading businesses</h3><p>Please check your connection and try again</p></div>';
        console.error('Error loading businesses:', error);
        showNotification('Failed to load businesses', true);
    }
}

function displayBusinesses(businesses) {
    const container = document.getElementById('business-grid');
    if (!container) return;

    if (businesses.length === 0) {
        container.innerHTML = '<div style="grid-column: 1 / -1; text-align: center; padding: 50px; color: #7f8c8d;"><div style="font-size: 4rem; margin-bottom: 20px;">🏢</div><h3>No businesses found</h3><p>Try adjusting your search criteria</p></div>';
        return;
    }

    container.innerHTML = businesses.map(business => `
        <div class="business-card">
            <div style="display: flex; align-items: center; margin-bottom: 15px;">
                <div style="width: 50px; height: 50px; background: linear-gradient(135deg, #4fc3f7, #29b6f6); border-radius: 10px; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; margin-right: 15px; font-size: 1.2rem;">
                    ${business.name.slice(0, 2).toUpperCase()}
                </div>
                <div>
                    <div style="font-weight: 600; color: #2c3e50; font-size: 1.2rem; margin-bottom: 2px;">${business.name}</div>
                    <div style="color: #7f8c8d; font-size: 0.9rem;">${(business.industry || '').charAt(0).toUpperCase() + (business.industry || '').slice(1)}</div>
                </div>
            </div>
            <div style="margin-bottom: 15px;">
                <div style="display: flex; align-items: center; margin-bottom: 8px; color: #5a6c7d; font-size: 0.95rem;">
                    <span style="margin-right: 8px; width: 16px;">👤</span>
                    <span>${business.owner_name || 'Owner not specified'} ${business.owner_batch ? `(Batch ${business.owner_batch})` : ''}</span>
                </div>
                <div style="display: flex; align-items: center; margin-bottom: 8px; color: #5a6c7d; font-size: 0.95rem;">
                    <span style="margin-right: 8px; width: 16px;">📍</span>
                    <span>${business.location || 'Location not specified'}</span>
                </div>
                <div style="display: flex; align-items: center; margin-bottom: 8px; color: #5a6c7d; font-size: 0.95rem;">
                    <span style="margin-right: 8px; width: 16px;">🌐</span>
                    <span>${business.website || 'No website'}</span>
                </div>
            </div>
            <p style="color: #666; font-size: 0.9rem; margin: 15px 0; line-height: 1.4;">${business.description || 'No description available'}</p>
            <div style="margin-bottom: 15px;">
                <div style="font-weight: 500; color: #2c3e50; margin-bottom: 8px;">Services:</div>
                <div style="display: flex; gap: 6px; flex-wrap: wrap;">
                    ${business.services && business.services.length > 0 ? 
                        business.services.map(service => `<span style="background: #e3f2fd; color: #1976d2; padding: 5px 12px; border-radius: 20px; font-size: 0.85rem; font-weight: 500;">${service}</span>`).join('') : 
                        '<span style="color: #999; font-size: 0.9rem;">No services listed</span>'
                    }
                </div>
            </div>
            <div style="display: flex; gap: 10px;">
                <button onclick="contactBusiness(${business.id})" class="contact-btn" style="flex: 1;">Contact</button>
                <button onclick="visitBusiness('${business.website || ''}')" class="visit-btn" style="flex: 1;">Visit Website</button>
            </div>
        </div>
    `).join('');
}

// ===============================
// BUSINESS SEARCH FUNCTIONS
// ===============================

async function searchBusinesses() {
    const searchParams = {
        search: document.getElementById('business-search').value.trim(),
        industry: document.getElementById('business-industry-filter').value,
        location: document.getElementById('business-location-filter').value
    };

    Object.keys(searchParams).forEach(key => {
        if (!searchParams[key]) delete searchParams[key];
    });

    await loadBusinesses(searchParams);
}

// ===============================
// BUSINESS ACTION FUNCTIONS
// ===============================

function contactBusiness(businessId) {
    if (!window.currentUser) {
        showNotification('Please login to contact businesses', true);
        return;
    }
    showNotification('Contact request sent!');
}

function visitBusiness(website) {
    if (website && website !== 'No website' && website.trim() !== '') {
        showNotification(`Opening ${website} in new window`);
        // In a real application, this would open the website
        // window.open(website.startsWith('http') ? website : `https://${website}`, '_blank');
    } else {
        showNotification('Website not available', true);
    }
}

// Make functions globally available
window.loadBusinesses = loadBusinesses;
window.displayBusinesses = displayBusinesses;
window.searchBusinesses = searchBusinesses;
window.contactBusiness = contactBusiness;
window.visitBusiness = visitBusiness;