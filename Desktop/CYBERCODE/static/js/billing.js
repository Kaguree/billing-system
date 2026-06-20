// billing.js

const customerSelect = document.getElementById("customer-select");
const packageField = document.getElementById("package-field");
const amountField = document.getElementById("amount-field");
const billingForm = document.getElementById("billing-form");

let invoiceCounter = 125; // starting point, will come from the database later

// When a customer is chosen, auto-fill their package and amount due
customerSelect.addEventListener("change", function () {
    const selectedOption = customerSelect.options[customerSelect.selectedIndex];

    const packageName = selectedOption.getAttribute("data-package");
    const amount = selectedOption.getAttribute("data-amount");

    packageField.value = packageName || "";
    amountField.value = amount || "";
});

// When the form is submitted, build the invoice instead of reloading the page
billingForm.addEventListener("submit", function (event) {
    event.preventDefault();

    const customerName = customerSelect.value;
    const packageName = packageField.value;
    const amount = amountField.value;
    const method = document.getElementById("payment-method").value;

    if (!customerName) {
        alert("Please select a customer first.");
        return;
    }

    invoiceCounter++;
    const invoiceNumber = "INV" + String(invoiceCounter).padStart(5, "0");

    const today = new Date();
    const formattedDate = String(today.getDate()).padStart(2, "0") + "/" +
                           String(today.getMonth() + 1).padStart(2, "0") + "/" +
                           today.getFullYear();

    // Fill the invoice preview
    document.getElementById("inv-number").textContent = invoiceNumber;
    document.getElementById("inv-customer").textContent = customerName;
    document.getElementById("inv-package").textContent = packageName;
    document.getElementById("inv-amount").textContent = amount;
    document.getElementById("inv-method").textContent = method;
    document.getElementById("inv-date").textContent = formattedDate;

    // Add a row to the payment history table
    const historyBody = document.getElementById("payment-history");
    const newRow = document.createElement("tr");

    newRow.innerHTML = `
        <td>${invoiceNumber}</td>
        <td>${customerName}</td>
        <td>KES ${Number(amount).toLocaleString()}</td>
        <td>${method}</td>
        <td>${formattedDate}</td>
    `;

    historyBody.prepend(newRow);
});

// Print only the invoice (the @media print CSS hides everything else)
function printInvoice() {
    window.print();
}

// Download the invoice as a real PDF file using jsPDF
function downloadInvoice() {
    const invoiceNumber = document.getElementById("inv-number").textContent;
    const customer = document.getElementById("inv-customer").textContent;
    const packageName = document.getElementById("inv-package").textContent;
    const amount = document.getElementById("inv-amount").textContent;
    const method = document.getElementById("inv-method").textContent;
    const date = document.getElementById("inv-date").textContent;

    if (customer === "-") {
        alert("Please generate an invoice first.");
        return;
    }

    const { jsPDF } = window.jspdf;
    const doc = new jsPDF();

    let y = 20;

    doc.setFontSize(16);
    doc.text("NETBILL ISP", 105, y, { align: "center" });

    y += 10;
    doc.setFontSize(11);
    doc.text(`Invoice No: ${invoiceNumber}`, 20, y);

    y += 10;
    doc.line(20, y, 190, y); // horizontal line

    y += 10;
    doc.text(`Customer: ${customer}`, 20, y);

    y += 8;
    doc.text(`Package: ${packageName}`, 20, y);

    y += 8;
    doc.text(`Amount: KES ${amount}`, 20, y);

    y += 8;
    doc.text(`Payment Method: ${method}`, 20, y);

    y += 8;
    doc.text(`Date: ${date}`, 20, y);

    y += 10;
    doc.line(20, y, 190, y);

    y += 10;
    doc.setFontSize(10);
    doc.text("Thank you for your payment.", 105, y, { align: "center" });

    doc.save(`${invoiceNumber}.pdf`);
}