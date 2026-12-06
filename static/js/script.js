document.addEventListener('DOMContentLoaded', function () {
  const toggleBtn = document.querySelector('.nav-toggle-btn');
  const navMenu = document.querySelector('.nav-menu');

  if (toggleBtn && navMenu) {
    toggleBtn.addEventListener('click', function () {
      navMenu.classList.toggle('active');
    });
  }

  const alertCloses = document.querySelectorAll('.alert-close');
  alertCloses.forEach(function (btn) {
    btn.addEventListener('click', function () {
      const alertBox = btn.closest('.alert');
      if (alertBox) {
        alertBox.style.opacity = '0';
        setTimeout(function () {
          alertBox.remove();
        }, 200);
      }
    });
  });

  const imageInput = document.getElementById('complaint-image-input');
  const previewContainer = document.getElementById('image-preview-container');
  const previewImage = document.getElementById('image-preview');

  if (imageInput && previewContainer && previewImage) {
    imageInput.addEventListener('change', function () {
      const file = this.files[0];
      if (file) {
        const validExtensions = ['image/jpeg', 'image/jpg', 'image/png'];
        if (!validExtensions.includes(file.type)) {
          alert('Please select a valid image file (JPG, JPEG, or PNG).');
          this.value = '';
          previewContainer.style.display = 'none';
          return;
        }

        const maxSizeInBytes = 10 * 1024 * 1024;
        if (file.size > maxSizeInBytes) {
          alert('File size exceeds the 10MB limit. Please choose a smaller image.');
          this.value = '';
          previewContainer.style.display = 'none';
          return;
        }

        const reader = new FileReader();
        reader.onload = function (e) {
          previewImage.src = e.target.result;
          previewContainer.style.display = 'block';
        };
        reader.readAsDataURL(file);
      } else {
        previewContainer.style.display = 'none';
      }
    });
  }

  const forms = document.querySelectorAll('form');
  forms.forEach(function (form) {
    form.addEventListener('submit', function () {
      const submitBtn = form.querySelector('button[type="submit"]');
      if (submitBtn && !form.dataset.submitting) {
        form.dataset.submitting = 'true';
      }
    });
  });
});
