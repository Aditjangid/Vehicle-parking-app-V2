<template>
    <div class="row justify-content-center mt-3 mt-md-5">
        <div class="col-12 col-sm-10 col-md-8 col-lg-5 col-xl-4">
            <div class="card shadow">
                <div class="card-body p-4">
                    <h3 class="text-center mb-4">
                        <i class="bi bi-person-plus"></i> Register
                    </h3>
                    <form @submit.prevent="register" novalidate ref="registerForm">
                        <div class="mb-3">
                            <label class="form-label">Username</label>
                            <input 
                                type="text" 
                                class="form-control" 
                                :class="{'is-invalid': validationErrors.username, 'is-valid': username && !validationErrors.username}"
                                v-model="username" 
                                required
                                minlength="3"
                                maxlength="50"
                                pattern="^[a-zA-Z0-9_]+$"
                                @input="clearFieldError('username')"
                                @blur="validateField('username')"
                                placeholder="Enter username (letters, numbers, underscore)"
                            >
                            <div class="invalid-feedback" v-if="validationErrors.username">
                                {{ validationErrors.username }}
                            </div>
                            <div class="valid-feedback" v-if="username && !validationErrors.username">
                                Username looks good!
                            </div>
                        </div>
                        <div class="mb-3">
                            <label class="form-label">Email</label>
                            <input 
                                type="email" 
                                class="form-control" 
                                :class="{'is-invalid': validationErrors.email, 'is-valid': email && !validationErrors.email}"
                                v-model="email" 
                                required
                                @input="clearFieldError('email')"
                                @blur="validateField('email')"
                                placeholder="Enter your email address"
                            >
                            <div class="invalid-feedback" v-if="validationErrors.email">
                                {{ validationErrors.email }}
                            </div>
                            <div class="valid-feedback" v-if="email && !validationErrors.email">
                                Email looks good!
                            </div>
                        </div>
                        <div class="mb-3">
                            <label class="form-label">Password</label>
                            <input 
                                type="password" 
                                class="form-control" 
                                :class="{'is-invalid': validationErrors.password, 'is-valid': password && !validationErrors.password}"
                                v-model="password" 
                                required
                                minlength="6"
                                @input="clearFieldError('password')"
                                @blur="validateField('password')"
                                placeholder="Enter password (min 6 characters)"
                            >
                            <div class="invalid-feedback" v-if="validationErrors.password">
                                {{ validationErrors.password }}
                            </div>
                            <div class="valid-feedback" v-if="password && !validationErrors.password">
                                Password strength: {{ getPasswordStrength() }}
                            </div>
                            <small class="form-text text-muted">Password must be at least 6 characters long</small>
                        </div>
                        <div class="d-grid">
                            <button type="submit" class="btn btn-primary btn-lg">
                                <i class="bi bi-person-plus"></i> Register
                            </button>
                        </div>
                        <div class="mt-3 text-center">
                            <p class="mb-0">Already have an account? <router-link to="/login">Login</router-link></p>
                        </div>
                        <div v-if="error" class="alert alert-danger mt-3">{{ error }}</div>
                    </form>
                </div>
            </div>
        </div>
    </div>
</template>

<script>
export default {
    data() {
        return {
            username: '',
            email: '',
            password: '',
            error: null,
            validationErrors: {}
        }
    },
    methods: {
        validateField(fieldName) {
            const errors = {};
            
            if (fieldName === 'username') {
                if (!this.username || this.username.trim() === '') {
                    errors.username = 'Username is required';
                } else if (this.username.length < 3) {
                    errors.username = 'Username must be at least 3 characters';
                } else if (this.username.length > 50) {
                    errors.username = 'Username must not exceed 50 characters';
                } else if (!/^[a-zA-Z0-9_]+$/.test(this.username)) {
                    errors.username = 'Username can only contain letters, numbers, and underscores';
                }
            }
            
            if (fieldName === 'email') {
                if (!this.email || this.email.trim() === '') {
                    errors.email = 'Email is required';
                } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(this.email)) {
                    errors.email = 'Please enter a valid email address';
                }
            }
            
            if (fieldName === 'password') {
                if (!this.password || this.password.trim() === '') {
                    errors.password = 'Password is required';
                } else if (this.password.length < 6) {
                    errors.password = 'Password must be at least 6 characters';
                } else if (this.password.length > 100) {
                    errors.password = 'Password must not exceed 100 characters';
                }
            }
            
            this.validationErrors = { ...this.validationErrors, ...errors };
            return Object.keys(errors).length === 0;
        },
        
        validateForm() {
            this.validationErrors = {};
            let isValid = true;
            
            if (!this.validateField('username')) isValid = false;
            if (!this.validateField('email')) isValid = false;
            if (!this.validateField('password')) isValid = false;
            
            return isValid;
        },
        
        clearFieldError(fieldName) {
            if (this.validationErrors[fieldName]) {
                const errors = { ...this.validationErrors };
                delete errors[fieldName];
                this.validationErrors = errors;
            }
        },
        
        getPasswordStrength() {
            if (!this.password) return '';
            
            const length = this.password.length;
            const hasUpper = /[A-Z]/.test(this.password);
            const hasLower = /[a-z]/.test(this.password);
            const hasNumber = /[0-9]/.test(this.password);
            const hasSpecial = /[^A-Za-z0-9]/.test(this.password);
            
            let strength = 0;
            if (length >= 6) strength++;
            if (length >= 10) strength++;
            if (hasUpper && hasLower) strength++;
            if (hasNumber) strength++;
            if (hasSpecial) strength++;
            
            if (strength <= 2) return 'Weak';
            if (strength <= 3) return 'Medium';
            return 'Strong';
        },
        
        async register() {
            this.error = null;
            
            if (!this.validateForm()) {
                return;
            }
            
            try {
                await axios.post('/api/auth/register', {
                    username: this.username,
                    email: this.email,
                    password: this.password
                });
                
                alert('Registration successful! Please login.');
                this.$router.push('/login');
            } catch (err) {
                this.error = err.response?.data?.message || 'Registration failed';
            }
        }
    }
}
</script>
