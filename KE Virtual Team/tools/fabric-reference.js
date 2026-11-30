'use strict';
VT.get('schema').then(s => { document.getElementById('schema').textContent = JSON.stringify(s, null, 2); })
  .catch(e => { document.getElementById('schema').textContent = e.message; });
