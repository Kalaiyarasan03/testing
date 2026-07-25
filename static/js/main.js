(() => {
  const toggle = document.querySelector('[data-menu-toggle]');
  const menu = document.querySelector('[data-menu]');
  if (toggle && menu) {
    toggle.addEventListener('click', () => {
      const open = toggle.getAttribute('aria-expanded') === 'true';
      toggle.setAttribute('aria-expanded', String(!open));
      menu.classList.toggle('open', !open);
      document.body.classList.toggle('menu-open', !open);
    });
  }

  document.querySelectorAll('.nav-dropdown > button').forEach((button) => {
    button.addEventListener('click', () => {
      const open = button.getAttribute('aria-expanded') === 'true';
      button.setAttribute('aria-expanded', String(!open));
      button.parentElement.classList.toggle('open', !open);
    });
  });

  document.querySelectorAll('[data-dismiss-message]').forEach((button) => {
    button.addEventListener('click', () => button.closest('.message')?.remove());
  });

  const orderType = document.querySelector('[name="order_type"]');
  const addressFields = document.querySelectorAll('[data-field="address"], [data-field="postal_code"]');
  const syncAddressFields = () => {
    if (!orderType) return;
    const delivery = orderType.value === 'delivery';
    addressFields.forEach((node) => node.classList.toggle('field-muted', !delivery));
  };
  if (orderType) {
    orderType.addEventListener('change', syncAddressFields);
    syncAddressFields();
  }
})();
