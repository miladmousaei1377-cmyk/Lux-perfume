/* ══════════════════════════════════════════════════════════════════════════
   LUX PERFUME — Main JavaScript
   ══════════════════════════════════════════════════════════════════════════ */

// ── Loading ──────────────────────────────────────────────────────────────
window.addEventListener('load', () => {
  setTimeout(() => {
    document.getElementById('loader')?.classList.add('hidden');
    initReveal();
    initTilt();
  }, 1200);
});

// ── Navbar ───────────────────────────────────────────────────────────────
const navbar = document.getElementById('navbar');
window.addEventListener('scroll', () => {
  navbar?.classList.toggle('scrolled', window.scrollY > 40);
  document.getElementById('scrollTop')?.classList.toggle('show', window.scrollY > 300);
});

document.getElementById('hamburger')?.addEventListener('click', () => {
  document.getElementById('navLinks')?.classList.toggle('open');
});

// Close mobile nav on outside click
document.addEventListener('click', e => {
  if (!e.target.closest('.navbar')) {
    document.getElementById('navLinks')?.classList.remove('open');
  }
});

// ── Scroll Top ────────────────────────────────────────────────────────────
document.getElementById('scrollTop')?.addEventListener('click', () => {
  window.scrollTo({ top: 0, behavior: 'smooth' });
});

// ── Live Search ───────────────────────────────────────────────────────────
const searchInput = document.getElementById('searchInput');
const searchResults = document.getElementById('searchResults');
let searchTimer;

searchInput?.addEventListener('input', () => {
  clearTimeout(searchTimer);
  const q = searchInput.value.trim();
  if (q.length < 2) { searchResults.classList.remove('show'); return; }
  searchTimer = setTimeout(() => {
    fetch(`/api/search?q=${encodeURIComponent(q)}`)
      .then(r => r.json())
      .then(data => {
        if (!data.length) { searchResults.classList.remove('show'); return; }
        searchResults.innerHTML = data.map(p => `
          <a href="/product/${p.id}" class="search-result-item">
            <img src="${p.image}?w=80" alt="${p.name}">
            <div>
              <div style="font-size:12px;font-weight:700;color:#D4AF37">${p.brand}</div>
              <div style="font-size:14px;font-weight:600">${p.name}</div>
              <div style="font-size:13px;color:#6B5D4F">${p.price.toLocaleString('fa-IR')} تومان</div>
            </div>
          </a>
        `).join('');
        searchResults.classList.add('show');
      });
  }, 300);
});

document.addEventListener('click', e => {
  if (!e.target.closest('.nav-search')) searchResults?.classList.remove('show');
});

// ── Cart ──────────────────────────────────────────────────────────────────
function addToCart(productId, quantity = 1, redirect = false) {
  fetch('/api/cart/add', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ product_id: productId, quantity })
  })
    .then(r => r.json())
    .then(data => {
      if (data.success) {
        const badge = document.getElementById('cartBadge');
        if (badge) {
          badge.textContent = data.cart_count;
          badge.style.transform = 'scale(1.5)';
          setTimeout(() => badge.style.transform = '', 200);
        }
        showToast(data.message, 'success');
        if (redirect) window.location.href = '/cart';
      } else {
        if (data.message?.includes('وارد')) {
          window.location.href = '/login?next=' + window.location.pathname;
        } else {
          showToast(data.message || 'خطا در افزودن', 'error');
        }
      }
    })
    .catch(() => showToast('اتصال اینترنت را بررسی کنید', 'error'));
}

// ── Wishlist ──────────────────────────────────────────────────────────────
function toggleWishlist(productId, btn) {
  fetch('/api/wishlist/toggle', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ product_id: productId })
  })
    .then(r => r.json())
    .then(data => {
      if (data.success) {
        btn.classList.toggle('active', data.added);
        showToast(data.added ? 'به علاقه‌مندی‌ها اضافه شد' : 'از علاقه‌مندی حذف شد', 'success');
        // Update large wishlist btn text if present
        if (btn.classList.contains('wishlist-btn-lg')) {
          btn.innerHTML = `<i class="fas fa-heart"></i> ${data.added ? 'حذف از علاقه‌مندی' : 'افزودن به علاقه‌مندی'}`;
        }
      } else {
        window.location.href = '/login?next=' + window.location.pathname;
      }
    });
}

