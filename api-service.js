// api-service.js - All API communication
// Path: js/api-service.js

class APIService {
    constructor(baseUrl) {
        this.baseUrl = baseUrl;
    }

    async makeRequest(endpoint, options = {}) {
        const url = `${this.baseUrl}${endpoint}`;
        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        };

        // Add authentication token if available
        if (window.authToken) {
            config.headers['Authorization'] = `Bearer ${window.authToken}`;
        }

        try {
            console.log(`🌐 API Request: ${options.method || 'GET'} ${url}`);
            console.log('📤 Request data:', options.body ? JSON.parse(options.body) : 'No body');
            
            const response = await fetch(url, config);
            const data = await response.json();

            console.log(`📡 Response status: ${response.status}`);
            console.log('📥 Response data:', data);

            if (!response.ok) {
                throw new Error(data.message || `HTTP error! status: ${response.status}`);
            }

            return data;
        } catch (error) {
            console.error('❌ API request failed:', error);
            throw error;
        }
    }

    // Authentication methods
    async register(userData) {
        return await this.makeRequest('/register', {
            method: 'POST',
            body: JSON.stringify(userData)
        });
    }

    async login(credentials) {
        return await this.makeRequest('/login', {
            method: 'POST',
            body: JSON.stringify(credentials)
        });
    }

    async getProfile() {
        return await this.makeRequest('/profile');
    }

    async updateProfile(profileData) {
        return await this.makeRequest('/profile', {
            method: 'PUT',
            body: JSON.stringify(profileData)
        });
    }

    // Data fetching methods
    async getAlumni(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        return await this.makeRequest(`/alumni${queryString ? '?' + queryString : ''}`);
    }

    async getJobs(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        return await this.makeRequest(`/jobs${queryString ? '?' + queryString : ''}`);
    }

    async getBusinesses(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        return await this.makeRequest(`/businesses${queryString ? '?' + queryString : ''}`);
    }

    async getEvents(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        return await this.makeRequest(`/events${queryString ? '?' + queryString : ''}`);
    }

    async healthCheck() {
        return await this.makeRequest('/health');
    }
}

// Global API service instance
window.apiService = new APIService('http://127.0.0.1:5000/api');