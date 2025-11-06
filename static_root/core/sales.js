function getCookie(name){
  let v=null;
  if(document.cookie&&document.cookie!==''){
    const c=document.cookie.split(';');
    for(let i=0;i<c.length;i++){
      const x=c[i].trim();
      if(x.substring(0,name.length+1)===(name+'=')){
        v=decodeURIComponent(x.substring(name.length+1)); break;
      }
    }
  }
  return v;
}
const csrftoken = getCookie('csrftoken');

async function addToCart(productoId, btn){
  const qtyInput = btn.parentElement.querySelector('.qty-input');
  const cantidad = qtyInput?parseInt(qtyInput.value||'1'):1;
  const form = new FormData();
  form.append('producto_id', productoId);
  form.append('cantidad', cantidad);
  const r = await fetch('/ventas/add/', {method:'POST', headers:{'X-CSRFToken': csrftoken}, body: form});
  const d = await r.json();
  if(d.ok){ location.reload(); } else { alert(d.error || 'Error al agregar'); }
}

async function updateQty(id, cantidad){
  const form = new FormData();
  form.append('cantidad', cantidad);
  const r = await fetch(`/ventas/update/${id}/`, {method:'POST', headers:{'X-CSRFToken': csrftoken}, body: form});
  const d = await r.json();
  if(d.ok){
    const s = document.getElementById(`subtotal-${id}`);
    if(s){ s.innerText = `$${Number(d.subtotal).toFixed(2)}`; }
    const t = document.getElementById('venta-total');
    if(t){ t.innerText = `$${Number(d.venta_total).toFixed(2)}`; }
  } else { alert(d.error || 'Error al actualizar'); }
}

async function removeItem(id){
  const r = await fetch(`/ventas/remove/${id}/`, {method:'POST', headers:{'X-CSRFToken': csrftoken}});
  const d = await r.json();
  if(d.ok){
    const row = document.getElementById(`row-${id}`); if(row) row.remove();
    const t = document.getElementById('venta-total'); if(t){ t.innerText = `$${Number(d.venta_total).toFixed(2)}`; }
    if(!document.querySelector('#cart-body tr')){
      const tb = document.getElementById('cart-body');
      const tr = document.createElement('tr');
      tr.innerHTML = '<td colspan="5" class="text-center text-muted">Sin productos</td>';
      tb.appendChild(tr);
    }
  } else { alert(d.error || 'Error al eliminar'); }
}

async function saveCliente(ev){
  ev.preventDefault();
  const fd = new FormData(ev.target);
  const r = await fetch('/ventas/cliente/', {method:'POST', headers:{'X-CSRFToken': csrftoken}, body: fd});
  const d = await r.json();
  if(d.ok){
    const btn = ev.target.querySelector('button');
    const o = btn.innerText; btn.innerText='Guardado ✓';
    setTimeout(()=>btn.innerText=o,1200);
  } else {
    alert('Revisa los datos del cliente / pago');
  }
}
