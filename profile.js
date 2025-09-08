// profile.js - Profile update and dashboard UI
// Path: js/profile.js

// ===============================
// PROFILE MANAGEMENT
// ===============================

async function updateProfile() {
    if (!window.currentUser) {
        showNotification('Please login to update profile', true);
        return;
    }

    const profileData = {
        full_name: document.getElementById('profile-name').value.trim(),
        email: document.getElementById('profile-email').value.trim(),
        position: document.getElementById('profile-position').value.trim(),
        company: document.getElementById('profile-company').value.trim(),
        batch_year: parseInt(document.getElementById('profile-batch').value),
        location: document.getElementById('profile-location').value.trim(),
        bio: document.getElementById('profile-bio').value.trim()
    };

    try {
        const response = await window.apiService.updateProfile(profileData);
        
        if (response.success) {
            window.currentUser = response.user;
            updateUserInterface();
            showNotification('Profile updated successfully!');
        } else {
            showNotification(response.message, true);
        }
    } catch (error) {
        showNotification(error.message || 'Failed to update profile', true);
        console.error('Profile update error:', error);
    }
}

// ===============================
// DASHBOARD DATA LOADING
// ===============================

async function loadDashboardData() {
    try {
        // Load recent jobs for dashboard
        const jobsResponse = await window.apiService.getJobs({ limit: 3 });
        if (jobsResponse.success && jobsResponse.jobs) {
            const dashboardJobs = document.getElementById('dashboard-jobs');
            if (dashboardJobs) {
                dashboardJobs.innerHTML = jobsResponse.jobs.slice(0, 2).map(job => `
                    <div style="padding: 15px; background: #f8fafc; border-radius: 10px; margin-bottom: 10px; cursor: pointer;" onclick="showSection('jobs')">
                        <div style="font-weight: 600; color: #2c3e50; margin-bottom: 5px;">${job.title}</div>
                        <div style="color: #4fc3f7; font-size: 0.9rem;">${job.company}</div>
                        <div style="color: #7f8c8d; font-size: 0.8rem; margin-top: 5px;">${job.location || 'Remote'} • ${job.salary_range || 'Competitive'}</div>
                    </div>
                `).join('') || '<div style="color: #7f8c8d; text-align: center; padding: 20px;">No jobs available</div>';
            }
        }

        // Load recent alumni
        const alumniResponse = await window.apiService.getAlumni({ limit: 3 });
        if (alumniResponse.success && alumniResponse.alumni) {
            const dashboardAlumni = document.getElementById('dashboard-alumni');
            if (dashboardAlumni) {
                dashboardAlumni.innerHTML = alumniResponse.alumni.slice(0, 2).map(alum => `
                    <div style="display: flex; align-items: center; padding: 15px; background: #f8fafc; border-radius: 10px; margin-bottom: 10px; cursor: pointer;" onclick="showSection('alumni')">
                        <div style="width: 40px; height: 40px; background: linear-gradient(135deg, #4fc3f7, #29b6f6); border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; margin-right: 15px; font-size: 0.9rem;">
                            ${(alum.full_name || alum.username || 'A').slice(0, 2).toUpperCase()}
                        </div>
                        <div>
                            <div style="font-weight: 600; color: #2c3e50; font-size: 0.9rem;">${alum.full_name || alum.username}</div>
                            <div style="color: #7f8c8d; font-size: 0.8rem;">${alum.position || 'Professional'} • Batch ${alum.batch_year || 'Unknown'}</div>
                        </div>
                    </div>
                `).join('') || '<div style="color: #7f8c8d; text-align: center; padding: 20px;">No alumni found</div>';
            }
        }

        // Load events
        const eventsResponse = await window.apiService.getEvents({ limit: 3 });
        if (eventsResponse.success && eventsResponse.events) {
            const dashboardEvents = document.getElementById('dashboard-events');
            if (dashboardEvents) {
                dashboardEvents.innerHTML = eventsResponse.events.slice(0, 2).map(event => {
                    const eventDate = new Date(event.event_date);
                    const day = eventDate.getDate();
                    const month = eventDate.toLocaleDateString('en-US', { month: 'short' }).toUpperCase();
                    
                    return `
                        <div style="display: flex; align-items: center; padding: 15px; background: #f8fafc; border-radius: 10px; margin-bottom: 10px; cursor: pointer;" onclick="showSection('events')">
                            <div style="background: #4fc3f7; color: white; padding: 10px; border-radius: 8px; text-align: center; margin-right: 15px; min-width: 50px;">
                                <span style="font-size: 1.2rem; font-weight: bold; display: block;">${day}</span>
                                <span style="font-size: 0.7rem;">${month}</span>
                            </div>
                            <div>
                                <div style="font-weight: 600; color: #2c3e50; font-size: 0.9rem; margin-bottom: 2px;">${event.title}</div>
                                <div style="color: #7f8c8d; font-size: 0.8rem;">${event.location || 'Virtual Event'}</div>
                            </div>
                        </div>
                    `;
                }).join('') || '<div style="color: #7f8c8d; text-align: center; padding: 20px;">No upcoming events</div>';
            }
        }

    } catch (error) {
        console.error('Error loading dashboard data:', error);
        // Set fallback content for dashboard sections
        const sections = ['dashboard-jobs', 'dashboard-alumni', 'dashboard-events'];
        sections.forEach(sectionId => {
            const element = document.getElementById(sectionId);
            if (element) {
                element.innerHTML = '<div style="color: #f44336; text-align: center; padding: 20px; font-size: 0.9rem;">Unable to load data</div>';
            }
        });
    }
}

// Make functions globally available
window.updateProfile = updateProfile;
window.loadDashboardData = loadDashboardData;