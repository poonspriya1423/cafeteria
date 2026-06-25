// No Cap Cafe Frontend Engine - Owner Dashboard

// Configure backend URL dynamically
const LOCAL_BACKEND_URL = "http://127.0.0.1:5000";
const RENDER_BACKEND_URL = "https://nocap-cafe-backend.onrender.com";

function getApiBaseUrl() {
  const hostname = window.location.hostname;
  const isLocalHost = hostname === 'localhost' || hostname === '127.0.0.1' || hostname === '';

  if (isLocalHost) {
    return LOCAL_BACKEND_URL;
  }

  return RENDER_BACKEND_URL;
}

const API_BASE_URL = getApiBaseUrl();

// Chart references
let bookingsChart = null;
let drinksChart = null;

// On Document Ready
document.addEventListener('DOMContentLoaded', () => {
  // Set default values for ML prediction date (set to today)
  const predictDate = document.getElementById('predict-date');
  if (predictDate) {
    const today = new Date().toISOString().split('T')[0];
    predictDate.value = today;
  }
  
  // Fetch stats and render dashboard
  refreshDashboard();
  
  // Refresh stats every 30 seconds for live updates
  setInterval(refreshDashboard, 30000);
});

// Refresh Dashboard Stats
async function refreshDashboard() {
  try {
    const response = await fetch(`${API_BASE_URL}/api/dashboard/stats`);
    if (!response.ok) throw new Error("Failed to load dashboard metrics");
    const stats = await response.json();
    
    // Update KPI metrics cards
    document.getElementById('stat-revenue').innerText = `Rs. ${stats.total_revenue}`;
    document.getElementById('stat-orders').innerText = stats.total_orders;
    document.getElementById('stat-bookings').innerText = stats.total_bookings;
    document.getElementById('stat-customers').innerText = stats.total_customers;
    
    // Render Tables
    renderBookingsTable(stats.recent_bookings);
    renderOrdersTable(stats.recent_orders);
    renderChatLogs(stats.chat_logs);
    
    // Render Charts
    renderBookingsChart(stats.bookings_by_day);
    renderDrinksChart(stats.popular_drinks);
    
  } catch (error) {
    console.error("Dashboard refresh error:", error);
  }
}

// -------------------------------------------------------------
// TABLE RENDERING FUNCTIONS
// -------------------------------------------------------------
function renderBookingsTable(bookings) {
  const tbody = document.getElementById('bookings-table-body');
  if (!tbody) return;
  
  if (!bookings || bookings.length === 0) {
    tbody.innerHTML = `<tr><td colspan="6" style="text-align: center; color: var(--text-muted);">No bookings available yet.</td></tr>`;
    return;
  }
  
  tbody.innerHTML = '';
  bookings.forEach(b => {
    const row = document.createElement('tr');
    row.innerHTML = `
      <td><strong>${b.customer_name}</strong></td>
      <td>${b.phone}</td>
      <td>${b.booking_date}</td>
      <td>${b.time_slot}</td>
      <td>${b.guests} Guests</td>
      <td><span class="badge badge-confirmed">${b.status}</span></td>
    `;
    tbody.appendChild(row);
  });
}

function renderOrdersTable(orders) {
  const tbody = document.getElementById('orders-table-body');
  if (!tbody) return;
  
  if (!orders || orders.length === 0) {
    tbody.innerHTML = `<tr><td colspan="5" style="text-align: center; color: var(--text-muted);">No orders placed yet.</td></tr>`;
    return;
  }
  
  tbody.innerHTML = '';
  orders.forEach(o => {
    // Format items ordered string
    const itemsText = o.items.map(item => `${item.name} (${item.quantity}x)`).join(', ');
    
    const row = document.createElement('tr');
    row.innerHTML = `
      <td><strong>${o.customer_name}</strong></td>
      <td style="max-width: 250px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="${itemsText}">${itemsText}</td>
      <td style="color: var(--neon-magenta); font-weight: bold;">Rs. ${o.total_amount}</td>
      <td>${o.created_at}</td>
      <td><span class="badge" style="background: rgba(0, 240, 255, 0.1); color: var(--neon-cyan); border: 1px solid var(--neon-cyan);">${o.status}</span></td>
    `;
    tbody.appendChild(row);
  });
}

function renderChatLogs(logs) {
  const container = document.getElementById('chatbot-logs-body');
  if (!container) return;
  
  if (!logs || logs.length === 0) return;
  
  container.innerHTML = '';
  
  logs.forEach(c => {
    const logRow = document.createElement('div');
    logRow.className = 'terminal-log-row';
    
    const senderTag = c.sender.toUpperCase();
    const senderColor = c.sender === 'user' ? 'var(--neon-cyan)' : 'var(--neon-purple)';
    const textClass = c.sender === 'user' ? 'user-text' : 'bot-text';
    
    logRow.innerHTML = `
      <span class="log-meta">[<span style="color: ${senderColor}">${senderTag}</span>] <span>Session: ${c.session_id.substr(-6)} • ${c.created_at}</span></span>
      <span class="log-message ${textClass}">${c.message}</span>
    `;
    container.appendChild(logRow);
  });
  
  // Auto scroll to bottom
  container.scrollTop = container.scrollHeight;
}

