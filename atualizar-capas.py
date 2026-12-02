"""Acrescenta a recuperação de capa à prévia durante a publicação."""
from pathlib import Path
import sys

page = Path(sys.argv[1])
html = page.read_text(encoding="utf-8")
anchor = "if(clipCloud.publisher)row.appendChild(remove);\nbody.appendChild(row);card.appendChild(body);"
replacement = """if(clipCloud.publisher)row.appendChild(remove);
body.appendChild(row);
if(clipCloud.publisher && clipCloud.user && !c.thumbnail_url){
 const coverButton=mkBtn("Buscar capa na Twitch","cc-btn");
 const coverNotice=mkEl("p","cc-sub","");
 coverNotice.setAttribute("role","status");
 coverButton.onclick=async function(){
  const db=clipCloud.client, account=clipCloud.user?.id;
  if(!db||!account||!clipCloud.publisher)return;
  coverButton.disabled=true;
  coverNotice.textContent="Buscando a capa…";
  try{
   const {data,error}=await db.functions.invoke("thg-twitch",{
    body:{type:"thumbnail",clipId:String(c.id)}
   });
   if(clipCloud.user?.id!==account || clipCloud.client!==db)return;
   if(error){
    coverNotice.textContent=error.context?.status===401
     ? "Confira a sessão da Twitch e a verificação JWT legada da função."
     : "A busca falhou. Confira a função thg-twitch no Supabase.";
    return;
   }
   if(data?.saved===true){
    coverNotice.textContent="Capa salva. Atualizando o catálogo…";
    await loadClipCatalog();
   }else{
    coverNotice.textContent="A Twitch não devolveu uma capa ou este clipe foi cadastrado por outra conta.";
   }
  }catch{
   coverNotice.textContent="Não foi possível buscar a capa. Tente novamente.";
  }finally{
   coverButton.disabled=false;
  }
 };
 body.append(coverButton,coverNotice);
}
card.appendChild(body);"""
if html.count(anchor) != 1:
    raise SystemExit("Trecho dos cards não encontrado ou duplicado. A publicação foi interrompida.")
page.write_text(html.replace(anchor, replacement, 1), encoding="utf-8")
