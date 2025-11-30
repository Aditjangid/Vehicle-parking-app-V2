<template>
    <div class="container mt-3 mt-md-4">
        <div class="d-flex flex-column flex-sm-row justify-content-between align-items-start align-items-sm-center mb-3 mb-md-4 gap-2">
            <h2 class="mb-0">User Dashboard</h2>
            <button class="btn btn-secondary btn-sm" 
                    @click="exportHistory" 
                    :disabled="exportStatus.isExporting">
                <span v-if="exportStatus.isExporting" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                <i v-else class="bi bi-download"></i>
                {{ exportStatus.isExporting ? 'Exporting...' : 'Export History' }}
            </button>
        </div>
        
        <!-- Export Success Notification -->
        <div v-if="exportStatus.showNotification" class="alert alert-success alert-dismissible fade show" role="alert">
            <i class="bi bi-check-circle-fill me-2"></i>
            <strong>Export Ready!</strong> Your parking history has been exported successfully.
            <button type="button" class="btn btn-sm btn-success ms-3" @click="downloadExport">
                <i class="bi bi-download"></i> Download CSV
            </button>
            <button type="button" class="btn-close" @click="dismissNotification" aria-label="Close"></button>
        </div>
        
        <!-- Export Error Notification -->
        <div v-if="exportStatus.error && !exportStatus.isExporting" class="alert alert-danger alert-dismissible fade show" role="alert">
            <i class="bi bi-exclamation-triangle-fill me-2"></i>
            <strong>Export Failed:</strong> {{ exportStatus.error }}
            <button type="button" class="btn-close" @click="exportStatus.error = null" aria-label="Close"></button>
        </div>
        
        <!-- Active Reservations -->
        <div class="card shadow mb-4" v-if="activeReservations.length > 0">
            <div class="card-header bg-success text-white">
                <h5 class="mb-0">Active Parking</h5>
            </div>
            <div class="card-body">
                <div class="row g-3">
                    <div class="col-12 col-sm-6 col-lg-4" v-for="res in activeReservations" :key="res.id">
                        <div class="card h-100">
                            <div class="card-body d-flex flex-column">
                                <h5 class="card-title">{{ res.lot_name }}</h5>
                                <p class="card-text flex-grow-1 small">
                                    <strong>Spot:</strong> {{ res.spot_number }}<br>
                                    <strong>Parked At:</strong> {{ formatDate(res.parking_timestamp) }}<br>
                                    <strong>Rate:</strong> ₹{{ res.price_per_hour }}/hr
                                </p>
                                <button class="btn btn-warning w-100 mt-2" @click="releaseSpot(res.id)" :disabled="releasingId === res.id">
                                    <span v-if="releasingId === res.id" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                                    {{ releasingId === res.id ? 'Releasing...' : 'Release Spot' }}
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Available Parking Lots -->
        <div class="card shadow mb-4">
            <div class="card-header">
                <h5 class="mb-0">Available Parking Lots</h5>
            </div>
            <div class="card-body">
                <div class="row g-3">
                    <div class="col-12 col-sm-6 col-lg-4" v-for="lot in parkingLots" :key="lot.id">
                        <div class="card h-100">
                            <div class="card-body d-flex flex-column">
                                <h5 class="card-title">{{ lot.name }}</h5>
                                <h6 class="card-subtitle mb-2 text-muted">{{ lot.prime_location_name }}</h6>
                                <p class="card-text flex-grow-1 small">
                                    {{ lot.address }}<br>
                                    <strong>Price:</strong> ₹{{ lot.price_per_hour }}/hr<br>
                                    <span :class="{'text-success': getAvailableCount(lot.id) > 0, 'text-danger': getAvailableCount(lot.id) === 0}">
                                        <strong>Available:</strong> {{ getAvailableCount(lot.id) }} spots
                                    </span>
                                </p>
                                <button class="btn btn-primary w-100 mt-2" 
                                        :disabled="getAvailableCount(lot.id) === 0 || bookingId === lot.id"
                                        @click="bookSpot(lot.id)">
                                    <span v-if="bookingId === lot.id" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                                    {{ bookingId === lot.id ? 'Booking...' : (getAvailableCount(lot.id) > 0 ? 'Book Spot' : 'Full') }}
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- User Charts Section -->
        <UserCharts />

        <!-- History -->
        <div class="card shadow">
            <div class="card-header">
                <h5 class="mb-0">Parking History</h5>
            </div>
            <div class="card-body p-0">
                <!-- Desktop Table View -->
                <div class="table-responsive d-none d-md-block">
                    <table class="table table-hover mb-0">
                        <thead>
                            <tr>
                                <th>Lot</th>
                                <th>Spot</th>
                                <th>Parked At</th>
                                <th>Left At</th>
                                <th>Cost</th>
                                <th>Status</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr v-for="res in pastReservations" :key="res.id">
                                <td>{{ res.lot_name }}</td>
                                <td>{{ res.spot_number }}</td>
                                <td>{{ formatDate(res.parking_timestamp) }}</td>
                                <td>{{ formatDate(res.leaving_timestamp) }}</td>
                                <td>₹{{ res.parking_cost }}</td>
                                <td>
                                    <span class="badge" :class="res.status === 'completed' ? 'bg-success' : 'bg-secondary'">
                                        {{ res.status }}
                                    </span>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>
                
                <!-- Mobile Card View -->
                <div class="d-md-none">
                    <div v-for="res in pastReservations" :key="res.id" class="card border-0 border-bottom rounded-0">
                        <div class="card-body">
                            <div class="d-flex justify-content-between align-items-start mb-2">
                                <h6 class="card-title mb-0">{{ res.lot_name }}</h6>
                                <span class="badge" :class="res.status === 'completed' ? 'bg-success' : 'bg-secondary'">
                                    {{ res.status }}
                                </span>
                            </div>
                            <p class="card-text small mb-0">
                                <strong>Spot:</strong> {{ res.spot_number }}<br>
                                <strong>Parked:</strong> {{ formatDate(res.parking_timestamp) }}<br>
                                <strong>Left:</strong> {{ formatDate(res.leaving_timestamp) }}<br>
                                <strong>Cost:</strong> ₹{{ res.parking_cost }}
                            </p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<script>
