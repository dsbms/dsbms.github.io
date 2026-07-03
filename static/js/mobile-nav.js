// Mobile navigation toggle functionality
function toggleMobileNav() {
  const toggle = document.querySelector('.mobile-nav-toggle');
  const menu = document.getElementById('mobile-nav-menu');
  const isExpanded = toggle.getAttribute('aria-expanded') === 'true';
  
  if (isExpanded) {
    toggle.setAttribute('aria-expanded', 'false');
    menu.classList.remove('active');
    toggle.classList.remove('active');
  } else {
    toggle.setAttribute('aria-expanded', 'true');
    menu.classList.add('active');
    toggle.classList.add('active');
  }
}

// Close mobile menu when clicking outside or on links
document.addEventListener('DOMContentLoaded', function() {
  const menu = document.getElementById('mobile-nav-menu');
  const toggle = document.querySelector('.mobile-nav-toggle');
  
  // Check if mobile menu exists on this page
  if (!menu || !toggle) return;
  
  const mobileLinks = menu.querySelectorAll('a');
  
  // Close menu when clicking a link
  mobileLinks.forEach(link => {
    link.addEventListener('click', function() {
      toggle.setAttribute('aria-expanded', 'false');
      menu.classList.remove('active');
      toggle.classList.remove('active');
    });
  });
  
  // Close menu when clicking outside
  document.addEventListener('click', function(event) {
    const isClickInside = toggle.contains(event.target) || menu.contains(event.target);
    if (!isClickInside && menu.classList.contains('active')) {
      toggle.setAttribute('aria-expanded', 'false');
      menu.classList.remove('active');
      toggle.classList.remove('active');
    }
  });
});