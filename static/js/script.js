// EcoTrade Super UI/UX - Premium JavaScript Engine
// Dark mode, modals, infinite scroll, toasts, smooth interactions

document.addEventListener("DOMContentLoaded", function () {
  // Register PWA Service Worker
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker
      .register("/static/sw.js")
      .then((reg) => console.log("🌿 EcoTrade PWA SW registered"))
      .catch((err) => console.log("SW registration failed:", err));
  }
  // 🌙 Dark Mode Toggle (localStorage + CSS)
  const themeToggle = document.getElementById("themeToggle");
  const html = document.documentElement;

  function applyTheme(theme) {
    html.setAttribute("data-theme", theme);
    localStorage.setItem("ecotrade-theme", theme);
  }

  function initTheme() {
    const savedTheme =
      localStorage.getItem("ecotrade-theme") ||
      (window.matchMedia("(prefers-color-scheme: dark)").matches
        ? "dark"
        : "light");
    applyTheme(savedTheme);
    if (themeToggle)
      themeToggle.querySelector("i").className =
        savedTheme === "dark" ? "fas fa-sun" : "fas fa-moon";
  }

  if (themeToggle) {
    themeToggle.addEventListener("click", () => {
      const currentTheme = html.getAttribute("data-theme");
      const newTheme = currentTheme === "dark" ? "light" : "dark";
      applyTheme(newTheme);

      // Animate toggle
      themeToggle.style.transform = "rotate(360deg) scale(1.2)";
      setTimeout(() => {
        themeToggle.style.transform = "rotate(0deg) scale(1)";
        themeToggle.querySelector("i").className =
          newTheme === "dark" ? "fas fa-sun" : "fas fa-moon";
      }, 300);
    });
  }

  initTheme();

  // 📱 Mobile Navbar Enhancement
  const mobileToggle = document.querySelector(".navbar-toggler");
  if (mobileToggle) {
    mobileToggle.addEventListener("click", () => {
      document.body.style.overflow = "hidden";
    });

    document
      .querySelector(".navbar-collapse")
      .addEventListener("hidden.bs.collapse", () => {
        document.body.style.overflow = "";
      });
  }

  // 🔔 Enhanced Notifications (existing + smooth dismiss)
  window.updateNotificationBadges = function (count) {
    const bellBadge = document.getElementById("bellBadge");
    const bellCount = document.getElementById("bellCount");
    if (!bellBadge || !bellCount) return;
    if (count > 0) {
      bellBadge.style.display = "inline-block";
      bellCount.textContent = count > 99 ? "99+" : count;
    } else {
      bellBadge.style.display = "none";
    }
  };

  window.updateNotificationList = function (notifications) {
    const list = document.getElementById("notificationList");
    if (!list) return;
    list.innerHTML = "";

    if (!notifications || notifications.length === 0) {
      list.innerHTML = `<div class="list-group-item text-center text-muted">No notifications yet.</div>`;
      return;
    }

    notifications.forEach((notif) => {
      const icon = notif.title.toLowerCase().includes("message")
        ? "fas fa-comment"
        : "fas fa-bell";
      const optionLink = notif.title.toLowerCase().includes("message")
        ? `<a href="/my_chats" class="btn btn-sm btn-outline-success mt-2">Open Chat</a>`
        : "";

      const item = document.createElement("div");
      item.className = "list-group-item list-group-item-action p-3";
      item.innerHTML = `
        <div class="d-flex justify-content-between align-items-start">
          <div class="d-flex align-items-start gap-2">
            <div class="mt-1 text-primary"><i class="${icon}"></i></div>
            <div>
              <div class="fw-semibold">${notif.title}</div>
              <div class="small text-muted">${notif.message}</div>
              ${optionLink}
            </div>
          </div>
          <div class="small text-muted">${new Date(notif.created_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}</div>
        </div>
      `;
      list.appendChild(item);
    });
  };

  window.loadNotifications = function () {
    if (typeof fetch === "function") {
      fetch("/api/notifications")
        .then((r) => r.json())
        .then((data) => {
          if (data.success) {
            updateNotificationBadges(data.unread_count);
            updateNotificationList(data.notifications);
          }
        })
        .catch(console.error);
    }
  };

  // Mark read when clicking bell dropdown
  const notificationDropdown = document.getElementById("notificationDropdown");
  if (notificationDropdown) {
    notificationDropdown.addEventListener("shown.bs.dropdown", function () {
      fetch("/api/mark-notifications-read", { method: "POST" }).then(() =>
        updateNotificationBadges(0),
      );
    });
  }

  // 💬 Toast Notification System
  window.showToast = function (message, type = "success", duration = 4000) {
    const toastId = "toast-" + Date.now();
    const icon = {
      success: "check-circle text-success",
      error: "exclamation-circle text-danger",
      warning: "exclamation-triangle text-warning",
      info: "info-circle text-info",
    }[type];

    const toastHTML = `
      <div id="${toastId}" class="toast align-items-center text-bg-${type === "success" ? type : type} border-0 glass shadow-lg" role="alert">
        <div class="d-flex">
          <div class="toast-body d-flex align-items-center">
            <i class="fas ${icon} me-3 fs-4"></i>
            <strong>${message}</strong>
          </div>
          <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
      </div>
    `;

    const container =
      document.querySelector(".toast-container") || createToastContainer();
    container.insertAdjacentHTML("beforeend", toastHTML);

    const toastEl = document.getElementById(toastId);
    const bsToast = new bootstrap.Toast(toastEl);
    bsToast.show();

    toastEl.addEventListener("hidden.bs.toast", () => toastEl.remove());
  };

  function createToastContainer() {
    const container = document.createElement("div");
    container.className = "toast-container position-fixed top-0 end-0 p-3";
    document.body.appendChild(container);
    return container;
  }

  // 🛒 Quick Cart/Wishlist (AJAX)
  window.addToCart = function (productId) {
    fetch(`/add-to-cart/${productId}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
    })
      .then((r) => r.json())
      .then((data) =>
        showToast(
          data.message || "Added to cart!",
          data.success ? "success" : "error",
        ),
      )
      .catch(() => showToast("Cart error", "error"));
  };

  window.toggleWishlist = function (productId) {
    fetch(`/add-to-wishlist/${productId}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
    })
      .then((r) => r.json())
      .then((data) => {
        const heartIcon = event.target.closest("button").querySelector("i");
        heartIcon.className =
          data.action === "added" ? "fas fa-heart" : "far fa-heart";
        showToast(data.message, "success");
      })
      .catch(() => showToast("Wishlist error", "error"));
  };

  // ♾️ Infinite Scroll (buy_items.html)
  window.initInfiniteScroll = function () {
    let loading = false;
    let page = 1;

    const observer = new IntersectionObserver(
      (entries) => {
        if (entries[0].isIntersecting && !loading) {
          loadMoreProducts();
        }
      },
      { threshold: 0.1 },
    );

    const sentinel = document.querySelector(".infinite-scroll-sentinel");
    if (sentinel) observer.observe(sentinel);
  };

  function loadMoreProducts() {
    loading = true;
    // Show skeleton loader
    showSkeletonLoader();

    fetch(`/api/products?page=${page + 1}`)
      .then((r) => r.json())
      .then((data) => {
        if (data.products && data.products.length) {
          appendProducts(data.products);
          page++;
        }
        hideSkeletonLoader();
        loading = false;
      })
      .catch(() => {
        hideSkeletonLoader();
        loading = false;
      });
  }

  // Modal Quick View
  window.openQuickView = function (productId) {
    fetch(`/api/products/${productId}`)
      .then((r) => r.json())
      .then((product) => {
        document.getElementById("quickViewTitle").textContent = product.name;
        document.getElementById("quickViewPrice").textContent =
          `₹${product.price}`;
        document.getElementById("quickViewImage").src =
          `/static/uploads/${product.image}`;
        // Populate more details...
        new bootstrap.Modal(document.getElementById("quickViewModal")).show();
      });
  };

  // Search Debounce
  let searchTimeout;
  document.querySelectorAll("input[debounce]").forEach((input) => {
    input.addEventListener("input", (e) => {
      clearTimeout(searchTimeout);
      searchTimeout = setTimeout(() => liveSearch(e.target.value), 300);
    });
  });

  // Accessibility: Focus Management
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      bootstrap.Modal.getInstance(
        document.querySelector(".modal.show"),
      )?.hide();
    }
  });

  // Auto-init notifications (existing)
  setInterval(loadNotifications, 10000);
  loadNotifications();

  // Skeleton utilities
  function showSkeletonLoader() {
    const loader = document.createElement("div");
    loader.className = "loading-spinner mx-auto my-5";
    loader.id = "infinite-loader";
    document.querySelector(".products-container")?.appendChild(loader);
  }

  function hideSkeletonLoader() {
    document.getElementById("infinite-loader")?.remove();
  }

  console.log("🌿 EcoTrade Super UI Loaded! 🚀");
});
