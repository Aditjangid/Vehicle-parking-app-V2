<template>
    <div class="row justify-content-center mt-3 mt-md-5">
        <div class="col-12 col-sm-10 col-md-8 col-lg-5 col-xl-4">
            <div class="card shadow">
                <div class="card-body p-4">
                    <h3 class="text-center mb-4">
                        <i class="bi bi-box-arrow-in-right"></i> Login
                    </h3>
                    <form @submit.prevent="login" novalidate ref="loginForm">
                        <div class="mb-3">
                            <label class="form-label">Username</label>
                            <input 
                                type="text" 
                                class="form-control" 
                                :class="{'is-invalid': validationErrors.username}"
                                v-model="username" 
                                required
                                minlength="3"
                                maxlength="50"
                                @input="clearFieldError('username')"
                                @blur="validateField('username')"
                                placeholder="Enter your username"
                            >
                            <div class="invalid-feedback" v-if="validationErrors.username">
                                {{ validationErrors.username }}
                            </div>
                        </div>
                        <div class="mb-3">
                            <label class="form-label">Password</label>
                            <input 
                                type="password" 
                                class="form-control" 
                                :class="{'is-invalid': validationErrors.password}"
                                v-model="password" 
                                required
                                minlength="6"
                                @input="clearFieldError('password')"
                                @blur="validateField('password')"
                                placeholder="Enter your password"
                            >
                            <div class="invalid-feedback" v-if="validationErrors.password">
                                {{ validationErrors.password }}
                            </div>
                        </div>
                        <div class="d-grid">
                            <button type="submit" class="btn btn-primary btn-lg">
                                <i class="bi bi-box-arrow-in-right"></i> Login
                            </button>
                        </div>
                        <div class="mt-3 text-center">
                            <p class="mb-0">Don't have an account? <router-link to="/register">Register</router-link></p>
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
                }
            }
            
            if (fieldName === 'password') {
                if (!this.password || this.password.trim() === '') {
                    errors.password = 'Password is required';
                } else if (this.password.length < 6) {
                    errors.password = 'Password must be at least 6 characters';
                }
            }
            
            this.validationErrors = { ...this.validationErrors, ...errors };
            return Object.keys(errors).length === 0;
        },
        
        validateForm() {
            this.validationErrors = {};
            let isValid = true;
            
            if (!this.validateField('username')) isValid = false;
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
        
        async login() {
            this.error = null;
            
            if (!this.validateForm()) {
                return;
            }
            
            try {
                const response = await axios.post('/api/auth/login', {
                    username: this.username,
                    password: this.password
                });
                
                const { access_token, user } = response.data;
                
                localStorage.setItem('token', access_token);
                localStorage.setItem('user', JSON.stringify(user));
                
                // Update root app state
                this.$root.user = user;
                this.$root.token = access_token;
                
                if (user.role === 'admin') {
                    this.$router.push('/admin/dashboard');
                } else {
                    this.$router.push('/user/dashboard');
                }
            } catch (err) {
                this.error = err.response?.data?.message || 'Login failed';
            }
        }
    }
}
</script>
