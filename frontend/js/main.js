// No Cap Cafe Frontend Engine - Client Portal

// Configure backend URL dynamically.
const RENDER_BACKEND_URL = "https://nocap-cafe-backend.onrender.com";
const LOCAL_BACKEND_URL = "http://127.0.0.1:5000";

const isLocalHost = (
  window.location.hostname === 'localhost' ||
  window.location.hostname === '127.0.0.1' ||
  window.location.hostname === ''
);

const API_BASE_URL = isLocalHost ? LOCAL_BACKEND_URL : RENDER_BACKEND_URL;

// Global States
let menuData = [];
let cart = [];
let session_id = "";

// Generate or retrieve persistent Session ID for tracking conversations
function getSessionId() {
  let sId = localStorage.getItem('nocap_chat_session');
  if (!sId) {
    sId = 'session_' + Math.random().toString(36).substr(2, 9);
    localStorage.setItem('nocap_chat_session', sId);
  }
  return sId;
}

// On Document Ready
document.addEventListener('DOMContentLoaded', () => {
  session_id = getSessionId();
  
  // Set default min date for booking to today
  const dateInput = document.getElementById('booking-date');
  if (dateInput) {
    const today = new Date().toISOString().split('T')[0];
    dateInput.min = today;
    dateInput.value = today;
  }
  
  // Fetch initial Menu
  fetchMenu();
  
  // Load Cart from sessionStorage if exists
  const savedCart = sessionStorage.getItem('nocap_cart');
  if (savedCart) {
    cart = JSON.parse(savedCart);
    updateCartUI();
  }
  
  // Attach scroll spy listener for menu link active status
  window.addEventListener('scroll', scrollSpy);
});

// Scroll Spy to highlight active section in Navbar
function scrollSpy() {
  const sections = document.querySelectorAll('section');
  const navLinks = document.querySelectorAll('nav ul li a');
  
  let current = 'home';
  
  sections.forEach(section => {
    const sectionTop = section.offsetTop;
    const sectionHeight = section.clientHeight;
    if (pageYOffset >= (sectionTop - 150)) {
      current = section.getAttribute('id');
    }
  });
  
  navLinks.forEach(link => {
    link.classList.remove('active');
    if (link.getAttribute('href') === `#${current}`) {
      link.classList.add('active');
    }
  });
}

