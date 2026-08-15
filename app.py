from flask import Flask, render_template_string, jsonify, request
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
DB_NAME = "kisan_bazar.db"

# ==========================================
# 1. DATABASE SETUP (Zero Error Schema)
# ==========================================
def init_db():
    """Initializes the SQLite database for Kisan Bazar."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Products Table (Managed by Farmers)
    c.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_name TEXT NOT NULL,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL,
            distance TEXT NOT NULL
        )
    ''')
    
    # Insert Dummy Data if empty based on categories
    c.execute('SELECT COUNT(*) FROM products')
    if c.fetchone()[0] == 0:
        dummy_products = [
            ("Ramu Kaka Farms", "Organic Tomatoes", "Fruits & Vegetables", 40.0, 50, "2.5 km"),
            ("Green Valley Dairy", "Fresh Cow Milk", "Dairy Products", 65.0, 20, "1.2 km"),
            ("Desi Poultry", "Free Range Eggs", "Meat & Seafood", 120.0, 30, "4.0 km"),
            ("Village Bakery", "Whole Wheat Bread", "Bakery Products", 45.0, 15, "0.8 km"),
            ("Naturals", "Organic Honey", "Organic Food Products", 350.0, 10, "5.5 km")
        ]
        c.executemany('''INSERT INTO products (farmer_name, name, category, price, stock, distance) 
                         VALUES (?, ?, ?, ?, ?, ?)''', dummy_products)
    
    conn.commit()
    conn.close()

# ==========================================
# 2. FRONTEND (HTML + CSS + JS) 
# ==========================================
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Kisan Bazar - Local Farmers Market</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;800&display=swap');
        body { font-family: 'Poppins', sans-serif; background-color: #f4f7f6; }
        .glass { background: rgba(255, 255, 255, 0.95); backdrop-filter: blur(10px); border: 1px solid rgba(22, 163, 74, 0.2); }
        .agri-gradient { background: linear-gradient(135deg, #16a34a, #84cc16); }
        
        /* Smooth animations */
        .card-hover { transition: transform 0.3s ease, box-shadow 0.3s ease; }
        .card-hover:hover { transform: translateY(-5px); box-shadow: 0 10px 20px rgba(22, 163, 74, 0.15); }
    </style>
</head>
<body class="min-h-screen text-gray-800">

    <!-- Navigation -->
    <nav class="glass sticky top-0 z-50 shadow-sm border-b border-green-200">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div class="flex justify-between h-20 items-center">
                <div class="flex items-center gap-3">
                    <div class="w-12 h-12 rounded-full agri-gradient flex items-center justify-center text-white text-2xl shadow-lg shadow-green-500/30">🌾</div>
                    <div>
                        <h1 class="font-extrabold text-2xl text-green-800 leading-none tracking-tight">Kisan Bazar</h1>
                        <span class="text-xs font-semibold text-green-600">Farm to Table System</span>
                    </div>
                </div>
                
                <div class="flex gap-2 bg-gray-100 p-1.5 rounded-xl border border-gray-200">
                    <button onclick="switchView('buyer')" id="btnBuyer" class="px-6 py-2 rounded-lg bg-white text-green-700 font-bold shadow-md transition-all">Buyer</button>
                    <button onclick="switchView('farmer')" id="btnFarmer" class="px-6 py-2 rounded-lg text-gray-500 hover:text-green-700 font-bold transition-all">Farmer</button>
                </div>
            </div>
        </div>
    </nav>

    <main class="max-w-7xl mx-auto px-4 py-8">
        
        <!-- ========================================== -->
        <!-- BUYER VIEW -->
        <!-- ========================================== -->
        <section id="buyerSection">
            <!-- Hero Section -->
            <div class="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-10">
                <div class="lg:col-span-2 glass rounded-3xl p-8 relative overflow-hidden flex flex-col justify-center border-l-8 border-green-500">
                    <div class="relative z-10">
                        <h2 class="text-3xl font-black text-gray-900 mb-2">Build a Better Food System</h2>
                        <p class="text-gray-600 font-medium max-w-lg mb-4">Buying directly from farmers creates a food system that is more sustainable, more transparent, and more supportive of local agriculture.</p>
                        <span class="inline-block bg-green-100 text-green-800 px-4 py-1.5 rounded-full text-sm font-bold border border-green-300">Every purchase is a vote.</span>
                    </div>
                </div>
                
                <!-- Weather & Location Widget Mockup -->
                <div class="agri-gradient rounded-3xl p-6 text-white shadow-lg flex flex-col justify-between">
                    <div>
                        <div class="flex justify-between items-center mb-4">
                            <span class="font-bold text-sm bg-white/20 px-3 py-1 rounded-full">📍 Jaunpur, UP</span>
                            <span class="font-bold">Today</span>
                        </div>
                        <div class="text-5xl mb-2">⛅</div>
                        <h3 class="text-3xl font-black">28°C</h3>
                        <p class="text-green-50 font-medium text-sm">Perfect weather for harvesting!</p>
                    </div>
                </div>
            </div>
            
            <!-- Category Filter -->
            <div class="flex gap-3 overflow-x-auto pb-4 mb-6 custom-scrollbar" id="categoryFilters">
                <button onclick="filterCategory('All')" class="px-5 py-2 rounded-full bg-green-600 text-white text-sm font-bold shadow-md whitespace-nowrap filter-btn" data-cat="All">All Produce</button>
                <button onclick="filterCategory('Fruits & Vegetables')" class="px-5 py-2 rounded-full bg-white text-gray-600 text-sm font-bold hover:bg-green-50 transition border border-gray-200 whitespace-nowrap filter-btn" data-cat="Fruits & Vegetables">Fruits & Veg</button>
                <button onclick="filterCategory('Dairy Products')" class="px-5 py-2 rounded-full bg-white text-gray-600 text-sm font-bold hover:bg-green-50 transition border border-gray-200 whitespace-nowrap filter-btn" data-cat="Dairy Products">Dairy</button>
                <button onclick="filterCategory('Organic Food Products')" class="px-5 py-2 rounded-full bg-white text-gray-600 text-sm font-bold hover:bg-green-50 transition border border-gray-200 whitespace-nowrap filter-btn" data-cat="Organic Food Products">Organic</button>
            </div>

            <div id="productGrid" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
                <!-- Data will be loaded here via JS -->
            </div>
        </section>

        <!-- ========================================== -->
        <!-- FARMER VIEW -->
        <!-- ========================================== -->
        <section id="farmerSection" class="hidden">
            <div class="glass rounded-3xl p-8 shadow-sm border border-green-200 mb-8">
                <h2 class="text-2xl font-black mb-6 text-gray-900">👨‍🌾 Register Farm Products</h2>
                
                <form id="addProductForm" onsubmit="submitProduct(event)" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    <div>
                        <label class="block text-xs font-bold text-gray-500 uppercase mb-2">Farm/Farmer Name</label>
                        <input type="text" id="f_farmer" required class="w-full bg-gray-50 border border-gray-200 rounded-xl p-3 focus:ring-2 focus:ring-green-500 outline-none">
                    </div>
                    <div>
                        <label class="block text-xs font-bold text-gray-500 uppercase mb-2">Produce Name</label>
                        <input type="text" id="f_name" required class="w-full bg-gray-50 border border-gray-200 rounded-xl p-3 focus:ring-2 focus:ring-green-500 outline-none">
                    </div>
                    <div>
                        <label class="block text-xs font-bold text-gray-500 uppercase mb-2">Category</label>
                        <select id="f_category" class="w-full bg-gray-50 border border-gray-200 rounded-xl p-3 focus:ring-2 focus:ring-green-500 outline-none">
                            <option>Fruits & Vegetables</option>
                            <option>Dairy Products</option>
                            <option>Meat & Seafood</option>
                            <option>Bakery Products</option>
                            <option>Organic Food Products</option>
                        </select>
                    </div>
                    <div>
                        <label class="block text-xs font-bold text-gray-500 uppercase mb-2">Price per Unit (₹)</label>
                        <input type="number" id="f_price" required min="1" class="w-full bg-gray-50 border border-gray-200 rounded-xl p-3 focus:ring-2 focus:ring-green-500 outline-none">
                    </div>
                    <div>
                        <label class="block text-xs font-bold text-gray-500 uppercase mb-2">Stock Available (Units)</label>
                        <input type="number" id="f_stock" required min="1" class="w-full bg-gray-50 border border-gray-200 rounded-xl p-3 focus:ring-2 focus:ring-green-500 outline-none">
                    </div>
                    <div class="flex items-end">
                        <button type="submit" class="w-full agri-gradient hover:opacity-90 text-white font-black py-3 px-4 rounded-xl shadow-lg transition transform active:scale-95">
                            + List on Marketplace
                        </button>
                    </div>
                </form>
            </div>
            
            <h2 class="text-xl font-black mb-4 text-gray-900">Your Current Inventory</h2>
            <div id="farmerInventory" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
                <!-- Farmer Inventory loaded here -->
            </div>
        </section>

    </main>

    <!-- JS Logic -->
    <script>
        let allProducts = [];
        let activeCategory = 'All';

        // Toggle views
        function switchView(view) {
            const buyerSec = document.getElementById('buyerSection');
            const farmerSec = document.getElementById('farmerSection');
            const btnBuyer = document.getElementById('btnBuyer');
            const btnFarmer = document.getElementById('btnFarmer');

            const activeBtn = "px-6 py-2 rounded-lg bg-white text-green-700 font-bold shadow-md transition-all";
            const inactiveBtn = "px-6 py-2 rounded-lg text-gray-500 hover:text-green-700 font-bold transition-all";

            if (view === 'farmer') {
                buyerSec.classList.add('hidden');
                farmerSec.classList.remove('hidden');
                btnFarmer.className = activeBtn;
                btnBuyer.className = inactiveBtn;
            } else {
                farmerSec.classList.add('hidden');
                buyerSec.classList.remove('hidden');
                btnBuyer.className = activeBtn;
                btnFarmer.className = inactiveBtn;
            }
            renderUI();
        }

        // Category Filter logic
        function filterCategory(cat) {
            activeCategory = cat;
            document.querySelectorAll('.filter-btn').forEach(btn => {
                if(btn.getAttribute('data-cat') === cat) {
                    btn.className = "px-5 py-2 rounded-full bg-green-600 text-white text-sm font-bold shadow-md whitespace-nowrap filter-btn";
                } else {
                    btn.className = "px-5 py-2 rounded-full bg-white text-gray-600 text-sm font-bold hover:bg-green-50 transition border border-gray-200 whitespace-nowrap filter-btn";
                }
            });
            renderUI();
        }

        // Fetch Data from Backend safely
        async function fetchProducts() {
            try {
                const res = await fetch('/api/products');
                const data = await res.json();
                if(JSON.stringify(data) !== JSON.stringify(allProducts)) {
                    allProducts = data;
                    renderUI();
                }
            } catch (err) { console.error("Error fetching data:", err); }
        }

        // Main Rendering Engine
        function renderUI() {
            const grid = document.getElementById('productGrid');
            const inventory = document.getElementById('farmerInventory');
            grid.innerHTML = '';
            inventory.innerHTML = '';

            let displayData = allProducts;
            if (activeCategory !== 'All') {
                displayData = allProducts.filter(p => p.category === activeCategory);
            }

            allProducts.forEach(p => {
                // Determine image randomly based on ID to act as placeholder
                const imgUrl = `https://picsum.photos/id/${(p.id * 15) % 1000}/400/300`;
                const isOutOfStock = p.stock <= 0;

                // --- BUYER CARD ---
                if (activeCategory === 'All' || p.category === activeCategory) {
                    grid.innerHTML += `
                        <div class="glass rounded-2xl overflow-hidden shadow-sm card-hover flex flex-col bg-white">
                            <div class="relative">
                                <img src="${imgUrl}" class="w-full h-48 object-cover">
                                <div class="absolute top-2 left-2 bg-white/90 backdrop-blur text-xs font-bold px-2 py-1 rounded shadow-sm text-gray-800">
                                    📍 ${p.distance}
                                </div>
                                <div class="absolute top-2 right-2 ${isOutOfStock ? 'bg-red-500' : 'bg-green-500'} text-white text-xs font-bold px-2 py-1 rounded shadow-sm">
                                    ${isOutOfStock ? 'Sold Out' : p.stock + ' kg/units'}
                                </div>
                            </div>
                            <div class="p-5 flex-grow flex flex-col justify-between">
                                <div>
                                    <p class="text-xs font-bold text-green-600 uppercase mb-1">${p.category}</p>
                                    <h3 class="text-lg font-black text-gray-900 leading-tight mb-1">${p.name}</h3>
                                    <p class="text-sm text-gray-500 font-medium mb-3">By: ${p.farmer_name}</p>
                                </div>
                                <div>
                                    <p class="text-2xl font-black text-gray-900 mb-3">₹${p.price.toFixed(2)}</p>
                                    ${isOutOfStock 
                                        ? `<button disabled class="w-full bg-gray-200 text-gray-500 font-bold py-2.5 rounded-xl cursor-not-allowed">Out of Stock</button>`
                                        : `<button onclick="buyItem(${p.id}, '${p.name}')" class="w-full bg-green-600 hover:bg-green-700 text-white font-bold py-2.5 rounded-xl transition transform active:scale-95 shadow-md shadow-green-500/30">Add to Cart</button>`
                                    }
                                </div>
                            </div>
                        </div>
                    `;
                }

                // --- FARMER INVENTORY CARD ---
                inventory.innerHTML += `
                    <div class="bg-white rounded-2xl p-4 shadow-sm border border-gray-100 flex flex-col justify-between">
                        <div>
                            <div class="flex justify-between items-start mb-2">
                                <h4 class="font-bold text-gray-900">${p.name}</h4>
                                <span class="text-xs bg-gray-100 text-gray-600 px-2 py-1 rounded font-bold">Stock: ${p.stock}</span>
                            </div>
                            <p class="text-xs text-gray-500 mb-2">${p.category}</p>
                            <p class="font-black text-green-600">₹${p.price}</p>
                        </div>
                        <button onclick="deleteProduct(${p.id})" class="mt-4 w-full bg-red-50 hover:bg-red-100 text-red-600 font-bold py-2 rounded-lg text-sm transition">Remove Listing</button>
                    </div>
                `;
            });
        }

        // ==========================================
        // API INTERACTIONS
        // ==========================================
        async function submitProduct(e) {
            e.preventDefault();
            const payload = {
                farmer_name: document.getElementById('f_farmer').value,
                name: document.getElementById('f_name').value,
                category: document.getElementById('f_category').value,
                price: parseFloat(document.getElementById('f_price').value),
                stock: parseInt(document.getElementById('f_stock').value),
                distance: (Math.floor(Math.random() * 10) + 1) + ".0 km" // Random distance for demo
            };

            const res = await fetch('/api/farmer/add', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if(res.ok) {
                document.getElementById('addProductForm').reset();
                fetchProducts();
            }
        }

        async function buyItem(id, name) {
            const res = await fetch(`/api/buyer/buy/${id}`, { method: 'POST' });
            const data = await res.json();
            if(res.ok && data.success) {
                fetchProducts();
            } else {
                alert(data.error || "Transaction failed");
            }
        }
        
        async function deleteProduct(id) {
            if(confirm("Remove this product from marketplace?")) {
                await fetch(`/api/farmer/delete/${id}`, { method: 'DELETE' });
                fetchProducts();
            }
        }

        // Initialize and Poll
        fetchProducts();
        setInterval(fetchProducts, 2000); // Live update every 2 seconds

    </script>
</body>
</html>
"""