// -------------------------------------------------------------
// CHART RENDERING FUNCTIONS (Chart.js)
// -------------------------------------------------------------
function renderBookingsChart(dayData) {
  const ctx = document.getElementById('bookingsChart');
  if (!ctx) return;
  
  // If chart already initialized, update data
  if (bookingsChart) {
    bookingsChart.data.datasets[0].data = dayData;
    bookingsChart.update();
    return;
  }
  
  const labels = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
  
  bookingsChart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{
        label: 'Bookings Count',
        data: dayData,
        backgroundColor: 'rgba(0, 240, 255, 0.25)',
        borderColor: '#00f0ff',
        borderWidth: 2,
        borderRadius: 8,
        barPercentage: 0.6
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false }
      },
      scales: {
        y: {
          grid: { color: 'rgba(255, 255, 255, 0.05)' },
          ticks: { color: '#8c8ca3', stepSize: 1 }
        },
        x: {
          grid: { display: false },
          ticks: { color: '#8c8ca3' }
        }
      }
    }
  });
}

function renderDrinksChart(popularDrinks) {
  const ctx = document.getElementById('drinksChart');
  if (!ctx) return;
  
  // Extract labels and dataset values
  const labels = popularDrinks.map(d => d.name);
  const data = popularDrinks.map(d => d.sales);
  
  if (labels.length === 0) {
    // Render chart placeholder if empty
    labels.push("No Sales Yet");
    data.push(1);
  }
  
  // If chart already initialized, update data
  if (drinksChart) {
    drinksChart.data.labels = labels;
    drinksChart.data.datasets[0].data = data;
    drinksChart.update();
    return;
  }
  
  drinksChart = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: labels,
      datasets: [{
        data: data,
        backgroundColor: [
          'rgba(255, 0, 127, 0.6)',   // Neon magenta
          'rgba(0, 240, 255, 0.6)',   // Neon cyan
          'rgba(157, 0, 255, 0.6)',   // Neon purple
          'rgba(57, 255, 20, 0.6)',   // Neon green
          'rgba(255, 193, 7, 0.6)',   // Yellow
          'rgba(255, 87, 34, 0.6)',   // Orange
          'rgba(63, 81, 181, 0.6)'    // Indigo
        ],
        borderColor: 'rgba(9, 9, 14, 0.8)',
        borderWidth: 2
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'right',
          labels: { color: '#8c8ca3', font: { size: 10 } }
        }
      }
    }
  });
}

// -------------------------------------------------------------
// ML PREDICTION & RETRAINING TRIGGER FUNCTIONS
// -------------------------------------------------------------
async function fetchSeatOccupancyPrediction() {
  const dateVal = document.getElementById('predict-date').value;
  const timeVal = document.getElementById('predict-time').value;
  
  if (!dateVal || !timeVal) {
    alert("Please select a date and slot, bestie.");
    return;
  }
  
  try {
    const response = await fetch(`${API_BASE_URL}/api/predict?date=${dateVal}&time_slot=${timeVal}`);
    if (!response.ok) throw new Error("ML prediction API call failed");
    
    const result = await response.json();
    
    // Render result details
    document.getElementById('predict-percentage').innerText = `${result.predicted_occupancy_percentage}%`;
    document.getElementById('predict-seats').innerText = `Est. ${result.estimated_seats_booked} seats booked / ${result.capacity_seats} capacity`;
    document.getElementById('predict-advice').innerHTML = result.advice;
    
    // Highlight percentage color depending on risk
    const pctLabel = document.getElementById('predict-percentage');
    if (result.predicted_occupancy_percentage >= 85) {
      pctLabel.style.color = 'var(--neon-magenta)';
    } else if (result.predicted_occupancy_percentage >= 60) {
      pctLabel.style.color = 'var(--neon-purple)';
    } else {
      pctLabel.style.color = 'var(--neon-cyan)';
    }
    
    // Show container
    document.getElementById('prediction-result-box').classList.add('active');
    
  } catch (error) {
    alert(`Prediction Error: ${error.message}`);
  }
}

async function triggerManualRetraining() {
  const btn = document.getElementById('btn-manual-retrain');
  const consoleOut = document.getElementById('retrain-console-output');
  
  btn.disabled = true;
  btn.innerText = "Training Model...";
  
  consoleOut.innerHTML = `[ML ENGINE] Retraining sequence initialized.<br>[ML ENGINE] Fetching bookings logs database...`;
  
  try {
    const response = await fetch(`${API_BASE_URL}/api/retrain`, { method: 'POST' });
    const result = await response.json();
    
    if (!response.ok) throw new Error(result.error || "Retraining failed");
    
    consoleOut.innerHTML += `<br>[ML ENGINE] Merging new slots into training matrix...`;
    consoleOut.innerHTML += `<br>[ML ENGINE] Executing Random Forest regressor on ${result.total_records_used} records...`;
    consoleOut.innerHTML += `<br>[ML ENGINE] Model saved: seat_predictor.joblib.`;
    consoleOut.innerHTML += `<br><span style="color: var(--neon-green)">[ML ENGINE] SUCCESS: Model fully updated! Integrated real-time booking inputs.</span>`;
    
    // Refresh dashboard stats after retraining
    refreshDashboard();
    
  } catch (error) {
    consoleOut.innerHTML += `<br><span style="color: var(--neon-magenta)">[ML ENGINE] FAILURE: ${error.message}</span>`;
  } finally {
    btn.disabled = false;
    btn.innerText = "Train Model Now";
  }
}
