let billItems = [];
let menuItems = [];
let selectedItem = null;

document.addEventListener('DOMContentLoaded', () => {
    // Set current date
    const dateSpan = document.getElementById('current-date');
    if (dateSpan) {
        dateSpan.innerText = new Date().toLocaleDateString();
    }

    // Load bills if on admin page
    if (window.location.pathname === '/admin') {
        loadBills();
    } else if (window.location.pathname === '/') {
        loadMenuForBilling();
    }
});

// Load menu items with images for billing page
function loadMenuForBilling() {
    fetch('/api/menu')
        .then(response => response.json())
        .then(data => {
            menuItems = data;
            renderMenuGrid(data);
        });
}

// Render menu items as cards with images
function renderMenuGrid(items) {
    const grid = document.getElementById('menu-items-grid');
    if (!grid) return;
    
    grid.innerHTML = '';
    
    if (items.length === 0) {
        grid.innerHTML = '<p class="no-items">No items found</p>';
        return;
    }
    
    items.forEach(item => {
        const card = document.createElement('div');
        card.className = 'menu-item-card';
        card.onclick = () => openQuantityModal(item);
        card.innerHTML = `
            <div class="menu-item-image">
                <img src="${item.image_url || 'https://via.placeholder.com/150x100?text=No+Image'}" 
                     alt="${item.name}"
                     onerror="this.src='https://via.placeholder.com/150x100?text=No+Image'">
                <span class="category-badge-small">${item.category || 'Main'}</span>
            </div>
            <div class="menu-item-info">
                <h4>${item.name}</h4>
                <p class="menu-item-price">₹${item.price.toFixed(2)}</p>
            </div>
        `;
        grid.appendChild(card);
    });
}

// Filter menu items by search and category
function filterMenu() {
    const search = document.getElementById('menu-search').value.toLowerCase();
    const categorySelect = document.getElementById('category-filter');
    const category = categorySelect ? categorySelect.value : '';
    
    let filtered = menuItems.filter(item => 
        item.name.toLowerCase().includes(search)
    );
    
    if (category) {
        filtered = filtered.filter(item => item.category === category);
    }
    
    renderMenuGrid(filtered);
}

// Open quantity modal
function openQuantityModal(item) {
    selectedItem = item;
    document.getElementById('modal-item-image').src = item.image_url || 'https://via.placeholder.com/200x150?text=No+Image';
    document.getElementById('modal-item-name').textContent = item.name;
    document.getElementById('modal-item-price').textContent = item.price.toFixed(2);
    document.getElementById('modal-quantity').value = 1;
    updateModalSubtotal();
    document.getElementById('quantity-modal').style.display = 'block';
}

// Close quantity modal
function closeQuantityModal() {
    document.getElementById('quantity-modal').style.display = 'none';
    selectedItem = null;
}

// Change quantity in modal
function changeModalQty(delta) {
    const qtyInput = document.getElementById('modal-quantity');
    let qty = parseInt(qtyInput.value) || 1;
    qty = Math.max(1, qty + delta);
    qtyInput.value = qty;
    updateModalSubtotal();
}

// Update subtotal in modal
function updateModalSubtotal() {
    if (!selectedItem) return;
    const qty = parseInt(document.getElementById('modal-quantity').value) || 1;
    const subtotal = selectedItem.price * qty;
    document.getElementById('modal-subtotal').textContent = subtotal.toFixed(2);
}

// Confirm add item from modal
function confirmAddItem() {
    if (!selectedItem) return;
    
    const qty = parseInt(document.getElementById('modal-quantity').value) || 1;
    const amount = selectedItem.price * qty;
    
    // Check if item already exists in bill
    const existingIndex = billItems.findIndex(item => item.name === selectedItem.name);
    
    if (existingIndex >= 0) {
        // Update existing item quantity
        billItems[existingIndex].quantity += qty;
        billItems[existingIndex].amount = billItems[existingIndex].price * billItems[existingIndex].quantity;
    } else {
        // Add new item
        billItems.push({
            name: selectedItem.name,
            price: selectedItem.price,
            quantity: qty,
            amount: amount
        });
    }
    
    renderBill();
    closeQuantityModal();
}

// Clear entire bill
function clearBill() {
    if (billItems.length === 0) return;
    if (confirm('Are you sure you want to clear the bill?')) {
        billItems = [];
        renderBill();
    }
}

// Update quantity directly in bill
function updateBillQty(index, delta) {
    const newQty = billItems[index].quantity + delta;
    if (newQty <= 0) {
        removeItem(index);
    } else {
        billItems[index].quantity = newQty;
        billItems[index].amount = billItems[index].price * newQty;
        renderBill();
    }
}

