"""Interface web do ARA 814: uma caixa de tipos de chumbo interativa."""

PAGINA = r"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 814 · Tipografia Criativa — caixa de tipos</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#17140f;color:#f3ead8;
font-family:Georgia,'Times New Roman',serif;padding:26px}
.caixa{max-width:1180px;margin:auto;background:linear-gradient(145deg,#5a4126,#3d2c19 60%,#2e2113);
border:6px solid #241809;border-radius:10px;padding:22px;
box-shadow:inset 0 0 0 3px #7a5a33,0 24px 60px #000a}
h1{margin:0;font-size:34px;letter-spacing:.5px}h1 span{color:#e0a458}
.sub{font-family:ui-monospace,Menlo,monospace;font-size:13px;color:#d8c39a;margin:6px 0 18px}
.mesa{display:grid;grid-template-columns:1.15fr .85fr;gap:22px}
@media(max-width:860px){.mesa{grid-template-columns:1fr}}
.gaveta{background:#2a1d0f;border:3px solid #1c1206;border-radius:6px;padding:14px;
box-shadow:inset 0 4px 14px #000c}
.gaveta h2,.prova h2{font-family:ui-monospace,Menlo,monospace;font-size:12px;
letter-spacing:3px;color:#e0a458;margin:0 0 12px;text-transform:uppercase}
.tipos{display:grid;grid-template-columns:repeat(9,1fr);gap:5px;margin-bottom:16px}
.tipo{background:linear-gradient(160deg,#8f8c84,#5d5a52 55%,#45423c);border:1px solid #2c2a26;
border-radius:3px;aspect-ratio:.78;display:flex;align-items:center;justify-content:center;
font-size:22px;font-weight:bold;color:#191713;box-shadow:inset 0 1px 0 #cfccc2,0 2px 3px #0009;
cursor:pointer;user-select:none}
.tipo:hover{filter:brightness(1.18)}.tipo:active{transform:translateY(2px)}
.tipo.pequeno{font-size:15px;color:#26231e}
label{display:block;font-family:ui-monospace,Menlo,monospace;font-size:12px;
letter-spacing:2px;color:#d8c39a;margin:12px 0 5px;text-transform:uppercase}
input,select,textarea{width:100%;background:#f3ead8;color:#211d18;border:2px solid #1c1206;
border-radius:4px;padding:10px;font:inherit;font-size:17px}
textarea{font-size:15px;min-height:64px}
.linha{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px}
button{margin-top:16px;background:#c8432b;color:#fff;border:2px solid #7c2413;border-radius:4px;
padding:12px 20px;font:inherit;font-weight:bold;font-size:17px;cursor:pointer;
box-shadow:0 4px 0 #7c2413}button:active{transform:translateY(3px);box-shadow:0 1px 0 #7c2413}
button.secundario{background:#3d2c19;color:#f3ead8;border-color:#1c1206;box-shadow:0 4px 0 #1c1206}
.prova{background:#efe6d0;border:3px solid #1c1206;border-radius:6px;padding:14px;color:#211d18}
.prova h2{color:#8a5a1d}
#poster svg{width:100%;height:auto;display:block;box-shadow:0 10px 28px #0007}
.ficha{font-family:ui-monospace,Menlo,monospace;font-size:13px;line-height:1.7;
background:#2a1d0f;color:#e8dcc0;border-radius:6px;padding:12px 14px;margin-top:14px;white-space:pre-wrap}
footer{font-family:ui-monospace,Menlo,monospace;font-size:12px;color:#c9b183;margin-top:16px}
</style></head><body>
<div class="caixa">
<h1>ARA 814 · Tipografia <span>Criativa</span></h1>
<p class="sub">caixa de tipos de chumbo — clique nos tipos para compor, a prova sai na hora · 127.0.0.1:8140 · local e privado</p>
<div class="mesa">
<section class="gaveta">
<h2>Gaveta de tipos — clique para compor o título</h2>
<div class="tipos" id="tipos"></div>
<label for="titulo">Título do pôster</label>
<input id="titulo" value="A tipografia respira" maxlength="90">
<label for="subtitulo">Subtítulo</label>
<textarea id="subtitulo">Fontes, lettering e pôsteres tipográficos compostos na grade, sem sair da sua máquina.</textarea>
<div class="linha">
<div><label for="tema">Tema</label><select id="tema">
<option value="chumbo">chumbo</option><option value="papel">papel</option>
<option value="azul">azul</option><option value="verde">verde</option></select></div>
<div><label for="alinhamento">Alinhamento</label><select id="alinhamento">
<option value="esquerda">esquerda</option><option value="centro">centro</option>
<option value="direita">direita</option></select></div>
<div><label for="razao">Escala</label><select id="razao">
<option value="1.25">maior terça 1,25</option><option value="1.333">quarta 1,333</option>
<option value="1.5" selected>quinta 1,5</option><option value="1.618">áurea 1,618</option></select></div>
</div>
<button id="compor">Compor e tirar a prova</button>
<button class="secundario" id="baixar">Baixar o pôster SVG</button>
<div class="ficha" id="ficha">compondo a primeira prova…</div>
</section>
<section class="prova">
<h2>Prova de prelo — pôster 800×1131</h2>
<div id="poster"></div>
</section>
</div>
<footer>escala modular · largura estimada por classe de glifo · quebra de linhas · pares tipográficos — tudo calculado nesta máquina, sem CDN e sem nuvem.</footer>
</div>
<script>
const letras="ABCDEFGHIJKLMNOPQRSTUVWXYZÁÉÍÓÚÂÊÔÃÕÇ0123456789.,:;!?-&";
const gaveta=document.getElementById('tipos'), titulo=document.getElementById('titulo');
for(const ch of letras){const d=document.createElement('div');
 d.className='tipo'+(ch>='0'&&ch<='9'?' pequeno':'');d.textContent=ch;d.title='compor '+ch;
 d.onclick=()=>{titulo.value=(titulo.value+ch).slice(0,90);compor();};gaveta.appendChild(d);}
let svgAtual='';
async function compor(){
 const corpo={titulo:titulo.value,subtitulo:document.getElementById('subtitulo').value,
  tema:document.getElementById('tema').value,
  alinhamento:document.getElementById('alinhamento').value,
  razao:parseFloat(document.getElementById('razao').value)};
 const r=await fetch('/api/poster',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify(corpo)});
 const d=await r.json();
 if(!r.ok){document.getElementById('ficha').textContent='Erro: '+d.erro;return;}
 svgAtual=d.svg;document.getElementById('poster').innerHTML=d.svg;
 const a=d.analise;
 document.getElementById('ficha').textContent=
  'palavra-herói: '+a.palavra_heroi+' ('+a.letras_heroi+' letras)\n'+
  'palavras: '+a.palavras+' · média de letras: '+String(a.media_letras_palavra).replace('.',',')+
  ' · sílabas ≈ '+a.silabas_estimadas+'\nritmo: '+a.ritmo+' · nível sugerido: '+a.nivel_sugerido+
  ' · razão '+String(a.razao_sugerida).replace('.',',')+'\nSVG: '+d.bytes+' bytes · 800×1131';
}
document.getElementById('compor').onclick=compor;
for(const id of ['tema','alinhamento','razao'])document.getElementById(id).onchange=compor;
let espera;titulo.oninput=()=>{clearTimeout(espera);espera=setTimeout(compor,350);};
document.getElementById('baixar').onclick=()=>{
 const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob([svgAtual],{type:'image/svg+xml'}));
 a.download='poster-ara814.svg';a.click();URL.revokeObjectURL(a.href);};
compor();
</script></body></html>
"""