// -------------------------------------------------------------
// MENU & CART LOGIC
// -------------------------------------------------------------
async function fetchMenu() {
  try {
    const response = await fetch(`${API_BASE_URL}/api/menu`);
    if (!response.ok) throw new Error("Failed to load menu");
    menuData = await response.json();
    renderMenu();
  } catch (error) {
    console.error("Error fetching menu:", error);
    // Hardcoded fallback data in case backend isn't running yet
    menuData = [
      {"name":"Neon Matcha Latte","price":240,"image":"https://images.unsplash.com/photo-1536256263959-770b48d82b0a?w=500&auto=format&fit=crop&q=80","vibes":["cold","sweet","earthy"]},
      {"name":"Cosmic Espresso","price":180,"image":"https://images.unsplash.com/photo-151097252790b-a638d94e2474?w=500&auto=format&fit=crop&q=80","vibes":["hot","strong","bitter-sweet"]},
      {"name":"Electric Blue Curacao","price":190,"image":"https://images.unsplash.com/photo-1551024709-8f23befc6f87?w=500&auto=format&fit=crop&q=80","vibes":["cold","sweet","tangy"]},
      {"name":"Bubblegum Boba Shake","price":260,"image":"https://images.unsplash.com/photo-1541658016709-82535e94bc69?w=500&auto=format&fit=crop&q=80","vibes":["cold","very sweet","creamy"]},
      {"name":"Charcoal Detox Latte","price":220,"image":"https://images.unsplash.com/photo-1553909489-cd47e0907980?w=500&auto=format&fit=crop&q=80","vibes":["hot","cold","healthy"]},
      {"name":"Sunset Peach Iced Tea","price":170,"image":"https://images.unsplash.com/photo-1556679343-c7306c1976bc?w=500&auto=format&fit=crop&q=80","vibes":["cold","sweet","fruity"]},
      {"name":"Hazelnut Vibe Cold Brew","price":210,"image":"https://images.unsplash.com/photo-1517701550927-30cf4ba1dba5?w=500&auto=format&fit=crop&q=80","vibes":["cold","bold","nutty"]},
      {"name":"Vanilla Bean Frappé","price":230,"image":"https://images.unsplash.com/photo-1572442388796-11668a67e53d?w=500&auto=format&fit=crop&q=80","vibes":["cold","sweet","creamy"]},
      {"name":"Rose Pistachio Cooler","price":240,"image":"https://images.unsplash.com/photo-1499638673689-79a0b5115d87?w=500&auto=format&fit=crop&q=80","vibes":["cold","floral","refreshing"]},
      {"name":"Cinnamon Maple Latte","price":220,"image":"https://images.unsplash.com/photo-1461023058943-07fcbe16d735?w=500&auto=format&fit=crop&q=80","vibes":["hot","sweet","cozy"]},
      {"name":"Iced Americano","price":170,"image":"https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=500&auto=format&fit=crop&q=80","vibes":["cold","strong","coffee"]},
      {"name":"Strawberry Cloud Smoothie","price":250,"image":"https://images.unsplash.com/photo-1574177919140-bf1e17bee7c3?w=500&auto=format&fit=crop&q=80","vibes":["cold","sweet","fruit"]},
      {"name":"Tropical Mango Mojito","price":210,"image":"https://images.unsplash.com/photo-1546173159-315724a31696?w=500&auto=format&fit=crop&q=80","vibes":["cold","tropical","refreshing"]},
      {"name":"Caramel Crunch Latte","price":230,"image":"https://images.unsplash.com/photo-1499638673689-79a0b5115d87?w=500&auto=format&fit=crop&q=80","vibes":["hot","sweet","caramel"]},
      {"name":"Lavender Honey Tea","price":190,"image":"https://images.unsplash.com/photo-1470337458703-46ad1756a187?w=500&auto=format&fit=crop&q=80","vibes":["hot","floral","calm"]},
      {"name":"Truffle Mushroom Flatbread","price":320,"image":"https://images.unsplash.com/photo-1548365328-8c6f1f2d1a3a?w=500&auto=format&fit=crop&q=80","vibes":["savory","warm","flatbread"]},
      {"name":"Classic Chicken Croissant","price":280,"image":"https://images.unsplash.com/photo-1623334044303-241021148842?w=500&auto=format&fit=crop&q=80","vibes":["savory","crispy","chicken"]},
      {"name":"Garden Veggie Sandwich","price":260,"image":"https://images.unsplash.com/photo-1528735602780-2552fd46c7af?w=500&auto=format&fit=crop&q=80","vibes":["fresh","healthy","sandwich"]},
      {"name":"Creamy Tomato Pasta","price":300,"image":"https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9?w=500&auto=format&fit=crop&q=80","vibes":["comfort","pasta","creamy"]},
      {"name":"Loaded Nachos","price":290,"image":"https://images.unsplash.com/photo-1513456852971-30c0b8199d4d?w=500&auto=format&fit=crop&q=80","vibes":["crunchy","cheesy","nachos"]},
      {"name":"Spinach & Cheese Puff","price":220,"image":"https://images.unsplash.com/photo-1517433670267-08bbd4be890f?w=500&auto=format&fit=crop&q=80","vibes":["warm","cheesy","puff"]},
      {"name":"Chocolate Lava Cookie","price":180,"image":"https://images.unsplash.com/photo-1499638673689-79a0b5115d87?w=500&auto=format&fit=crop&q=80","vibes":["sweet","cookie","chocolate"]},
      {"name":"Mini Cheesecake Slice","price":210,"image":"https://images.unsplash.com/photo-1533134242443-d4fd215305ad?w=500&auto=format&fit=crop&q=80","vibes":["sweet","cheesecake","dessert"]},
      {"name":"Avocado Toast","price":240,"image":"https://images.unsplash.com/photo-1529042410759-befb1204b468?w=500&auto=format&fit=crop&q=80","vibes":["healthy","toast","avocado"]},
      {"name":"Parmesan Garlic Bread","price":200,"image":"https://images.unsplash.com/photo-1549931319-a545dcf3bc73?w=500&auto=format&fit=crop&q=80","vibes":["warm","garlic","bread"]}
    ];
    renderMenu();
  }
}

