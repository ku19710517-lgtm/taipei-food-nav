# -*- coding: utf-8 -*-
"""Patch build.py: add geolocation-based nearby sorting to food nav.
All replacement strings use ASCII-safe escapes to avoid surrogate issues."""
import io

PATH = r'C:\Users\KSACLab\.openclaw\workspace\taipei_food_nav\build.py'
src = io.open(PATH, encoding='utf-8').read()
assert len(src) > 1000, "build.py too short"

# ---- 1. Add data-lat/data-lng to card article ----
old_card = (
    "    return (\n"
    "        '<article class=\"card\" data-cat=\"%s\" data-r=\"%.1f\" data-region=\"%s\" '\n"
    "        'data-t=\"%s\">'"
)
new_card = (
    "    lat = rec.get(\"lat\")\n"
    "    lng = rec.get(\"lng\")\n"
    "    latlng = ' data-lat=\"%s\" data-lng=\"%s\"' % (lat, lng) if (lat is not None and lng is not None) else ''\n"
    "    return (\n"
    "        '<article class=\"card\" data-cat=\"%s\" data-r=\"%.1f\" data-region=\"%s\" '\n"
    "        'data-t=\"%s\"%s>'"
)
assert old_card in src, "card pattern not found"
src = src.replace(old_card, new_card)

# fix the format tuple: add latlng after search_txt
old_fmt = (
    "    ) % (rec[\"cat\"], rec[\"r\"], html.escape(rec.get(\"region\", \"\")),\n"
    "         html.escape(search_txt),"
)
new_fmt = (
    "    ) % (rec[\"cat\"], rec[\"r\"], html.escape(rec.get(\"region\", \"\")),\n"
    "         html.escape(search_txt), latlng,"
)
assert old_fmt in src, "fmt pattern not found"
src = src.replace(old_fmt, new_fmt)

# ---- 2. Add geolocation JS before </script> ----
old_script_end = "Q.addEventListener('input',apply);\n</script>"
new_script_end = """Q.addEventListener('input',apply);

// ---- Geolocation: sort by distance ----
let userLat=null, userLng=null, geoOn=false;
const geoBtn=document.getElementById('geoBtn');
const geoStatus=document.getElementById('geoStatus');
function haversine(lat1,lon1,lat2,lon2){
  const R=6371,d2r=Math.PI/180;
  const dLat=(lat2-lat1)*d2r,dLon=(lon2-lon1)*d2r;
  const a=Math.sin(dLat/2)**2+Math.cos(lat1*d2r)*Math.cos(lat2*d2r)*Math.sin(dLon/2)**2;
  return R*2*Math.atan2(Math.sqrt(a),Math.sqrt(1-a));
}
function applyGeo(){
  if(!geoOn||userLat===null)return;
  cards.forEach(c=>{
    const clat=parseFloat(c.dataset.lat), clng=parseFloat(c.dataset.lng);
    if(!isNaN(clat)&&!isNaN(clng)){
      c.dataset.dist=haversine(userLat,userLng,clat,clng).toFixed(1);
    } else { c.dataset.dist='9999'; }
  });
  secs.forEach(s=>{
    const grid=s.querySelector('.grid');
    if(!grid)return;
    const cs=[...grid.querySelectorAll('.card')];
    cs.sort((a,b)=>parseFloat(a.dataset.dist||9999)-parseFloat(b.dataset.dist||9999));
    cs.forEach(c=>grid.appendChild(c));
  });
  cards.forEach(c=>{
    const d=c.dataset.dist;
    let badge=c.querySelector('.distBadge');
    if(d&&d!=='9999'){
      if(!badge){badge=document.createElement('span');badge.className='distBadge';c.querySelector('.rwrap').appendChild(badge);}
      badge.textContent=d+' km';
    } else if(badge){badge.remove();}
  });
  apply();
}
if(geoBtn){
  geoBtn.addEventListener('click',()=>{
    if(!navigator.geolocation){geoStatus.textContent='Browser not supported';return;}
    geoStatus.textContent='Locating...';
    navigator.geolocation.getCurrentPosition(pos=>{
      userLat=pos.coords.latitude;userLng=pos.coords.longitude;geoOn=true;
      geoStatus.textContent='\\u{1F4CD} '+userLat.toFixed(4)+', '+userLng.toFixed(4);
      geoBtn.textContent='\\u{1F504} Re-locate';
      applyGeo();
    },err=>{
      geoStatus.textContent='Locate failed: '+err.message;
    },{enableHighAccuracy:true,timeout:10000});
  });
}
</script>"""
assert old_script_end in src, "script end not found"
src = src.replace(old_script_end, new_script_end)

# ---- 3. Add geo button + status in searchbox ----
j = src.find('<input id="q"')
k = src.find('>', j)
old_searchbox = src[j:k+1]
new_searchbox = ('<div style="display:flex;gap:8px;align-items:center">\n'
                 + old_searchbox.replace('">', '" style="flex:1">') + '\n'
                 '<button id="geoBtn" class="tab" style="white-space:nowrap">\\u{1F4CD} Nearby Food</button>\n'
                 '<span id="geoStatus" style="font-size:12px;color:var(--tx2)"></span>\n'
                 '</div>')
assert old_searchbox in src, "searchbox not found"
src = src.replace(old_searchbox, new_searchbox)

# ---- 4. Add .distBadge CSS ----
old_css_end = '.hidden{display:none!important}'
new_css_end = '.hidden{display:none!important}\n.distBadge{font-size:11px;color:var(--acc2);font-weight:700;margin-left:6px}'
assert old_css_end in src, "css end not found"
src = src.replace(old_css_end, new_css_end)

io.open(PATH, 'w', encoding='utf-8').write(src)
print("PATCH OK, new len:", len(src))