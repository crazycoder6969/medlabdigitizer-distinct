const form = document.getElementById('uploadForm');
const fileInput = document.getElementById('file');
const preview = document.getElementById('preview');
const pre = document.getElementById('json');

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  if (!fileInput.files.length) return;
  const fd = new FormData();
  fd.append('file', fileInput.files[0]);
  pre.textContent = 'Processing...';
  preview.innerHTML = '';
  const res = await fetch('/upload', { method: 'POST', body: fd });
  const data = await res.json();
  pre.textContent = JSON.stringify(data.result, null, 2);
  (data.preview || []).forEach((b64, i) => {
    const img = document.createElement('img');
    img.src = 'data:image/png;base64,' + b64;
    img.alt = 'Annotated page ' + (i+1);
    preview.appendChild(img);
  });
});