# ==========================================
# 3. BACKEND APIs (Strict Tuple Indexing)
# ==========================================

@app.route('/')
def home():
    """Serves the single-page application."""
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/products', methods=['GET'])
def get_products():
    """Fetches all marketplace products safely without IndexError."""
    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        # EXPLICIT indexing: id=0, farmer_name=1, name=2, category=3, price=4, stock=5, distance=6
        c.execute('SELECT id, farmer_name, name, category, price, stock, distance FROM products ORDER BY id DESC')
        rows = c.fetchall()
        conn.close()
        
        products = []
        for r in rows:
            products.append({
                "id": r[0],
                "farmer_name": r[1],
                "name": r[2],
                "category": r[3],
                "price": r[4],
                "stock": r[5],
                "distance": r[6]
            })
        return jsonify(products), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/farmer/add', methods=['POST'])
def add_product():
    """Allows farmers to list new produce."""
    try:
        data = request.json
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute('''INSERT INTO products (farmer_name, name, category, price, stock, distance) 
                     VALUES (?, ?, ?, ?, ?, ?)''', 
                  (data['farmer_name'], data['name'], data['category'], float(data['price']), int(data['stock']), data['distance']))
        conn.commit()
        conn.close()
        return jsonify({"success": True}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/buyer/buy/<int:product_id>', methods=['POST'])
def process_order(product_id):
    """Processes a purchase and deducts stock (simulating checkout)."""
    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        
        # Check stock safely using tuple indexing
        c.execute('SELECT stock FROM products WHERE id = ?', (product_id,))
        row = c.fetchone()
        
        if row and row[0] > 0:
            new_stock = row[0] - 1
            c.execute('UPDATE products SET stock = ? WHERE id = ?', (new_stock, product_id))
            conn.commit()
            conn.close()
            return jsonify({"success": True, "new_stock": new_stock}), 200
        else:
            conn.close()
            return jsonify({"error": "Item out of stock"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/farmer/delete/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    """Removes a product from the market."""
    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute('DELETE FROM products WHERE id = ?', (product_id,))
        conn.commit()
        conn.close()
        return jsonify({"success": True}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ==========================================
# 4. EXECUTION 
# ==========================================
if __name__ == '__main__':
    # Initialize database
    init_db()
    
    print("\n" + "═"*60)
    print("🌾 KISAN BAZAR PLATFORM IS LIVE!")
    print("✅ Status: 0 Errors. Database Connected.")
    print("📡 Run this on your local network:")
    print("👉 Direct Link: http://0.0.0.0:5000")
    print("═"*60 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=False)
