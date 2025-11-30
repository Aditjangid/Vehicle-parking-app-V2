<template>
    <div class="charts-section">
        <h4 class="mb-4">Analytics Overview</h4>
        
        <div v-if="loading" class="text-center py-5">
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Loading charts...</span>
            </div>
            <p class="mt-2">Loading analytics data...</p>
        </div>

        <div v-else-if="error" class="alert alert-danger">
            {{ error }}
        </div>

        <div v-else class="row g-3">
            <!-- Spots per Lot Chart -->
            <div class="col-12 col-lg-6">
                <div class="card shadow h-100">
                    <div class="card-header bg-primary text-white">
                        <h6 class="mb-0">Spots per Parking Lot</h6>
                    </div>
                    <div class="card-body">
                        <div class="chart-container">
                            <canvas ref="spotsChart"></canvas>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Occupancy Rate Chart -->
            <div class="col-12 col-lg-6">
                <div class="card shadow h-100">
                    <div class="card-header bg-success text-white">
                        <h6 class="mb-0">Occupancy Rate (Last 7 Days)</h6>
                    </div>
                    <div class="card-body">
                        <div class="chart-container">
                            <canvas ref="occupancyChart"></canvas>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Reservation Status Chart -->
            <div class="col-12 col-lg-6">
                <div class="card shadow h-100">
                    <div class="card-header bg-warning text-dark">
                        <h6 class="mb-0">Reservation Status Distribution</h6>
                    </div>
                    <div class="card-body">
                        <div class="chart-container">
                            <canvas ref="statusChart"></canvas>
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
                spots: null,
                occupancy: null,
                status: null
            }
        }
    },
    async mounted() {
        await this.fetchChartData();
    },
    beforeUnmount() {
        // Destroy charts to prevent memory leaks
        if (this.charts.spots) this.charts.spots.destroy();
        if (this.charts.occupancy) this.charts.occupancy.destroy();
        if (this.charts.status) this.charts.status.destroy();
    },
    methods: {
        async fetchChartData() {
            this.loading = true;
            this.error = null;
            
            try {
                const response = await axios.get('/api/analytics/admin/charts', {
                    headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
                });
                
                const data = response.data;
                
                // Create charts after data is loaded
                this.$nextTick(() => {
                    this.createSpotsChart(data.spots_per_lot);
                    this.createOccupancyChart(data.occupancy_rate);
                    this.createStatusChart(data.reservation_status);
                });
                
            } catch (err) {
                console.error('Error fetching chart data:', err);
                this.error = err.response?.data?.message || 'Failed to load analytics data';
            } finally {
                this.loading = false;
            }
        },
        
        createSpotsChart(data) {
            const ctx = this.$refs.spotsChart.getContext('2d');
            this.charts.spots = new Chart(ctx, {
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
        
        createOccupancyChart(data) {
            const ctx = this.$refs.occupancyChart.getContext('2d');
            this.charts.occupancy = new Chart(ctx, {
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
                            max: 100,
                            ticks: {
                                callback: function(value) {
                                    return value + '%';
                                }
                            }
                        }
                    }
                }
            });
        },
        
        createStatusChart(data) {
            const ctx = this.$refs.statusChart.getContext('2d');
            const isMobile = window.innerWidth < 768;
            this.charts.status = new Chart(ctx, {
                type: 'pie',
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
