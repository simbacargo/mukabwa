import axios from 'axios';
import * as SecureStore from 'expo-secure-store';

const BASE_URL = 'http://192.168.1.191:8081/api/v1';

export const api = axios.create({
  baseURL: BASE_URL,
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
});

// Attach Bearer token to every request
api.interceptors.request.use(async (config) => {
  const token = await SecureStore.getItemAsync('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Refresh access token on 401
api.interceptors.response.use(
  (res) => res,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true;
      try {
        const refresh = await SecureStore.getItemAsync('refresh_token');
        const { data } = await axios.post(`${BASE_URL}/auth/refresh/`, { refresh });
        await SecureStore.setItemAsync('access_token', data.access);
        original.headers.Authorization = `Bearer ${data.access}`;
        return api(original);
      } catch {
        await SecureStore.deleteItemAsync('access_token');
        await SecureStore.deleteItemAsync('refresh_token');
      }
    }
    return Promise.reject(error);
  }
);

// ---------------------------------------------------------------------------
// Auth
// ---------------------------------------------------------------------------
export const login = (username: string, password: string) =>
  api.post('/auth/login/', { username, password });

export const getMe = () => api.get('/me/');

// ---------------------------------------------------------------------------
// Dashboard
// ---------------------------------------------------------------------------
export const getDashboardStats = () => api.get('/dashboard/');

// ---------------------------------------------------------------------------
// Livestock
// ---------------------------------------------------------------------------
export const getAnimals = (params?: Record<string, string>) =>
  api.get('/livestock/animals/', { params });

export const getAnimal = (id: number) =>
  api.get(`/livestock/animals/${id}/`);

export const createAnimal = (data: Record<string, unknown>) =>
  api.post('/livestock/animals/', data);

export const updateAnimal = (id: number, data: Record<string, unknown>) =>
  api.patch(`/livestock/animals/${id}/`, data);

export const getEarTagAlerts = () =>
  api.get('/livestock/animals/ear_tag_alerts/');

export const getLactatingCows = () =>
  api.get('/livestock/animals/lactating/');

export const createLifecycleEvent = (data: Record<string, unknown>) =>
  api.post('/livestock/lifecycle-events/', data);

export const createVaccination = (data: Record<string, unknown>) =>
  api.post('/livestock/vaccinations/', data);

export const createMedication = (data: Record<string, unknown>) =>
  api.post('/livestock/medications/', data);

// ---------------------------------------------------------------------------
// Production
// ---------------------------------------------------------------------------
export const getMilkRecords = (params?: Record<string, string>) =>
  api.get('/production/milk/', { params });

export const getMilkDailySummary = (date: string) =>
  api.get(`/production/milk/daily_summary/?date=${date}`);

export const createMilkRecord = (data: Record<string, unknown>) =>
  api.post('/production/milk/', data);

export const getEggRecords = (params?: Record<string, string>) =>
  api.get('/production/eggs/', { params });

export const createEggRecord = (data: Record<string, unknown>) =>
  api.post('/production/eggs/', data);

// ---------------------------------------------------------------------------
// Feed
// ---------------------------------------------------------------------------
export const getFeedStocks = () => api.get('/feed/stocks/');
export const getLowStock = () => api.get('/feed/stocks/low_stock/');
export const createFeedConsumption = (data: Record<string, unknown>) =>
  api.post('/feed/consumption/', data);
export const createFeedPurchase = (data: Record<string, unknown>) =>
  api.post('/feed/purchases/', data);

// ---------------------------------------------------------------------------
// Staff
// ---------------------------------------------------------------------------
export const getStaffMembers = (params?: Record<string, string>) =>
  api.get('/staff/members/', { params });

export const getStaffMember = (id: number) =>
  api.get(`/staff/members/${id}/`);

export const getSalaryPayments = (params?: Record<string, string>) =>
  api.get('/staff/salary-payments/', { params });

export const createSalaryPayment = (data: Record<string, unknown>) =>
  api.post('/staff/salary-payments/', data);

// ---------------------------------------------------------------------------
// Sales
// ---------------------------------------------------------------------------
export const getSales = (params?: Record<string, string>) =>
  api.get('/sales/sales/', { params });

export const getSale = (id: number) =>
  api.get(`/sales/sales/${id}/`);

export const createSale = (data: Record<string, unknown>) =>
  api.post('/sales/sales/', data);

export const createSaleItem = (data: Record<string, unknown>) =>
  api.post('/sales/items/', data);

// ---------------------------------------------------------------------------
// Expenses
// ---------------------------------------------------------------------------
export const getExpenses = (params?: Record<string, string>) =>
  api.get('/expenses/expenses/', { params });

export const createExpense = (data: Record<string, unknown>) =>
  api.post('/expenses/expenses/', data);

// ---------------------------------------------------------------------------
// Vegetables
// ---------------------------------------------------------------------------
export const getCrops = (params?: Record<string, string>) =>
  api.get('/vegetables/crops/', { params });

export const getCrop = (id: number) =>
  api.get(`/vegetables/crops/${id}/`);

// ---------------------------------------------------------------------------
// Veterinary
// ---------------------------------------------------------------------------
export const getVetVisits = (params?: Record<string, string>) =>
  api.get('/veterinary/visits/', { params });

export const getVetVisit = (id: number) =>
  api.get(`/veterinary/visits/${id}/`);

export const getFollowUpsDue = () =>
  api.get('/veterinary/visits/follow_ups_due/');

export const createVetVisit = (data: Record<string, unknown>) =>
  api.post('/veterinary/visits/', data);
