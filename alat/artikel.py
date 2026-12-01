"""Artikel properti: alat/artikel/*.md -> halaman statis + artikel/index.html + artikel/daftar.json.
   python alat/artikel.py      (lalu python alat/bangun-statis.py --listing-saja untuk sitemap)
Kepala berkas: judul, jalur, terbit, ringkas, sampul, kelompok. URL artikel lama (pindahan Blogger) TIDAK BOLEH diubah.
Sampul: konten/sampul-artikel/<sampul>.png (dibuat konten/sampul-artikel.cjs) -> assets/img/artikel/*.webp + .jpg"""
import importlib.util, json, os, re, sys
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sp = importlib.util.spec_from_file_location('bangun', os.path.join(A, 'alat', 'bangun-statis.py')); B = importlib.util.module_from_spec(sp); sp.loader.exec_module(B)
e, DOMAIN = B.e, B.DOMAIN
DIUBAH = '2026-12-01'          # ganti setiap kali isi artikel diperiksa ulang
BULAN = 'Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember'.split()
tgl = lambda s: f"{int(s[8:10])} {BULAN[int(s[5:7]) - 1]} {s[:4]}"


def baris(t, akar):
    t = e(t).replace('&#x27;', "'").replace('&quot;', '"')
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    def taut(m):
        h = m.group(2)
        return f'<a href="{akar + h[1:]}">{m.group(1)}</a>' if h.startswith('/') else f'<a href="{h}" target="_blank" rel="noopener">{m.group(1)}</a>'
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', taut, t)