// ── Toast ─────────────────────────────────────────────────────────────────
function showToast(message, type = 'info') {
  const container = document.getElementById('toastContainer');
  if (!container) return;
  const icons = { success: 'check-circle', error: 'times-circle', warning: 'exclamation-triangle', info: 'info-circle' };
  const toast = document.createElement('div');
  toast.className = `toast toast-${type === 'error' ? 'error' : type}`;
  toast.innerHTML = `<i class="fas fa-${icons[type] || 'info-circle'}"></i> ${message}`;
  container.appendChild(toast);
  setTimeout(() => {
    toast.classList.add('removing');
    setTimeout(() => toast.remove(), 300);
  }, 3000);
}

// ── Reveal on Scroll ──────────────────────────────────────────────────────
function initReveal() {
  const els = document.querySelectorAll('.reveal-up, .reveal-left, .reveal-right');
  if (!els.length) return;
  const obs = new IntersectionObserver((entries) => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.classList.add('revealed');
        obs.unobserve(e.target);
      }
    });
  }, { threshold: 0.15 });
  els.forEach(el => obs.observe(el));
}

// ── Card Tilt ─────────────────────────────────────────────────────────────
function initTilt() {
  document.querySelectorAll('[data-tilt]').forEach(el => {
    el.addEventListener('mousemove', e => {
      const rect = el.getBoundingClientRect();
      const x = (e.clientX - rect.left) / rect.width - 0.5;
      const y = (e.clientY - rect.top) / rect.height - 0.5;
      el.style.transform = `perspective(600px) rotateX(${-y * 8}deg) rotateY(${x * 8}deg) translateY(-6px)`;
    });
    el.addEventListener('mouseleave', () => {
      el.style.transform = '';
    });
  });
}

// ── GSAP Scroll Animations (if GSAP available) ────────────────────────────
if (typeof gsap !== 'undefined' && typeof ScrollTrigger !== 'undefined') {
  gsap.registerPlugin(ScrollTrigger, ScrollToPlugin);

  // Section headers
  gsap.utils.toArray('.section-header').forEach(el => {
    gsap.from(el, {
      scrollTrigger: { trigger: el, start: 'top 80%', once: true },
      y: 40, opacity: 0, duration: .8, ease: 'power3.out'
    });
  });

  // Parallax banner bg
  const pbg = document.querySelector('.parallax-bg');
  if (pbg) {
    gsap.to(pbg, {
      scrollTrigger: { trigger: '.parallax-banner', scrub: 1.5 },
      y: -80, ease: 'none'
    });
  }

  // Floating bottle parallax
  const fb = document.querySelector('.floating-bottle');
  if (fb) {
    gsap.to(fb, {
      scrollTrigger: { trigger: '.parallax-banner', scrub: 1 },
      y: -40, rotation: 5, ease: 'none'
    });
  }

  // Hero content entrance
  gsap.from('.hero-content > *', {
    scrollTrigger: { trigger: '.hero', start: 'top top', once: true },
    y: 0, opacity: 1, stagger: .1, duration: 0 // Already animated via CSS
  });

  // Marquee pause on hover
  const marqueeTrack = document.querySelector('.marquee-track');
  document.querySelector('.marquee-strip')?.addEventListener('mouseenter', () => {
    marqueeTrack?.style.setProperty('animation-play-state', 'paused');
  });
  document.querySelector('.marquee-strip')?.addEventListener('mouseleave', () => {
    marqueeTrack?.style.setProperty('animation-play-state', 'running');
  });
}

// ── Flash auto-dismiss ────────────────────────────────────────────────────
setTimeout(() => {
  document.querySelectorAll('.flash-msg').forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(-10px)';
    setTimeout(() => el.remove(), 300);
  });
}, 4000);
