const menu=document.querySelector('select');
function show(){
 let count=0;
 for(const item of document.querySelectorAll('article')){
  item.hidden=!!menu.value && item.dataset.kind!==menu.value;
  if(!item.hidden)count++;
 }
 document.querySelector('output').textContent=count+' objects';
}
menu.addEventListener('change',show);
show();