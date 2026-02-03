let billItems = [];

document.addEventListener('DOMContentLoaded', () => {
    // Set current date
    const dateSpan = document.getElementById('current-date');
    if (dateSpan) {
        dateSpan.innerText = new Date().toLocaleDateString();
    }

    // Load bills if on admin page
    if (window.location.pathname === '/admin') {
        loadBills();
    } else {
        loadMenu(); // Load menu for billing page
    }
});

let menuItems = [];

function loadMenu() {
    fetch('/api/menu')
        .then(response => response.json())
        .then(data => {
            menuItems = data;
            const datalist = document.getElementById('menu-list');
            if (datalist) {
                datalist.innerHTML = '';
                data.forEach(item => {
                    const option = document.createElement('option');
                    option.value = item.name;
                    datalist.appendChild(option);
                });
            }
        });
}

function autoFillPrice() {
    const nameInput = document.getElementById('item-name');
    const priceInput = document.getElementById('item-price');
    const selectedItem = menuItems.find(item => item.name === nameInput.value);

    if (selectedItem) {
        priceInput.value = selectedItem.price;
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

function addItem() {
    const nameInput = document.getElementById('item-name');
    const priceInput = document.getElementById('item-price');
    const qtyInput = document.getElementById('item-quantity');

    const name = nameInput.value.trim();
    const price = parseFloat(priceInput.value);
    const qty = parseInt(qtyInput.value);

    if (!name || isNaN(price) || isNaN(qty) || price <= 0 || qty <= 0) {
        alert("Please enter valid item details.");
        return;
    }

    const amount = price * qty;
    const item = { name, price, quantity: qty, amount };

    billItems.push(item);
    renderBill();

    // Reset inputs
    nameInput.value = '';
    priceInput.value = '';
    qtyInput.value = '1';
    nameInput.focus();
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
            <td>${item.quantity}</td>
            <td>₹${item.amount.toFixed(2)}</td>
            <td class="no-print">
                <button class="btn btn-danger" onclick="removeItem(${index})">X</button>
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
    const modal = document.getElementById('bill-modal');
    if (event.target == modal) {
        modal.style.display = "none";
    }
}