function addMenuItem() {
    const name = document.getElementById('new-item-name').value;
    const price = document.getElementById('new-item-price').value;

    if (!name || !price) {
        alert("Enter name and price");
        return;
    }

    fetch('/api/menu', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, price })
    })
        .then(res => res.json())
        .then(data => {
            if (data.status === 'success') {
                alert("Item Added!");
                document.getElementById('new-item-name').value = '';
                document.getElementById('new-item-price').value = '';
                // Reload menu if needed, but important for billing page mostly
            } else {
                alert("Error: " + data.message);
            }
        });
}

function exportBills(type) {
    let url = `/api/export?filter=${type}`;
    if (type === 'custom') {
        const start = document.getElementById('export-start').value;
        const end = document.getElementById('export-end').value;
        if (!start || !end) {
            alert("Select start and end dates");
            return;
        }
        url += `&start=${start}&end=${end}`;
    }
    window.location.href = url;
}

function renderBill() {
    const tbody = document.getElementById('bill-items-body');
    tbody.innerHTML = '';
    let grandTotal = 0;

    billItems.forEach((item, index) => {
        grandTotal += item.amount;
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${item.name}</td>
            <td>₹${item.price.toFixed(2)}</td>
            <td class="qty-cell">
                <button class="qty-btn-small no-print" onclick="updateBillQty(${index}, -1)">−</button>
                <span>${item.quantity}</span>
                <button class="qty-btn-small no-print" onclick="updateBillQty(${index}, 1)">+</button>
            </td>
            <td>₹${item.amount.toFixed(2)}</td>
            <td class="no-print">
                <button class="btn btn-danger" onclick="removeItem(${index})">✕</button>
            </td>
        `;
        tbody.appendChild(tr);
    });

    document.getElementById('grand-total').innerText = grandTotal.toFixed(2);
}

function removeItem(index) {
    billItems.splice(index, 1);
    renderBill();
}

function saveAndPrint() {
    if (billItems.length === 0) {
        alert("Bill is empty!");
        return;
    }

    const totalAmount = parseFloat(document.getElementById('grand-total').innerText);
    const billData = {
        items: billItems,
        total_amount: totalAmount
    };

    fetch('/api/save_bill', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(billData)
    })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                window.print();
                // Optional: clear bill after print dialog closes or reload
                if (confirm("Bill saved and printed. Start new bill?")) {
                    window.location.reload();
                }
            } else {
                alert("Error saving bill: " + data.message);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert("Failed to save bill.");
        });
}

// Admin Functions
function loadBills() {
    fetch('/api/bills')
        .then(response => response.json())
        .then(bills => {
            const tbody = document.getElementById('bills-list-body');
            tbody.innerHTML = '';
            bills.forEach(bill => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                <td>${bill.id}</td>
                <td>${bill.date}</td>
                <td>₹${bill.total_amount.toFixed(2)}</td>
                <td>
                    <button class="btn btn-primary" style="padding: 5px 10px;" onclick="viewBillDetails(${bill.id})">View Details</button>
                </td>
            `;
                tbody.appendChild(tr);
            });
        });
}

function viewBillDetails(billId) {
    fetch(`/api/bill/${billId}`)
        .then(response => response.json())
        .then(data => {
            const modal = document.getElementById('bill-modal');
            const content = document.getElementById('modal-bill-content');

            let html = `<h3>Bill #${data.bill.id}</h3><p>Date: ${data.bill.date}</p>`;
            html += `<table><tr><th>Item</th><th>Price</th><th>Qty</th><th>Total</th></tr>`;

            data.items.forEach(item => {
                html += `<tr>
                <td>${item.item_name}</td>
                <td>₹${item.price.toFixed(2)}</td>
                <td>${item.quantity}</td>
                <td>₹${item.amount.toFixed(2)}</td>
            </tr>`;
            });

            html += `</table><h4 style="text-align:right">Total: ₹${data.bill.total_amount.toFixed(2)}</h4>`;

            content.innerHTML = html;
            modal.style.display = "block";
        });
}

function closeModal() {
    document.getElementById('bill-modal').style.display = "none";
}

// Close modal when clicking outside
window.onclick = function (event) {
    const billModal = document.getElementById('bill-modal');
    const quantityModal = document.getElementById('quantity-modal');
    
    if (event.target == billModal) {
        billModal.style.display = "none";
    }
    if (quantityModal && event.target == quantityModal) {
        quantityModal.style.display = "none";
    }
}

// Listen for quantity input changes in modal
document.addEventListener('DOMContentLoaded', () => {
    const modalQtyInput = document.getElementById('modal-quantity');
    if (modalQtyInput) {
        modalQtyInput.addEventListener('input', updateModalSubtotal);
    }
});