// Get CSS gradients for GenZ style cards without heavy images
function getDrinkGradient(drinkName) {
  const name = drinkName.toLowerCase();
  if (name.includes('matcha')) return 'linear-gradient(135deg, #1f4e37, #0b1a13)';
  if (name.includes('espresso')) return 'linear-gradient(135deg, #3d2314, #120905)';
  if (name.includes('curacao') || name.includes('blue')) return 'linear-gradient(135deg, #0d385c, #030f1b)';
  if (name.includes('boba') || name.includes('bubblegum')) return 'linear-gradient(135deg, #5c2045, #1e0915)';
  if (name.includes('charcoal')) return 'linear-gradient(135deg, #2c2d30, #0a0a0b)';
  if (name.includes('peach') || name.includes('tea') || name.includes('lavender') || name.includes('honey')) return 'linear-gradient(135deg, #6b3e18, #221204)';
  if (name.includes('cold brew') || name.includes('hazelnut') || name.includes('americano')) return 'linear-gradient(135deg, #443026, #160f0b)';
  if (name.includes('sandwich') || name.includes('toast') || name.includes('pasta') || name.includes('flatbread')) return 'linear-gradient(135deg, #8b5e3c, #4a2b16)';
  if (name.includes('nachos') || name.includes('puff') || name.includes('bread')) return 'linear-gradient(135deg, #c88b3b, #7a4b1d)';
  if (name.includes('cookie') || name.includes('cheesecake') || name.includes('dessert')) return 'linear-gradient(135deg, #8f4c8b, #4d2157)';
  return 'linear-gradient(135deg, #1d1b33, #0f0c1b)';
}

function getDrinkEmoji(drinkName) {
  const name = drinkName.toLowerCase();
  if (name.includes('matcha')) return '🍵';
  if (name.includes('espresso')) return '☕';
  if (name.includes('curacao')) return '🍹';
  if (name.includes('boba')) return '🧋';
  if (name.includes('charcoal')) return '🖤';
  if (name.includes('iced tea') || name.includes('peach') || name.includes('lavender') || name.includes('honey')) return '🍑';
  if (name.includes('cold brew')) return '🧊';
  if (name.includes('sandwich') || name.includes('toast')) return '🥪';
  if (name.includes('pasta') || name.includes('flatbread')) return '🍝';
  if (name.includes('nachos')) return '🫔';
  if (name.includes('cookie') || name.includes('cheesecake')) return '🍪';
  if (name.includes('bread')) return '🥖';
  return '🥤';
}

function renderMenu() {
  const container = document.getElementById('menu-container');
  if (!container) return;
  
  container.innerHTML = '';
  
  menuData.forEach(drink => {
    const card = document.createElement('div');
    card.className = 'menu-card';
    
    const gradient = getDrinkGradient(drink.name);
    const emoji = getDrinkEmoji(drink.name);
    
    const imgHtml = drink.image 
      ? `<img src="${drink.image}" alt="${drink.name}" style="width: 100%; height: 100%; object-fit: cover;">`
      : `<div style="font-size: 5rem;">${emoji}</div>`;
    
    card.innerHTML = `
      <div>
        <div class="menu-card-img" style="background: ${gradient}; display: flex; align-items: center; justify-content: center; text-shadow: 0 0 20px rgba(255,255,255,0.2);">
          ${imgHtml}
        </div>
        <span class="menu-card-tag">${drink.vibes ? drink.vibes.join(' • ') : 'Vibe Approved'}</span>
        <h3>${drink.name}</h3>
        <p>Aesthetic premium beverage crafted for maximum vibes and taste satisfaction. No cap.</p>
      </div>
      <div class="menu-card-footer">
        <span class="menu-price">Rs. ${drink.price}</span>
        <button class="btn-add-cart" onclick="addToCart('${drink.name}', ${drink.price})">+ Add</button>
      </div>
    `;
    container.appendChild(card);
  });
}


function addToCart(name, price) {
  const existing = cart.find(item => item.name === name);
  if (existing) {
    existing.quantity += 1;
  } else {
    cart.push({ name, price, quantity: 1 });
  }
  
  updateCartUI();
  
  // Pulse cart icon in header on add
  const cartBtn = document.querySelector('.cart-icon-btn');
  if (cartBtn) {
    cartBtn.style.transform = 'scale(1.2)';
    setTimeout(() => cartBtn.style.transform = 'scale(1)', 200);
  }
}

function updateCartQty(name, delta) {
  const item = cart.find(i => i.name === name);
  if (!item) return;
  
  item.quantity += delta;
  if (item.quantity <= 0) {
    cart = cart.filter(i => i.name !== name);
  }
  
  updateCartUI();
}

