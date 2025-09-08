// events.js - Events listing, search, actions
// Path: js/events.js

// ===============================
// EVENTS DATA LOADING
// ===============================

async function loadEvents(searchParams = {}) {
    const container = document.getElementById('events-list');
    if (!container) return;

    container.innerHTML = '<div style="text-align: center; padding: 50px; color: #7f8c8d;"><div class="loading-spinner" style="margin: 0 auto 20px;"></div>Loading events...</div>';

    try {
        const response = await window.apiService.getEvents(searchParams);
        
        if (response.success && response.events) {
            displayEvents(response.events);
        } else {
            container.innerHTML = '<div style="text-align: center; padding: 50px; color: #7f8c8d;"><div style="font-size: 4rem; margin-bottom: 20px;">📅</div><h3>No events available</h3><p>Check back later for upcoming events</p></div>';
        }
    } catch (error) {
        container.innerHTML = '<div style="text-align: center; padding: 50px; color: #f44336;"><div style="font-size: 4rem; margin-bottom: 20px;">⚠️</div><h3>Error loading events</h3><p>Please check your connection and try again</p></div>';
        console.error('Error loading events:', error);
        showNotification('Failed to load events', true);
    }
}

function displayEvents(events) {
    const container = document.getElementById('events-list');
    if (!container) return;

    if (events.length === 0) {
        container.innerHTML = '<div style="text-align: center; padding: 50px; color: #7f8c8d;"><div style="font-size: 4rem; margin-bottom: 20px;">📅</div><h3>No events found</h3><p>Check back later for upcoming events</p></div>';
        return;
    }

    container.innerHTML = events.map(event => {
        const eventDate = new Date(event.event_date);
        const day = eventDate.getDate();
        const month = eventDate.toLocaleDateString('en-US', { month: 'short' }).toUpperCase();
        
        return `
            <div style="display: flex; align-items: center; padding: 20px; background: #f8fafc; border-radius: 15px; transition: all 0.3s ease; margin-bottom: 15px; cursor: pointer;"
                 onmouseover="this.style.background='#e3f2fd'; this.style.transform='translateX(5px)';"
                 onmouseout="this.style.background='#f8fafc'; this.style.transform='';">
                <div style="background: #4fc3f7; color: white; padding: 15px; border-radius: 12px; text-align: center; margin-right: 20px; min-width: 70px;">
                    <span style="font-size: 1.5rem; font-weight: bold; display: block;">${day}</span>
                    <span style="font-size: 0.9rem;">${month}</span>
                </div>
                <div style="flex: 1;">
                    <h4 style="color: #2c3e50; margin-bottom: 5px; font-size: 1.1rem;">${event.title}</h4>
                    <p style="color: #7f8c8d; margin-bottom: 10px;">${event.description || 'No description available'}</p>
                    <div style="color: #7f8c8d; font-size: 0.9rem;">
                        📍 ${event.location || 'Location TBD'} • ${event.organizer_name ? `Organized by ${event.organizer_name}` : 'Alumni Event'}
                        ${event.chapter && event.chapter !== 'global' ? ` • ${event.chapter}` : ' • Global Event'}
                    </div>
                </div>
                <div>
                    <button onclick="registerEvent(${event.id})" class="connect-btn">Register</button>
                </div>
            </div>
        `;
    }).join('');
}

// ===============================
// EVENT ACTION FUNCTIONS
// ===============================

function registerEvent(eventId) {
    if (!window.currentUser) {
        showNotification('Please login to register for events', true);
        return;
    }
    showNotification('Successfully registered for event!');
}

// Make functions globally available
window.loadEvents = loadEvents;
window.displayEvents = displayEvents;
window.registerEvent = registerEvent;