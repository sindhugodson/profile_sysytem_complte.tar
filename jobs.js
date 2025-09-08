// jobs.js - Jobs listing, search, actions
// Path: js/jobs.js

// ===============================
// JOB DATA LOADING
// ===============================

async function loadJobs(searchParams = {}) {
    const container = document.getElementById('job-listings');
    if (!container) return;

    container.innerHTML = '<div style="text-align: center; padding: 50px; color: #7f8c8d;"><div class="loading-spinner" style="margin: 0 auto 20px;"></div>Loading jobs...</div>';

    try {
        const response = await window.apiService.getJobs(searchParams);
        
        if (response.success && response.jobs) {
            displayJobs(response.jobs);
        } else {
            container.innerHTML = '<div style="text-align: center; padding: 50px; color: #7f8c8d;"><div style="font-size: 4rem; margin-bottom: 20px;">💼</div><h3>No jobs available</h3><p>Check back later for new opportunities</p></div>';
        }
    } catch (error) {
        container.innerHTML = '<div style="text-align: center; padding: 50px; color: #f44336;"><div style="font-size: 4rem; margin-bottom: 20px;">⚠️</div><h3>Error loading jobs</h3><p>Please check your connection and try again</p></div>';
        console.error('Error loading jobs:', error);
        showNotification('Failed to load jobs', true);
    }
}

function displayJobs(jobs) {
    const container = document.getElementById('job-listings');
    if (!container) return;

    if (jobs.length === 0) {
        container.innerHTML = '<div style="text-align: center; padding: 50px; color: #7f8c8d;"><div style="font-size: 4rem; margin-bottom: 20px;">🔍</div><h3>No jobs found</h3><p>Try adjusting your search criteria</p></div>';
        return;
    }

    container.innerHTML = jobs.map(job => `
        <div class="job-card">
            <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 15px;">
                <div>
                    <div style="font-size: 1.3rem; font-weight: 600; color: #2c3e50; margin-bottom: 5px;">${job.title}</div>
                    <div style="color: #4fc3f7; font-weight: 500; font-size: 1.1rem;">${job.company}</div>
                </div>
                <div style="background: #e3f2fd; color: #1976d2; padding: 5px 10px; border-radius: 15px; font-size: 0.8rem;">
                    ${job.posted_by_name ? 'Alumni Posted' : 'External'}
                </div>
            </div>
            <div style="display: flex; gap: 20px; margin-bottom: 15px; flex-wrap: wrap;">
                <span style="color: #7f8c8d; font-size: 0.95rem; display: flex; align-items: center; gap: 5px;">📍 ${job.location || 'Location not specified'}</span>
                <span style="color: #7f8c8d; font-size: 0.95rem; display: flex; align-items: center; gap: 5px;">💰 ${job.salary_range || 'Salary not disclosed'}</span>
                <span style="color: #7f8c8d; font-size: 0.95rem; display: flex; align-items: center; gap: 5px;">🏢 ${job.job_type || 'Full-time'}</span>
                ${job.is_remote ? '<span style="color: #4caf50; font-size: 0.95rem; display: flex; align-items: center; gap: 5px;">🌐 Remote</span>' : ''}
            </div>
            <div style="color: #5a6c7d; line-height: 1.6; margin-bottom: 15px;">${job.description || 'No description available'}</div>
            ${job.skills && job.skills.length > 0 ? `
                <div style="display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 15px;">
                    ${job.skills.map(skill => `<span style="background: #e3f2fd; color: #1976d2; padding: 5px 12px; border-radius: 20px; font-size: 0.85rem; font-weight: 500;">${skill}</span>`).join('')}
                </div>
            ` : ''}
            <div style="display: flex; gap: 10px;">
                <button onclick="applyJob(${job.id})" class="apply-btn" style="background: linear-gradient(45deg, #4caf50, #66bb6a); flex: 1; padding: 10px 20px; border-radius: 8px; cursor: pointer; font-weight: 600;">Apply Now</button>
                <button onclick="saveJob(${job.id})" class="save-btn" style="flex: 1; padding: 10px 20px; border-radius: 8px; cursor: pointer; font-weight: 600;">Save Job</button>
            </div>
        </div>
    `).join('');
}

// ===============================
// JOB SEARCH FUNCTIONS
// ===============================

async function searchJobs() {
    const searchParams = {
        search: document.getElementById('job-search').value.trim(),
        location: document.getElementById('location-filter').value,
        salary: document.getElementById('salary-filter').value
    };

    // Remove empty parameters
    Object.keys(searchParams).forEach(key => {
        if (!searchParams[key]) delete searchParams[key];
    });

    await loadJobs(searchParams);
}

// ===============================
// JOB ACTION FUNCTIONS
// ===============================

function applyJob(jobId) {
    if (!window.currentUser) {
        showNotification('Please login to apply for jobs', true);
        return;
    }
    showNotification('Application submitted successfully!');
}

function saveJob(jobId) {
    if (!window.currentUser) {
        showNotification('Please login to save jobs', true);
        return;
    }
    showNotification('Job saved to your favorites!');
}

// Make functions globally available
window.loadJobs = loadJobs;
window.displayJobs = displayJobs;
window.searchJobs = searchJobs;
window.applyJob = applyJob;
window.saveJob = saveJob;