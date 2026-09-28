import { useCallback, useEffect, useState } from "react";
import "./App.css";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

function App() {
  const [summary, setSummary] = useState({
    total_products: 0,
    total_quantity: 0,
    inventory_value: 0,
    low_stock_products: 0,
  });

  const [products, setProducts] = useState([]);
  const [recentMovements, setRecentMovements] = useState([]);
  const [activeProducts, setActiveProducts] = useState([]);

  const [search, setSearch] = useState("");
  const [showAddForm, setShowAddForm] = useState(false);

  const [newProduct, setNewProduct] = useState({
    name: "",
    price: "",
    quantity: "",
  });

  const [stockModal, setStockModal] = useState({
    open: false,
    type: "",
    product: null,
    amount: "",
  });
  const [stockError, setStockError] = useState("");

  const [editModal, setEditModal] = useState({
    open: false,
    product: null,
    name: "",
    price: "",
  });
  const [editError, setEditError] = useState("");

  const [deleteModal, setDeleteModal] = useState({
    open: false,
    product: null,
  });
  const [deleteError, setDeleteError] = useState("");

  const loadSummary = useCallback(() => {
    fetch(API_URL + "/inventory-summary")
      .then((response) => response.json())
      .then((data) => setSummary(data))
      .catch((error) => console.error(error));
  }, []);

  const loadProducts = useCallback(() => {
    fetch(API_URL + "/products")
      .then((response) => response.json())
      .then((data) => setProducts(data))
      .catch((error) => console.error(error));
  }, []);

  const loadRecentMovements = useCallback(() => {
    fetch(API_URL + "/stock-movements/recent")
      .then((response) => response.json())
      .then((data) => setRecentMovements(data))
      .catch((error) => console.error(error));
  }, []);

  const loadActiveProducts = useCallback(() => {
    fetch(API_URL + "/reports/most-active-products")
      .then((response) => response.json())
      .then((data) => setActiveProducts(data))
      .catch((error) => console.error(error));
  }, []);

  const loadData = useCallback(() => {
    loadSummary();
    loadProducts();
    loadRecentMovements();
    loadActiveProducts();
  }, [loadSummary, loadProducts, loadRecentMovements, loadActiveProducts]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  useEffect(() => {
    const timer = setTimeout(() => {
      if (search.trim() === "") {
        loadProducts();
        return;
      }

      const searchUrl =
        API_URL + "/products/search?name=" + encodeURIComponent(search);

      fetch(searchUrl)
        .then((response) => response.json())
        .then((data) => setProducts(data))
        .catch((error) => console.error(error));
    }, 300);

    return () => clearTimeout(timer);
  }, [search, loadProducts]);

  const openStockModal = (product, type) => {
    setStockError("");
    setStockModal({
      open: true,
      type: type,
      product: product,
      amount: "",
    });
  };

  const closeStockModal = () => {
    setStockModal({
      open: false,
      type: "",
      product: null,
      amount: "",
    });
    setStockError("");
  };

  const handleStockSubmit = async (event) => {
    event.preventDefault();

    const amount = Number(stockModal.amount);

    if (!Number.isInteger(amount) || amount <= 0) {
      setStockError("Amount must be a whole number greater than 0.");
      return;
    }

    const action = stockModal.type === "in" ? "stock-in" : "stock-out";
    const url =
      API_URL +
      "/products/" +
      stockModal.product.id +
      "/" +
      action +
      "?amount=" +
      amount;

    try {
      const response = await fetch(url, { method: "POST" });
      const data = await response.json();

      if (!response.ok) {
        setStockError(
          typeof data.detail === "string"
            ? data.detail
            : "Stock operation failed."
        );
        return;
      }

      closeStockModal();
      setSearch("");
      loadData();
    } catch (error) {
      console.error(error);
      setStockError("Could not connect to the server.");
    }
  };

  const openEditModal = (product) => {
    setEditError("");
    setEditModal({
      open: true,
      product: product,
      name: product.name,
      price: product.price,
    });
  };

  const closeEditModal = () => {
    setEditModal({
      open: false,
      product: null,
      name: "",
      price: "",
    });
    setEditError("");
  };

  const handleEditSubmit = async (event) => {
    event.preventDefault();

    const name = editModal.name.trim();
    const price = Number(editModal.price);

    if (name.length < 2) {
      setEditError("Product name must be at least 2 characters.");
      return;
    }

    if (!Number.isFinite(price) || price <= 0) {
      setEditError("Price must be greater than 0.");
      return;
    }

    const url = API_URL + "/products/" + editModal.product.id;

    try {
      const response = await fetch(url, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          name: name,
          price: price,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        setEditError(
          typeof data.detail === "string"
            ? data.detail
            : "Could not update product."
        );
        return;
      }

      closeEditModal();
      setSearch("");
      loadData();
    } catch (error) {
      console.error(error);
      setEditError("Could not connect to the server.");
    }
  };

  const openDeleteModal = (product) => {
    setDeleteError("");
    setDeleteModal({
      open: true,
      product: product,
    });
  };

  const closeDeleteModal = () => {
    setDeleteModal({
      open: false,
      product: null,
    });
    setDeleteError("");
  };

  const handleDeleteConfirm = async () => {
    const url = API_URL + "/products/" + deleteModal.product.id;

    try {
      const response = await fetch(url, { method: "DELETE" });
      const data = await response.json();

      if (!response.ok) {
        setDeleteError(
          typeof data.detail === "string"
            ? data.detail
            : "Could not delete product."
        );
        return;
      }

      closeDeleteModal();
      setSearch("");
      loadData();
    } catch (error) {
      console.error(error);
      setDeleteError("Could not connect to the server.");
    }
  };

  const handleAddProduct = async (event) => {
    event.preventDefault();

    const name = newProduct.name.trim();
    const price = Number(newProduct.price);
    const quantity = Number(newProduct.quantity);

    if (name.length < 2) {
      alert("Product name must be at least 2 characters.");
      return;
    }

    if (!Number.isFinite(price) || price <= 0) {
      alert("Price must be greater than 0.");
      return;
    }

    if (!Number.isInteger(quantity) || quantity < 0) {
      alert("Quantity must be a whole number greater than or equal to 0.");
      return;
    }

    try {
      const response = await fetch(API_URL + "/products", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          name: name,
          price: price,
          quantity: quantity,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        alert(
          typeof data.detail === "string"
            ? data.detail
            : "Could not add product."
        );
        return;
      }

      setNewProduct({
        name: "",
        price: "",
        quantity: "",
      });
      setShowAddForm(false);
      setSearch("");
      loadData();
    } catch (error) {
      console.error(error);
      alert("Could not connect to the server.");
    }
  };

  return (
    <div className="dashboard">
      <header className="header">
        <div>
          <h1>Inventory Dashboard</h1>
          <p>Manage products and stock movements</p>
        </div>

        <button
          className="add-button"
          onClick={() => setShowAddForm((current) => !current)}
        >
          + Add Product
        </button>
      </header>

      {showAddForm && (
        <section className="add-product-form">
          <h2>Add Product</h2>

          <form onSubmit={handleAddProduct}>
            <input
              type="text"
              placeholder="Product name"
              value={newProduct.name}
              onChange={(event) =>
                setNewProduct({
                  ...newProduct,
                  name: event.target.value,
                })
              }
              required
            />

            <input
              type="number"
              placeholder="Price"
              value={newProduct.price}
              onChange={(event) =>
                setNewProduct({
                  ...newProduct,
                  price: event.target.value,
                })
              }
              min="0.01"
              step="0.01"
              required
            />

            <input
              type="number"
              placeholder="Quantity"
              value={newProduct.quantity}
              onChange={(event) =>
                setNewProduct({
                  ...newProduct,
                  quantity: event.target.value,
                })
              }
              min="0"
              step="1"
              required
            />

            <button type="submit">Save Product</button>
          </form>
        </section>
      )}

      <section className="summary-grid">
        <div className="card">
          <p>Total Products</p>
          <h2>{summary.total_products}</h2>
        </div>

        <div className="card">
          <p>Total Quantity</p>
          <h2>{summary.total_quantity}</h2>
        </div>

        <div className="card">
          <p>Inventory Value</p>
          <h2>${summary.inventory_value}</h2>
        </div>

        <div className="card">
          <p>Low Stock</p>
          <h2>{summary.low_stock_products}</h2>
        </div>
      </section>

      <section className="products-section">
        <div className="section-title">
          <h2>Products</h2>

          <input
            type="text"
            placeholder="Search products..."
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />
        </div>

        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Product</th>
              <th>Price</th>
              <th>Quantity</th>
              <th>Actions</th>
            </tr>
          </thead>

          <tbody>
            {products.map((product) => (
              <tr key={product.id}>
                <td>{product.id}</td>
                <td>{product.name}</td>
                <td>${product.price}</td>
                <td>{product.quantity}</td>
                <td>
                  <button onClick={() => openStockModal(product, "in")}>
                    Stock In
                  </button>

                  <button onClick={() => openStockModal(product, "out")}>
                    Stock Out
                  </button>

                  <button onClick={() => openEditModal(product)}>Edit</button>

                  <button onClick={() => openDeleteModal(product)}>
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="reports-grid">
        <div className="report-card">
          <h2>Recent Stock Movements</h2>

          <div className="movement-list">
            {recentMovements.map((movement) => (
              <div className="movement-item" key={movement.id}>
                <div>
                  <strong>{movement.product_name}</strong>
                  <p>{movement.movement_type}</p>
                </div>
                <span>{movement.amount}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="report-card">
          <h2>Most Active Products</h2>

          <div className="movement-list">
            {activeProducts.map((product) => (
              <div className="movement-item" key={product.id}>
                <strong>{product.name}</strong>
                <span>{product.total_movement}</span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {stockModal.open && stockModal.product && (
        <div className="modal-backdrop">
          <div className="modal">
            <h2>{stockModal.type === "in" ? "Stock In" : "Stock Out"}</h2>

            <p>
              Product: <strong>{stockModal.product.name}</strong>
            </p>

            <form onSubmit={handleStockSubmit}>
              <input
                type="number"
                placeholder="Amount"
                min="1"
                step="1"
                value={stockModal.amount}
                onChange={(event) =>
                  setStockModal({
                    ...stockModal,
                    amount: event.target.value,
                  })
                }
                autoFocus
                required
              />

              {stockError && <p className="error-message">{stockError}</p>}

              <div className="modal-actions">
                <button type="button" onClick={closeStockModal}>
                  Cancel
                </button>

                <button type="submit">
                  {stockModal.type === "in" ? "Add Stock" : "Remove Stock"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {editModal.open && editModal.product && (
        <div className="modal-backdrop">
          <div className="modal">
            <h2>Edit Product</h2>

            <form onSubmit={handleEditSubmit}>
              <label>Product Name</label>
              <input
                type="text"
                value={editModal.name}
                onChange={(event) =>
                  setEditModal({
                    ...editModal,
                    name: event.target.value,
                  })
                }
                required
              />

              <label>Price</label>
              <input
                type="number"
                min="0.01"
                step="0.01"
                value={editModal.price}
                onChange={(event) =>
                  setEditModal({
                    ...editModal,
                    price: event.target.value,
                  })
                }
                required
              />

              {editError && <p className="error-message">{editError}</p>}

              <div className="modal-actions">
                <button type="button" onClick={closeEditModal}>
                  Cancel
                </button>

                <button type="submit">Save Changes</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {deleteModal.open && deleteModal.product && (
        <div className="modal-backdrop">
          <div className="modal">
            <h2>Delete Product</h2>

            <p>
              Are you sure you want to delete{" "}
              <strong>{deleteModal.product.name}</strong>?
            </p>

            {deleteError && <p className="error-message">{deleteError}</p>}

            <div className="modal-actions">
              <button type="button" onClick={closeDeleteModal}>
                Cancel
              </button>

              <button
                type="button"
                className="danger-button"
                onClick={handleDeleteConfirm}
              >
                Delete Product
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