def ke_html(md, akar):
    o, isi = [], md.strip().split('\n'); i = 0
    while i < len(isi):
        b = isi[i].rstrip()
        if not b: i += 1; continue
        if b.startswith('### '): o.append(f'<h3>{baris(b[4:], akar)}</h3>'); i += 1
        elif b.startswith('## '): o.append(f'<h2>{baris(b[3:], akar)}</h2>'); i += 1
        elif b.startswith('|'):
            r = []
            while i < len(isi) and isi[i].startswith('|'): r.append([c.strip() for c in isi[i].strip().strip('|').split('|')]); i += 1
            n = len(r[0]); r = [x + [''] * (n - len(x)) for x in r]
            o.append('<div class="tabel-artikel"><table><thead><tr>' + ''.join(f'<th>{baris(c, akar)}</th>' for c in r[0]) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td>{baris(c, akar)}</td>' for c in x) + '</tr>' for x in r[1:]) + '</tbody></table></div>')
        elif b.startswith('> '):
            k = []
            while i < len(isi) and isi[i].startswith('> '): k.append(isi[i][2:].strip()); i += 1
            o.append(f'<blockquote><p>{baris(" ".join(k), akar)}</p></blockquote>')
        elif re.match(r'(- |\d+\. )', b):
            jenis, k = ('ul' if b.startswith('- ') else 'ol'), []
            while i < len(isi) and re.match(r'- ' if jenis == 'ul' else r'\d+\. ', isi[i]): k.append(re.sub(r'^(- |\d+\. )', '', isi[i].strip())); i += 1
            o.append(f'<{jenis}>' + ''.join(f'<li>{baris(x, akar)}</li>' for x in k) + f'</{jenis}>')
        else: o.append(f'<p>{baris(b, akar)}</p>'); i += 1
    return '\n'.join(o)


def sampul(nama):
    from PIL import Image
    s = os.path.join(A, 'konten', 'sampul-artikel', nama + '.png'); t = os.path.join(A, 'assets', 'img', 'artikel', nama)
    if os.path.exists(s):
        im = Image.open(s).convert('RGB'); im.save(t + '.webp', 'WEBP', quality=84, method=6); im.resize((1200, 675), Image.LANCZOS).save(t + '.jpg', 'JPEG', quality=85, optimize=True, progressive=True)
    return '/assets/img/artikel/' + nama


D = os.path.join(A, 'alat', 'artikel'); semua = []
for f in sorted(os.listdir(D)):
    if not f.endswith('.md'): continue
    kepala, isi = open(os.path.join(D, f), encoding='utf-8').read().split('\n\n', 1)
    semua.append({**dict(b.split(': ', 1) for b in kepala.split('\n')), 'isi': isi})
daftar = []
for a in semua:
    jalur, dalam = a['jalur'], a['jalur'].count('/') - 1; akar = '../' * dalam
    badan = ke_html(a['isi'], akar); kata = len(B.teks_polos(badan).split()); g = sampul(a['sampul']); wkt = max(1, round(kata / 200))
    terkait = [x for x in semua if x is not a and x['kelompok'] == a['kelompok']]; terkait = (terkait + [x for x in semua if x is not a and x not in terkait])[:3]
    ld = [{'@context': 'https://schema.org', '@type': 'Article', 'headline': a['judul'], 'description': a['ringkas'], 'datePublished': a['terbit'], 'dateModified': DIUBAH, 'inLanguage': 'id-ID', 'wordCount': kata, 'image': DOMAIN + g + '.jpg',
           'author': {'@type': 'Organization', 'name': 'Sewain Property Agency', 'url': DOMAIN + '/p/profile-tim.html'}, 'publisher': {'@type': 'Organization', 'name': 'Sewain Property Agency', 'logo': {'@type': 'ImageObject', 'url': DOMAIN + '/assets/img/ikon-512.png'}}, 'mainEntityOfPage': DOMAIN + jalur},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Beranda', 'item': DOMAIN + '/'}, {'@type': 'ListItem', 'position': 2, 'name': 'Artikel', 'item': DOMAIN + '/artikel/'}, {'@type': 'ListItem', 'position': 3, 'name': a['judul']}]}]
    kartu = '\n'.join(f'''      <a class="kartu-artikel" href="{akar}{x['jalur'][1:]}"><figure><img src="{akar}assets/img/artikel/{x['sampul']}.webp" alt="" loading="lazy" width="1400" height="788"></figure><div><h3>{e(x['judul'])}</h3></div></a>''' for x in terkait)
    hal = f'''<main class="wadah">
  <article class="artikel">
    <nav class="remah" aria-label="Lokasi halaman"><a href="{akar}">Beranda</a> / <a href="{akar}artikel/">Artikel</a></nav>
    <h1>{e(a['judul'])}</h1>
    <p class="meta">Terbit <time datetime="{a['terbit']}">{tgl(a['terbit'])}</time> · Diperiksa <time datetime="{DIUBAH}">{tgl(DIUBAH)}</time> · {wkt} menit membaca</p>
    <img src="{akar}{g[1:]}.webp" alt="{e(a['judul'])}" width="1400" height="788" class="sampul-artikel">
    <div class="artikel-isi">
{badan}
<p class="catatan-artikel">Artikel ini informasi umum, berlaku menurut peraturan dan data yang kami baca sampai {tgl(DIUBAH)}. Untuk keputusan dengan nilai besar atau sengketa yang sedang berjalan, mintalah pendapat notaris, PPAT, atau advokat.</p>
    </div>
    <aside class="artikel-ajak">
      <p><b>Sedang mencari toko, ruko, atau rumah?</b><br>Lihat properti yang sedang ditawarkan Sewain di Bali dan NTB, atau jadwalkan konsultasi.</p>
      <div style="display:flex;gap:10px;flex-wrap:wrap"><a class="tombol tombol--terang" href="{akar}properti/">Lihat properti</a><a class="tombol tombol--garis" style="color:var(--krem);border-color:rgba(243,239,228,.4)" href="{akar}konsultasi/">Jadwalkan konsultasi</a></div>
    </aside>
    <section class="artikel-terkait"><h2>Artikel terkait</h2><div class="grid-artikel">
{kartu}
    </div></section>
  </article>
</main>'''
    B.tulis(jalur.lstrip('/'), B.halaman(judul=a['judul'] + ' — Sewain', deskripsi=a['ringkas'], kanonik=DOMAIN + jalur, kedalaman=dalam, isi=hal, gambar=DOMAIN + g + '.jpg', jenis='article',
            kepala_tambahan=''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in ld), body_attr=' data-halaman="artikel"'))
    daftar.append({'judul': a['judul'], 'jalur': jalur, 'tanggal': a['terbit'], 'diubah': DIUBAH, 'ringkas': a['ringkas'], 'gambar': g[1:] + '.webp', 'kelompok': a['kelompok']})
    print(kata, 'kata', jalur, '| judul', len(a['judul']), '| ringkas', len(a['ringkas']))
urut = sorted(daftar, key=lambda a: a['tanggal'], reverse=True)
B.tulis('artikel/daftar.json', json.dumps({'artikel': urut}, ensure_ascii=False, indent=1))
bagian = ''
for k, j in (('Sewa', 'Menyewa toko, ruko, rumah, dan tanah'), ('Beli', 'Membeli tanah dan rumah'), ('Usaha', 'Memilih usaha dan lokasi')):
    kartu = '\n'.join(f'''      <a class="kartu-artikel" href="../{a['jalur'][1:]}"><figure><img src="../{a['gambar']}" alt="" loading="lazy" width="1400" height="788"></figure><div><h3>{e(a['judul'])}</h3><p>{e(a['ringkas'])}</p></div></a>''' for a in daftar if a['kelompok'] == k)
    bagian += f'''  <section class="bagian" style="padding-top:28px;padding-bottom:12px"><div class="wadah"><h2 class="judul-3" style="margin:0 0 18px">{j}</h2><div class="grid-artikel">
{kartu}
  </div></div></section>
'''
B.tulis('artikel/index.html', B.halaman(judul='Artikel Properti Bali: Sewa, Jual Beli, dan Aturannya — Sewain', deskripsi='Dua belas panduan menyewa dan membeli properti di Bali, dengan dasar hukum, data, contoh hitungan, dan daftar periksa.', kanonik=DOMAIN + '/artikel/', kedalaman=1, body_attr=' data-halaman="artikel"', isi=f'''<main>
  <section class="halaman-kepala"><div class="wadah">
    <p class="alis">Artikel</p>
    <h1 class="judul-1">Panduan sewa &amp; jual-beli properti</h1>
    <p class="lead">Dasar hukum, data, contoh hitungan, dan daftar periksa sebelum menyewa tempat usaha atau membeli properti di Bali dan NTB.</p>
  </div></section>
{bagian}</main>'''))
print(len(daftar), 'artikel')