function updateCartUI() {
  // Save to session storage
  sessionStorage.setItem('nocap_cart', JSON.stringify(cart));
  
  // Update badge count
  const count = cart.reduce((sum, item) => sum + item.quantity, 0);
  const badge = document.getElementById('cart-count');
  if (badge) badge.innerText = count;
  
  // Render list in modal
  const container = document.getElementById('cart-items-container');
  if (!container) return;
  
  const emptyMsg = document.getElementById('cart-empty-msg');
  const checkoutBtn = document.getElementById('btn-checkout');
  const checkoutForm = document.getElementById('cart-checkout-form');
  const totalContainer = document.getElementById('cart-total-container');
  const totalVal = document.getElementById('cart-total-amount');
  
  if (cart.length === 0) {
    container.innerHTML = '';
    emptyMsg.style.display = 'block';
    checkoutBtn.style.display = 'none';
    checkoutForm.style.display = 'none';
    totalContainer.style.display = 'none';
  } else {
    emptyMsg.style.display = 'none';
    checkoutBtn.style.display = 'block';
    checkoutForm.style.display = 'block';
    totalContainer.style.display = 'flex';
    
    container.innerHTML = '';
    let total = 0;
    
    cart.forEach(item => {
      total += item.price * item.quantity;
      const row = document.createElement('div');
      row.className = 'cart-item';
      row.innerHTML = `
        <div>
          <div class="cart-item-name">${item.name}</div>
          <div style="font-size: 0.8rem; color: var(--text-muted);">Rs. ${item.price} each</div>
        </div>
        <div class="cart-item-controls">
          <button class="qty-btn" onclick="updateCartQty('${item.name}', -1)">-</button>
          <span class="cart-item-qty">${item.quantity}</span>
          <button class="qty-btn" onclick="updateCartQty('${item.name}', 1)">+</button>
        </div>
      `;
      container.appendChild(row);
    });
    
    totalVal.innerText = `Rs. ${total}`;
  }
}

function toggleCartModal() {
  const modal = document.getElementById('cart-modal');
  if (!modal) return;
  
  // Hide Instagram share card when reopening cart
  document.getElementById('share-card-container').style.display = 'none';
  modal.classList.toggle('active');
}

async function proceedToCheckout() {
  const name = document.getElementById('order-name').value.trim();
  const email = document.getElementById('order-email').value.trim();
  const phone = document.getElementById('order-phone').value.trim();
  
  if (!name || !email || !phone) {
    alert("Please fill in checkout details, bestie! 🥺");
    return;
  }
  
  const total = cart.reduce((sum, item) => sum + (item.price * item.quantity), 0);
  
  const orderData = {
    name,
    email,
    phone,
    items: cart,
    total_amount: total
  };
  
  const checkoutBtn = document.getElementById('btn-checkout');
  checkoutBtn.innerText = "Ordering...";
  checkoutBtn.disabled = true;
  
  try {
    const response = await fetch(`${API_BASE_URL}/api/order`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(orderData)
    });
    
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Order failed");
    
    // Success: Clear Cart
    alert(result.message);
    
    // Prepare Instagram caption text
    prepareInstagramShare(cart);
    
    cart = [];
    updateCartUI();
    
    // Hide details and show Instagram Share panel inside modal
    document.getElementById('cart-items-container').innerHTML = '';
    document.getElementById('cart-checkout-form').style.display = 'none';
    document.getElementById('cart-total-container').style.display = 'none';
    checkoutBtn.style.display = 'none';
    
    document.getElementById('share-card-container').style.display = 'block';
    
  } catch (error) {
    alert(`Order Error: ${error.message}`);
  } finally {
    checkoutBtn.innerText = "Checkout";
    checkoutBtn.disabled = false;
  }
}

// -------------------------------------------------------------
// INSTAGRAM SHARING LOGIC
// -------------------------------------------------------------
function prepareInstagramShare(itemsOrdered) {
  const drinkNames = itemsOrdered.map(i => `${getDrinkEmoji(i.name)} ${i.name}`).join(' & ');
  const caption = `Vibes checked and secured! Just got myself some ${drinkNames} at @nocap.cafe Gurugram. Aesthetic hits different, no cap! ⚡🥤 #NoCapCafe #VibeCheck`;
  document.getElementById('share-drink-text').innerText = `"${caption}"`;
}

