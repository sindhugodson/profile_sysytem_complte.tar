// alumni.js - Alumni listing, search, actions
// Path: js/alumni.js

// ===============================
// ALUMNI DATA LOADING
// ===============================

async function loadAlumni(searchParams = {}) {
    const container = document.getElementById('alumni-grid');
    if (!container) return;

    container.innerHTML = '<div style="grid-column: 1 / -1; text-align: center; padding: 50px; color: #7f8c8d;"><div class="loading-spinner" style="margin: 0 auto 20px;"></div>Loading alumni...</div>';

    try {
        const response = await window.apiService.getAlumni(searchParams);
        
        if (response.success && response.alumni) {
            displayAlumni(response.alumni);
        } else {
            container.innerHTML = '<div style="grid-column: 1 / -1; text-align: center; padding: 50px; color: #7f8c8d;"><div style="font-size: 4rem; margin-bottom: 20px;">👥</div><h3>No alumni found</h3><p>Try adjusting your search criteria</p></div>';
        }
    } catch (error) {
        container.innerHTML = '<div style="grid-column: 1 / -1; text-align: center; padding: 50px; color: #f44336;"><div style="font-size: 4rem; margin-bottom: 20px;">⚠️</div><h3>Error loading alumni</h3><p>Please check your connection and try again</p></div>';
        console.error('Error loading alumni:', error);
        showNotification('Failed to load alumni', true);
    }
}

function displayAlumni(alumni) {
    const container = document.getElementById('alumni-grid');
    if (!container) return;

    if (alumni.length === 0) {
        container.innerHTML = '<div style="grid-column: 1 / -1; text-align: center; padding: 50px; color: #7f8c8d;"><div style="font-size: 4rem; margin-bottom: 20px;">👥</div><h3>No alumni found</h3><p>Try adjusting your search criteria</p></div>';
        return;
    }

    container.innerHTML = alumni.map(alum => `
        <div class="alumni-card">
            <div style="width: 80px; height: 80px; background: linear-gradient(135deg, #4fc3f7, #29b6f6); border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; margin: 0 auto 15px; font-size: 1.5rem;">
                ${(alum.full_name || alum.username || 'A').slice(0, 2).toUpperCase()}
            </div>
            <div style="font-weight: 600; color: #2c3e50; margin-bottom: 5px; font-size: 1.1rem;">${alum.full_name || alum.username}</div>
            <div style="color: #7f8c8d; margin-bottom: 10px;">${alum.position || 'Position not specified'}</div>
            <div style="color: #7f8c8d; margin-bottom: 10px;">${alum.company || 'Company not specified'}</div>
            <div style="color: #7f8c8d; font-size: 0.9rem; margin-bottom: 15px;">
                Batch ${alum.batch_year || 'Unknown'} • ${alum.location || 'Location not specified'}
            </div>
            <div style="color: #4fc3f7; font-size: 0.8rem; margin-bottom: 15px;">
                📍 ${alum.chapter || 'No chapter'}
            </div>
            <button onclick="connectAlumni(${alum.id})" class="connect-btn">Connect</button>
        </div>
    `).join('');
}

// ===============================
// ALUMNI SEARCH FUNCTIONS
// ===============================

async function searchAlumni() {
    const searchParams = {
        search: document.getElementById('alumni-search').value.trim(),
        batch: document.getElementById('batch-filter').value,
        industry: document.getElementById('industry-filter').value
    };

    Object.keys(searchParams).forEach(key => {
        if (!searchParams[key]) delete searchParams[key];
    });

    await loadAlumni(searchParams);
}

// ===============================
// ALUMNI ACTION FUNCTIONS
// ===============================

function connectAlumni(alumniId) {
    if (!window.currentUser) {
        showNotification('Please login to connect with alumni', true);
        return;
    }
    showNotification('Connection request sent!');
}

// Make functions globally available
window.loadAlumni = loadAlumni;
window.displayAlumni = displayAlumni;
window.searchAlumni = searchAlumni;
window.connectAlumni = connectAlumni;