const { loadModule } = window['vue3-sfc-loader'];

const options = {
    moduleCache: {
        vue: Vue
    },
    async getFile(url) {
        const res = await fetch(url);
        if (!res.ok)
            throw Object.assign(new Error(res.statusText + ' ' + url), { res });
        return {
            getContentData: asBinary => asBinary ? res.arrayBuffer() : res.text(),
        }
    },
    addStyle(textContent) {
        const style = document.createElement('style');
        Object.assign(style, { textContent });
        const ref = document.head.getElementsByTagName('style')[0] || null;
        document.head.insertBefore(style, ref);
    },
}

export default {
    components: {
        UserCharts: () => loadModule('/static/components/UserCharts.vue', options)
    },
    data() {
        return {
            parkingLots: [],
            reservations: [],
            availableSpots: {},
            bookingId: null,
            releasingId: null,
            exportStatus: {
                isExporting: false,
                taskId: null,
                status: null,
                filename: null,
                error: null,
                showNotification: false
            },
            statusCheckInterval: null
        }
    },
    computed: {
        activeReservations() {
            return this.reservations.filter(r => r.status === 'active');
        },
        pastReservations() {
            return this.reservations.filter(r => r.status !== 'active');
        }
    },
    async created() {
        await this.fetchData();
        // Check if there's a pending export task in localStorage
        const pendingTaskId = localStorage.getItem('exportTaskId');
        if (pendingTaskId) {
            this.exportStatus.taskId = pendingTaskId;
            this.exportStatus.isExporting = true;
            this.startStatusPolling();
        }
    },
    beforeUnmount() {
        // Clean up polling interval when component is destroyed
        if (this.statusCheckInterval) {
            clearInterval(this.statusCheckInterval);
        }
    },
    methods: {
        async fetchData() {
            try {
                const [lotsRes, spotsRes, myRes] = await Promise.all([
                    axios.get('/api/parking-lots'),
                    axios.get('/api/parking-spots/available'),
                    axios.get('/api/reservations/my', {
                        headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
                    })
                ]);
                
                this.parkingLots = lotsRes.data;
                this.availableSpots = spotsRes.data;
                this.reservations = myRes.data;
            } catch (err) {
                console.error('Error fetching data:', err);
            }
        },
        getAvailableCount(lotId) {
            return this.availableSpots[lotId] || 0;
        },
        formatDate(dateStr) {
            if (!dateStr) return '-';
            return new Date(dateStr).toLocaleString();
        },
        async bookSpot(lotId) {
            this.bookingId = lotId;
            try {
                await axios.post('/api/reservations', { lot_id: lotId }, {
                    headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
                });
                alert('Spot booked successfully!');
                await this.fetchData();
            } catch (err) {
                alert(err.response?.data?.message || 'Booking failed');
            } finally {
                this.bookingId = null;
            }
        },
        async releaseSpot(id) {
            if (!confirm('Are you sure you want to release this spot?')) return;
            
            this.releasingId = id;
            try {
                const res = await axios.put(`/api/reservations/${id}/release`, {}, {
                    headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
                });
                alert(`Spot released! Total cost: $${res.data.reservation.parking_cost}`);
                await this.fetchData();
            } catch (err) {
                alert(err.response?.data?.message || 'Release failed');
            } finally {
                this.releasingId = null;
            }
        },
        async exportHistory() {
            try {
                this.exportStatus.isExporting = true;
                this.exportStatus.status = 'starting';
                this.exportStatus.error = null;
                this.exportStatus.filename = null;
                this.exportStatus.showNotification = false;
                
                const res = await axios.post('/api/export/csv', {}, {
                    headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
                });
                
                this.exportStatus.taskId = res.data.task_id;
                this.exportStatus.status = 'processing';
                
                // Store task ID in localStorage so we can check it even after page refresh
                localStorage.setItem('exportTaskId', res.data.task_id);
                
                // Start polling for task status
                this.startStatusPolling();
                
            } catch (err) {
                this.exportStatus.isExporting = false;
                this.exportStatus.error = err.response?.data?.message || 'Failed to start export';
                alert(this.exportStatus.error);
            }
        },
        startStatusPolling() {
            // Check status immediately
            this.checkExportStatus();
            
            // Then check every 2 seconds
            this.statusCheckInterval = setInterval(() => {
                this.checkExportStatus();
            }, 2000);
        },
        async checkExportStatus() {
            if (!this.exportStatus.taskId) return;
            
            try {
                const res = await axios.get(`/api/export/status/${this.exportStatus.taskId}`, {
                    headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
                });
                
                this.exportStatus.status = res.data.status;
                
                if (res.data.status === 'SUCCESS') {
                    // Export completed successfully
                    this.exportStatus.isExporting = false;
                    this.exportStatus.filename = res.data.result;
                    this.exportStatus.showNotification = true;
                    
                    // Clear localStorage and stop polling
                    localStorage.removeItem('exportTaskId');
                    if (this.statusCheckInterval) {
                        clearInterval(this.statusCheckInterval);
                        this.statusCheckInterval = null;
                    }
                    
                    // Auto-hide notification after 10 seconds
                    setTimeout(() => {
                        this.exportStatus.showNotification = false;
                    }, 10000);
                    
                } else if (res.data.status === 'FAILURE') {
                    // Export failed
                    this.exportStatus.isExporting = false;
                    this.exportStatus.error = res.data.error || 'Export failed';
                    
                    // Clear localStorage and stop polling
                    localStorage.removeItem('exportTaskId');
                    if (this.statusCheckInterval) {
                        clearInterval(this.statusCheckInterval);
                        this.statusCheckInterval = null;
                    }
                }
                // For PENDING or STARTED states, keep polling
                
            } catch (err) {
                console.error('Error checking export status:', err);
                // Don't stop polling on error, might be temporary network issue
            }
        },
        async downloadExport() {
            if (!this.exportStatus.filename) return;
            
            try {
                const response = await axios.get(`/api/export/download/${this.exportStatus.filename}`, {
                    headers: { Authorization: `Bearer ${localStorage.getItem('token')}` },
                    responseType: 'blob'
                });
                
                // Create a blob URL and trigger download
                const blob = new Blob([response.data], { type: 'text/csv' });
                const url = window.URL.createObjectURL(blob);
                const link = document.createElement('a');
                link.href = url;
                link.download = `parking_history.csv`;
                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
                window.URL.revokeObjectURL(url);
                
                // Hide notification after successful download
                this.exportStatus.showNotification = false;
            } catch (err) {
                console.error('Download error:', err);
                alert('Failed to download export file');
            }
        },
        dismissNotification() {
            this.exportStatus.showNotification = false;
        }
    }
}
</script>
