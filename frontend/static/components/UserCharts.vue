<template>
    <div class="charts-section">
        <h4 class="mb-4">My Parking Analytics</h4>
        
        <div v-if="loading" class="text-center py-5">
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Loading charts...</span>
            </div>
            <p class="mt-2">Loading your analytics data...</p>
        </div>

        <div v-else-if="error" class="alert alert-danger">
            {{ error }}
        </div>

        <div v-else class="row g-3">
            <!-- Monthly Bookings Chart -->
            <div class="col-12 col-lg-6">
                <div class="card shadow h-100">
                    <div class="card-header bg-primary text-white">
                        <h6 class="mb-0">Monthly Bookings</h6>
                    </div>
                    <div class="card-body">
                        <div class="chart-container">
                            <canvas ref="bookingsChart"></canvas>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Spending Over Time Chart -->
            <div class="col-12 col-lg-6">
                <div class="card shadow h-100">
                    <div class="card-header bg-success text-white">
                        <h6 class="mb-0">Spending Over Time</h6>
                    </div>
                    <div class="card-body">
                        <div class="chart-container">
                            <canvas ref="spendingChart"></canvas>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Favorite Lots Chart -->
            <div class="col-12 col-lg-6">
                <div class="card shadow h-100">
                    <div class="card-header bg-info text-white">
                        <h6 class="mb-0">Favorite Parking Lots</h6>
                    </div>
                    <div class="card-body">
                        <div class="chart-container">
                            <canvas ref="favoritesChart"></canvas>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<script>
export default {
    data() {
        return {
            loading: true,
            error: null,
            charts: {
                bookings: null,
                spending: null,
                favorites: null
            }
        }
    },
    async mounted() {
        await this.fetchChartData();
    },
    beforeUnmount() {
        // Destroy charts to prevent memory leaks
        if (this.charts.bookings) this.charts.bookings.destroy();
        if (this.charts.spending) this.charts.spending.destroy();
        if (this.charts.favorites) this.charts.favorites.destroy();
    },
    methods: {
        async fetchChartData() {
            this.loading = true;
            this.error = null;
            
            try {
                const response = await axios.get('/api/analytics/user/charts', {
                    headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
                });
                
                const data = response.data;
                
                // Create charts after data is loaded
                this.$nextTick(() => {
                    this.createBookingsChart(data.monthly_bookings);
                    this.createSpendingChart(data.spending_over_time);
                    this.createFavoritesChart(data.favorite_lots);
                });
                
            } catch (err) {
                console.error('Error fetching chart data:', err);
                this.error = err.response?.data?.message || 'Failed to load analytics data';
            } finally {
                this.loading = false;
            }
        },
        
        createBookingsChart(data) {
            const ctx = this.$refs.bookingsChart.getContext('2d');
            this.charts.bookings = new Chart(ctx, {
                type: 'bar',
                data: data,
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: false
                        },
                        title: {
                            display: false
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            ticks: {
                                stepSize: 1
                            }
                        }
                    }
                }
            });
        },
        
        createSpendingChart(data) {
            const ctx = this.$refs.spendingChart.getContext('2d');
            this.charts.spending = new Chart(ctx, {
                type: 'line',
                data: data,
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: true,
                            position: 'top'
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            ticks: {
                                callback: function(value) {
                                    return '₹' + value.toFixed(2);
                                }
                            }
                        }
                    }
                }
            });
        },
        
        createFavoritesChart(data) {
            const ctx = this.$refs.favoritesChart.getContext('2d');
            const isMobile = window.innerWidth < 768;
            this.charts.favorites = new Chart(ctx, {
                type: 'doughnut',
                data: data,
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: true,
                            position: isMobile ? 'bottom' : 'right'
                        }
                    }
                }
            });
        }
    }
}
</script>

<style scoped>
.charts-section {
    margin-top: 2rem;
}

.card {
    border: none;
}

.card-header {
    border-bottom: none;
}

.chart-container {
    position: relative;
    height: 300px;
    width: 100%;
}

@media (max-width: 767.98px) {
    .charts-section {
        margin-top: 1rem;
    }
    
    .chart-container {
        height: 250px;
    }
}
</style>
