const { loadModule } = window['vue3-sfc-loader'];

const options = {
    moduleCache: {
        vue: Vue
    },
    async getFile(url) {
        const res = await fetch(url);
        if ( !res.ok )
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

const app = Vue.createApp({
    data() {
        return {
            user: JSON.parse(localStorage.getItem('user')) || null,
            token: localStorage.getItem('token') || null
        }
    },
    computed: {
        isAuthenticated() {
            return !!this.token;
        },
        isAdmin() {
            return this.user && this.user.role === 'admin';
        }
    },
    methods: {
        logout() {
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            this.user = null;
            this.token = null;
            this.$router.push('/login');
        }
    }
});

const routes = [
    { 
        path: '/', 
        component: () => loadModule('/static/components/Login.vue', options),
        beforeEnter: (to, from, next) => {
            if (localStorage.getItem('token')) {
                const user = JSON.parse(localStorage.getItem('user'));
                if (user.role === 'admin') next('/admin/dashboard');
                else next('/user/dashboard');
            } else {
                next();
            }
        }
    },
    { 
        path: '/login', 
        component: () => loadModule('/static/components/Login.vue', options) 
    },
    { 
        path: '/register', 
        component: () => loadModule('/static/components/Register.vue', options) 
    },
    { 
        path: '/admin/dashboard', 
        component: () => loadModule('/static/components/AdminDashboard.vue', options),
        meta: { requiresAuth: true, requiresAdmin: true }
    },
    { 
        path: '/user/dashboard', 
        component: () => loadModule('/static/components/UserDashboard.vue', options),
        meta: { requiresAuth: true }
    }
];

const router = VueRouter.createRouter({
    history: VueRouter.createWebHistory(),
    routes
});

router.beforeEach((to, from, next) => {
    const token = localStorage.getItem('token');
    const user = JSON.parse(localStorage.getItem('user') || '{}');
    
    if (to.meta.requiresAuth && !token) {
        next('/login');
    } else if (to.meta.requiresAdmin && user.role !== 'admin') {
        next('/user/dashboard');
    } else {
        next();
    }
});

app.use(router);
app.mount('#app');