function copyInstagramCaption() {
  const captionText = document.getElementById('share-drink-text').innerText.slice(1, -1);
  
  navigator.clipboard.writeText(captionText).then(() => {
    alert("Caption copied! 📋 Go share on Instagram Stories, bestie! 📸");
    window.open('https://instagram.com', '_blank');
    toggleCartModal();
  }).catch(err => {
    console.error("Could not copy caption: ", err);
    alert("Copy this caption: " + captionText);
  });
}

// -------------------------------------------------------------
// SLOT BOOKING LOGIC
// -------------------------------------------------------------
async function handleBookingSubmit(event) {
  event.preventDefault();
  
  const name = document.getElementById('booking-name').value.trim();
  const email = document.getElementById('booking-email').value.trim();
  const phone = document.getElementById('booking-phone').value.trim();
  const guests = document.getElementById('booking-guests').value;
  const booking_date = document.getElementById('booking-date').value;
  const time_slot = document.getElementById('booking-time').value;
  
  const submitBtn = event.target.querySelector('button[type="submit"]');
  submitBtn.innerText = "Securing Slot...";
  submitBtn.disabled = true;
  
  try {
    const response = await fetch(`${API_BASE_URL}/api/book`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, email, phone, guests, booking_date, time_slot })
    });
    
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Booking failed");
    
    alert(result.message);
    document.getElementById('booking-form').reset();
  } catch (error) {
    alert(`Booking Error: ${error.message}`);
  } finally {
    submitBtn.innerText = "Confirm Booking";
    submitBtn.disabled = false;
  }
}

// -------------------------------------------------------------
// CHATBOT LOGIC
// -------------------------------------------------------------
function toggleChatbotPanel() {
  const panel = document.getElementById('chatbot-panel');
  if (panel) panel.classList.toggle('active');
}

function handleChatEnter(event) {
  if (event.key === 'Enter') {
    sendChatMessage();
  }
}

async function sendChatMessage() {
  const input = document.getElementById('chatbot-input');
  const message = input.value.trim();
  if (!message) return;
  
  // Clear Input
  input.value = '';
  
  // Append User message
  appendChatBubble(message, 'user');
  
  // Append loading status
  const loadingId = appendChatBubble("VibeBrew is thinking... 💭", 'bot temp-loading');
  
  try {
    const response = await fetch(`${API_BASE_URL}/api/chatbot`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, session_id })
    });
    
    const result = await response.json();
    
    // Remove loading bubble
    const loadingBubble = document.getElementById(loadingId);
    if (loadingBubble) loadingBubble.remove();
    
    if (!response.ok) throw new Error(result.error || "Chat failed");
    
    // Append Bot message
    appendChatBubble(result.reply, 'bot', result.suggested_drinks);
    
  } catch (error) {
    const loadingBubble = document.getElementById(loadingId);
    if (loadingBubble) loadingBubble.remove();
    appendChatBubble("The cafe assistant is taking a moment, but I’m still here to help. Try again in a sec! ☕", 'bot');
  }
}

function appendChatBubble(text, sender, suggestions = null) {
  const container = document.getElementById('chatbot-messages-box');
  if (!container) return;
  
  const id = 'bubble_' + Math.random().toString(36).substr(2, 9);
  const bubble = document.createElement('div');
  bubble.id = id;
  bubble.className = `chat-bubble ${sender}`;
  
  // Convert markdown bold/italics
  let formattedText = text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/\n/g, '<br>');
    
  bubble.innerHTML = formattedText;
  
  // Add interactive suggestions if provided
  if (suggestions && suggestions.length > 0) {
    const sugDiv = document.createElement('div');
    sugDiv.className = 'chat-suggestions-container';
    
    suggestions.forEach(drink => {
      const pill = document.createElement('button');
      pill.className = 'drink-suggestion-pill';
      pill.innerHTML = `${getDrinkEmoji(drink.name)} Add ${drink.name} (+Rs.${drink.price})`;
      pill.onclick = () => {
        addToCart(drink.name, drink.price);
        // Pop open the cart modal to show addition
        toggleCartModal();
      };
      sugDiv.appendChild(pill);
    });
    bubble.appendChild(sugDiv);
  }
  
  container.appendChild(bubble);
  
  // Auto Scroll
  container.scrollTop = container.scrollHeight;
  return id;
}
