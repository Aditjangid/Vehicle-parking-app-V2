<template>
    <div class="container mt-4">
        <div class="d-flex justify-content-between align-items-center mb-4">
            <h2>Admin Dashboard</h2>
            <button class="btn btn-primary" @click="showCreateModal">Add Parking Lot</button>
        </div>

        <!-- Stats Cards -->
        <div class="row g-3 mb-4">
            <div class="col-6 col-md-3">
                <div class="card bg-primary text-white h-100">
                    <div class="card-body">
                        <h6 class="card-title mb-2">Total Users</h6>
                        <p class="card-text display-6 mb-0">{{ stats.total_users }}</p>
                    </div>
                </div>
            </div>
            <div class="col-6 col-md-3">
                <div class="card bg-success text-white h-100">
                    <div class="card-body">
                        <h6 class="card-title mb-2">Total Lots</h6>
                        <p class="card-text display-6 mb-0">{{ stats.total_lots }}</p>
                    </div>
                </div>
            </div>
            <div class="col-6 col-md-3">
                <div class="card bg-info text-white h-100">
                    <div class="card-body">
                        <h6 class="card-title mb-2">Total Spots</h6>
                        <p class="card-text display-6 mb-0">{{ stats.total_spots }}</p>
                    </div>
                </div>
            </div>
            <div class="col-6 col-md-3">
                <div class="card bg-warning text-dark h-100">
                    <div class="card-body">
                        <h6 class="card-title mb-2">Occupied</h6>
                        <p class="card-text display-6 mb-0">{{ stats.occupied_spots }}</p>
                    </div>
                </div>
            </div>
        </div>

        <!-- Charts Section -->
        <AdminCharts />

        <!-- Parking Lots Table -->
        <div class="card shadow mb-4">
            <div class="card-header">
                <h5 class="mb-0">Parking Lots</h5>
            </div>
            <div class="card-body p-0">
                <!-- Desktop Table View -->
                <div class="table-responsive d-none d-md-block">
                    <table class="table table-hover mb-0">
                        <thead>
                            <tr>
                                <th>Name</th>
                                <th>Location</th>
                                <th>Address</th>
                                <th>Price/Hr</th>
                                <th>Spots</th>
                                <th>Actions</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr v-for="lot in parkingLots" :key="lot.id">
                                <td>{{ lot.name }}</td>
                                <td>{{ lot.prime_location_name }}</td>
                                <td>{{ lot.address }}</td>
                                <td>₹{{ lot.price_per_hour }}</td>
                                <td>{{ lot.number_of_spots }}</td>
                                <td>
                                    <button class="btn btn-sm btn-info me-2" @click="editLot(lot)">
                                        <i class="bi bi-pencil"></i> Edit
                                    </button>
                                    <button class="btn btn-sm btn-danger" @click="deleteLot(lot.id)">
                                        <i class="bi bi-trash"></i> Delete
                                    </button>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>
                
                <!-- Mobile Card View -->
                <div class="d-md-none">
                    <div v-for="lot in parkingLots" :key="lot.id" class="card border-0 border-bottom rounded-0">
                        <div class="card-body">
                            <h6 class="card-title mb-2">{{ lot.name }}</h6>
                            <p class="card-text small mb-2">
                                <strong>Location:</strong> {{ lot.prime_location_name }}<br>
                                <strong>Address:</strong> {{ lot.address }}<br>
                                <strong>Price:</strong> ₹{{ lot.price_per_hour }}/hr<br>
                                <strong>Spots:</strong> {{ lot.number_of_spots }}
                            </p>
                            <div class="d-flex gap-2">
                                <button class="btn btn-sm btn-info flex-fill" @click="editLot(lot)">
                                    <i class="bi bi-pencil"></i> Edit
                                </button>
                                <button class="btn btn-sm btn-danger flex-fill" @click="deleteLot(lot.id)">
                                    <i class="bi bi-trash"></i> Delete
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Create/Edit Modal -->
        <div class="modal fade" id="lotModal" tabindex="-1" ref="lotModal">
            <div class="modal-dialog modal-dialog-centered modal-dialog-scrollable">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">{{ isEditing ? 'Edit Parking Lot' : 'Add Parking Lot' }}</h5>
                        <button type="button" class="btn-close" @click="closeModal"></button>
                    </div>
                    <div class="modal-body">
                        <div v-if="error" class="alert alert-danger">{{ error }}</div>
                        <form @submit.prevent="saveLot" novalidate ref="lotForm">
                            <div class="mb-3">
                                <label class="form-label">Name <span class="text-danger">*</span></label>
                                <input 
                                    type="text" 
                                    class="form-control" 
                                    :class="{'is-invalid': validationErrors.name, 'is-valid': currentLot.name && !validationErrors.name}"
                                    v-model="currentLot.name" 
                                    required
                                    minlength="3"
                                    maxlength="100"
                                    @input="clearFieldError('name')"
                                    @blur="validateField('name')"
                                    placeholder="e.g., Downtown Parking"
                                >
                                <div class="invalid-feedback" v-if="validationErrors.name">
                                    {{ validationErrors.name }}
                                </div>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Prime Location Name</label>
                                <input 
                                    type="text" 
                                    class="form-control" 
                                    :class="{'is-invalid': validationErrors.prime_location_name}"
                                    v-model="currentLot.prime_location_name"
                                    maxlength="100"
                                    @input="clearFieldError('prime_location_name')"
                                    @blur="validateField('prime_location_name')"
                                    placeholder="e.g., City Center"
                                >
                                <div class="invalid-feedback" v-if="validationErrors.prime_location_name">
                                    {{ validationErrors.prime_location_name }}
                                </div>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Address <span class="text-danger">*</span></label>
                                <input 
                                    type="text" 
                                    class="form-control" 
                                    :class="{'is-invalid': validationErrors.address, 'is-valid': currentLot.address && !validationErrors.address}"
                                    v-model="currentLot.address" 
                                    required
                                    minlength="5"
                                    maxlength="200"
                                    @input="clearFieldError('address')"
                                    @blur="validateField('address')"
                                    placeholder="e.g., 123 Main Street"
                                >
                                <div class="invalid-feedback" v-if="validationErrors.address">
                                    {{ validationErrors.address }}
                                </div>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Pin Code <span class="text-danger">*</span></label>
                                <input 
                                    type="text" 
                                    class="form-control" 
                                    :class="{'is-invalid': validationErrors.pin_code, 'is-valid': currentLot.pin_code && !validationErrors.pin_code}"
                                    v-model="currentLot.pin_code" 
                                    required
                                    pattern="^\d{5,6}$"
                                    minlength="5"
                                    maxlength="6"
                                    @input="clearFieldError('pin_code')"
                                    @blur="validateField('pin_code')"
                                    placeholder="e.g., 12345"
                                >
                                <div class="invalid-feedback" v-if="validationErrors.pin_code">
                                    {{ validationErrors.pin_code }}
                                </div>
                                <small class="form-text text-muted">Enter 5 or 6 digit pin code</small>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Price per Hour (₹) <span class="text-danger">*</span></label>
                                <input 
                                    type="number" 
                                    step="0.01" 
                                    class="form-control" 
                                    :class="{'is-invalid': validationErrors.price_per_hour, 'is-valid': currentLot.price_per_hour > 0 && !validationErrors.price_per_hour}"
                                    v-model.number="currentLot.price_per_hour" 
                                    required
                                    min="0.01"
                                    max="1000"
                                    @input="clearFieldError('price_per_hour')"
                                    @blur="validateField('price_per_hour')"
                                    placeholder="e.g., 5.00"
                                >
                                <div class="invalid-feedback" v-if="validationErrors.price_per_hour">
                                    {{ validationErrors.price_per_hour }}
                                </div>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Number of Spots <span class="text-danger">*</span></label>
                                <input 
                                    type="number" 
                                    class="form-control" 
                                    :class="{'is-invalid': validationErrors.number_of_spots, 'is-valid': currentLot.number_of_spots > 0 && !validationErrors.number_of_spots}"
                                    v-model.number="currentLot.number_of_spots" 
                                    required
                                    min="1"
                                    max="1000"
                                    @input="clearFieldError('number_of_spots')"
                                    @blur="validateField('number_of_spots')"
                                    placeholder="e.g., 50"
                                >
                                <div class="invalid-feedback" v-if="validationErrors.number_of_spots">
                                    {{ validationErrors.number_of_spots }}
                                </div>
                                <small v-if="isEditing" class="form-text text-warning">
                                    <i class="bi bi-exclamation-triangle"></i> Decreasing spots is only allowed if spots are empty.
                                </small>
                            </div>
                            <div class="d-grid">
                                <button type="submit" class="btn btn-primary" :disabled="isLoading">
                                    <span v-if="isLoading" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                                    {{ isLoading ? 'Saving...' : 'Save' }}
                                </button>
                            </div>
                        </form>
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
        AdminCharts: () => loadModule('/static/components/AdminCharts.vue', options)
    },
    data() {
        return {
            stats: {
                total_users: 0,
                total_lots: 0,
                total_spots: 0,
                occupied_spots: 0
            },
            parkingLots: [],
            currentLot: {},
            isEditing: false,
            modal: null,
            isLoading: false,
            error: null,
            validationErrors: {}
        }
    },
    async created() {
        await this.fetchStats();
        await this.fetchParkingLots();
    },
    mounted() {
        if (window.bootstrap) {
            this.modal = new window.bootstrap.Modal(this.$refs.lotModal);
        }
    },
    methods: {
        async fetchStats() {
            try {
                const res = await axios.get('/api/admin/dashboard', {
                    headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
                });
                this.stats = res.data;
            } catch (err) {
                console.error('Error fetching stats:', err);
            }
        },
        async fetchParkingLots() {
            try {
                const res = await axios.get('/api/parking-lots');
                this.parkingLots = res.data;
            } catch (err) {
                console.error('Error fetching lots:', err);
            }
        },
        validateField(fieldName) {
            const errors = {};
            
            if (fieldName === 'name') {
                if (!this.currentLot.name || this.currentLot.name.trim() === '') {
                    errors.name = 'Parking lot name is required';
                } else if (this.currentLot.name.length < 3) {
                    errors.name = 'Name must be at least 3 characters';
                } else if (this.currentLot.name.length > 100) {
                    errors.name = 'Name must not exceed 100 characters';
                }
            }
            
            if (fieldName === 'prime_location_name') {
                if (this.currentLot.prime_location_name && this.currentLot.prime_location_name.length > 100) {
                    errors.prime_location_name = 'Prime location name must not exceed 100 characters';
                }
            }
            
            if (fieldName === 'address') {
                if (!this.currentLot.address || this.currentLot.address.trim() === '') {
                    errors.address = 'Address is required';
                } else if (this.currentLot.address.length < 5) {
                    errors.address = 'Address must be at least 5 characters';
                } else if (this.currentLot.address.length > 200) {
                    errors.address = 'Address must not exceed 200 characters';
                }
            }
            
            if (fieldName === 'pin_code') {
                if (!this.currentLot.pin_code || this.currentLot.pin_code.trim() === '') {
                    errors.pin_code = 'Pin code is required';
                } else if (!/^\d{5,6}$/.test(this.currentLot.pin_code)) {
                    errors.pin_code = 'Pin code must be 5 or 6 digits';
                }
            }
            
            if (fieldName === 'price_per_hour') {
                const price = parseFloat(this.currentLot.price_per_hour);
                if (isNaN(price) || price <= 0) {
                    errors.price_per_hour = 'Price must be greater than 0';
                } else if (price > 1000) {
                    errors.price_per_hour = 'Price must not exceed ₹1000';
                }
            }
            
            if (fieldName === 'number_of_spots') {
                const spots = parseInt(this.currentLot.number_of_spots);
                if (isNaN(spots) || spots < 1) {
                    errors.number_of_spots = 'Number of spots must be at least 1';
                } else if (spots > 1000) {
                    errors.number_of_spots = 'Number of spots must not exceed 1000';
                }
            }
            
            this.validationErrors = { ...this.validationErrors, ...errors };
            return Object.keys(errors).length === 0;
        },
        
        validateForm() {
            this.validationErrors = {};
            let isValid = true;
            
            const fields = ['name', 'address', 'pin_code', 'price_per_hour', 'number_of_spots'];
            fields.forEach(field => {
                if (!this.validateField(field)) isValid = false;
            });
            
            // Also validate optional field if it has a value
            if (this.currentLot.prime_location_name) {
                if (!this.validateField('prime_location_name')) isValid = false;
            }
            
            return isValid;
        },
        
        clearFieldError(fieldName) {
            if (this.validationErrors[fieldName]) {
                const errors = { ...this.validationErrors };
                delete errors[fieldName];
                this.validationErrors = errors;
            }
        },
        
        showCreateModal() {
            this.isEditing = false;
            this.error = null;
            this.validationErrors = {};
            this.currentLot = {
                name: '',
                prime_location_name: '',
                address: '',
                pin_code: '',
                price_per_hour: 0,
                number_of_spots: 10
            };
            if (this.modal) this.modal.show();
        },
        editLot(lot) {
            this.isEditing = true;
            this.error = null;
            this.validationErrors = {};
            this.currentLot = { ...lot };
            if (this.modal) this.modal.show();
        },
        closeModal() {
            this.validationErrors = {};
            if (this.modal) this.modal.hide();
        },
        async saveLot() {
            this.error = null;
            
            if (!this.validateForm()) {
                this.error = 'Please fix the validation errors before submitting';
                return;
            }
            
            this.isLoading = true;
            try {
                const headers = { Authorization: `Bearer ${localStorage.getItem('token')}` };
                if (this.isEditing) {
                    await axios.put(`/api/parking-lots/${this.currentLot.id}`, this.currentLot, { headers });
                } else {
                    await axios.post('/api/parking-lots', this.currentLot, { headers });
                }
                
                this.validationErrors = {};
                if (this.modal) this.modal.hide();
                await this.fetchParkingLots();
                await this.fetchStats();
                // Optional: Show success toast
            } catch (err) {
                console.error('Error in saveLot:', err);
                this.error = err.response?.data?.message || err.message || 'Error saving parking lot';
            } finally {
                this.isLoading = false;
            }
        },
        async deleteLot(id) {
            if (!confirm('Are you sure you want to delete this parking lot?')) return;
            
            try {
                await axios.delete(`/api/parking-lots/${id}`, {
                    headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
                });
                await this.fetchParkingLots();
                await this.fetchStats();
            } catch (err) {
                alert(err.response?.data?.message || 'Error deleting parking lot');
            }
        }
    }
}
</script>
