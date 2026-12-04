import streamlit as st
import streamlit.components.v1 as components
import os
import io
import re
import gc
import base64
import zipfile
import tempfile
import threading
import subprocess
import urllib.request
import urllib.parse
import html
from lxml import etree
import pdfkit
from PyPDF2 import PdfMerger
import pandas as pd
import time

# --- YOL AYARLARI ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMP_DIR = tempfile.gettempdir()
WK_DIR = os.path.join(TEMP_DIR, "wkhtmltox")
WK_PATH = os.path.join(WK_DIR, "bin", "wkhtmltopdf")
MAX_AUTO_DOWNLOAD_BYTES = 15 * 1024 * 1024 

TUM_SUNUCULAR = [
    ("fatura-2", "Sunucu 1", "https://fatura-2.streamlit.app"),
    ("fatura-3", "Sunucu 2", "https://fatura-3.streamlit.app"),
    ("fatura-4", "Sunucu 3", "https://fatura-4.streamlit.app"),
]

@st.cache_resource
def islem_kilidini_al():
    return threading.Semaphore(1)

ISLEM_KILIDI = islem_kilidini_al()

@st.cache_resource
def motoru_indir():
    if not os.path.exists(WK_PATH):
        tar_yolu = os.path.join(TEMP_DIR, "wk.tar.xz")
        for _ in range(3):
            try:
                urllib.request.urlretrieve("https://github.com/wkhtmltopdf/wkhtmltopdf/releases/download/0.12.4/wkhtmltox-0.12.4_linux-generic-amd64.tar.xz", tar_yolu)
                subprocess.run(["tar", "xf", tar_yolu, "-C", TEMP_DIR], check=True)
                subprocess.run(["chmod", "+x", WK_PATH], check=True)
                break
            except Exception:
                time.sleep(2)

try:
    motoru_indir()
except Exception:
    pass

st.set_page_config(page_title="E-Fatura Akıllı Asistan", page_icon="📄", layout="wide")

def aktif_sunucu_anahtari() -> str:
    try:
        headers = getattr(st.context, "headers", None) or {}
        birlesik = " ".join([
            str(headers.get("Host") or headers.get("host") or ""),
            str(headers.get("Origin") or headers.get("origin") or ""),
            str(headers.get("Referer") or headers.get("referer") or ""),
        ]).lower()
        for anahtar, _, _ in TUM_SUNUCULAR:
            if anahtar in birlesik:
                return anahtar
    except Exception:
        pass
    return "fatura-2"

def alternatif_sunucu_bilgisi():
    aktif = aktif_sunucu_anahtari()
    return [(ad, url) for anahtar, ad, url in TUM_SUNUCULAR if anahtar != aktif]

def tum_arsivleri_ac(klasor_yolu):
    bulundu = True
    while bulundu:
        bulundu = False
        for root_dir, dirs, files in os.walk(klasor_yolu):
            for file in files:
                dosya_yolu = os.path.join(root_dir, file)
                if file.lower().endswith('.zip'):
                    if zipfile.is_zipfile(dosya_yolu):
                        try:
                            with zipfile.ZipFile(dosya_yolu, 'r') as zip_ref:
                                zip_ref.extractall(root_dir)
                            os.remove(dosya_yolu)
                            bulundu = True
                        except Exception:
                            pass

def faturanin_tarihini_bul(xml_path):
    try:
        with open(xml_path, 'rb') as f:
            raw = f.read()

        if raw.startswith(b'\xef\xbb\xbf'):          
            icerik = raw[3:].decode('utf-8', errors='ignore')
        elif raw.startswith(b'\xff\xfe'):            
            icerik = raw.decode('utf-16-le', errors='ignore')
        elif raw.startswith(b'\xfe\xff'):            
            icerik = raw.decode('utf-16-be', errors='ignore')
        else:
            icerik = raw.decode('utf-8', errors='ignore')

        tarih_match = re.search(r'<(?:[\w.-]+:)?IssueDate\b[^>]*>([^<]+)</(?:[\w.-]+:)?IssueDate>', icerik)
        saat_match = re.search(r'<(?:[\w.-]+:)?IssueTime\b[^>]*>([^<]+)</(?:[\w.-]+:)?IssueTime>', icerik)

        tarih = tarih_match.group(1).strip() if tarih_match else "9999-99-99"
        saat  = saat_match.group(1).strip()  if saat_match  else "00:00:00"

        if re.match(r'^\d{2}[./-]\d{2}[./-]\d{4}$', tarih):
            p = re.split(r'[./-]', tarih)
            tarih = f"{p[2]}-{p[1]}-{p[0]}"

        return f"{tarih} {saat}"
    except Exception:
        return "9999-99-99 00:00:00"

def verileri_cikar(xml_path):
    try:
        with open(xml_path, 'rb') as f:
            raw_content = f.read()
        if raw_content.startswith(b'\xef\xbb\xbf'):
            raw_content = raw_content[3:]
            
        xml_parser = etree.XMLParser(recover=True, no_network=True, resolve_entities=False)
        tree = etree.fromstring(raw_content, parser=xml_parser)
        namespaces = {
            'cac': 'urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2',
            'cbc': 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2'
        }

        f_tarih = tree.findtext('.//cbc:IssueDate', namespaces=namespaces, default='')
        if f_tarih:
            parts = f_tarih.split('-')
            if len(parts) == 3:
                f_tarih = f"{parts[2]}.{parts[1]}.{parts[0]}"

        f_no = tree.findtext('.//cbc:ID', namespaces=namespaces, default='')

        firma_ismi = tree.findtext('.//cac:AccountingSupplierParty/cac:Party/cac:PartyName/cbc:Name', namespaces=namespaces, default='').strip()
        if not firma_ismi:
            first = tree.findtext('.//cac:AccountingSupplierParty/cac:Party/cac:Person/cbc:FirstName', namespaces=namespaces, default='').strip()
            last = tree.findtext('.//cac:AccountingSupplierParty/cac:Party/cac:Person/cbc:FamilyName', namespaces=namespaces, default='').strip()
            firma_ismi = f"{first} {last}".strip()

        vkn_tckn = tree.findtext('.//cac:AccountingSupplierParty/cac:Party/cac:PartyIdentification/cbc:ID', namespaces=namespaces, default='').strip()
        toplam = float(tree.findtext('.//cac:LegalMonetaryTotal/cbc:PayableAmount', namespaces=namespaces, default='0'))
        
        matrah1 = matrah10 = matrah20 = 0.0
        kdv1 = kdv10 = kdv20 = 0.0

        for tax_subtotal in tree.findall('./cac:TaxTotal/cac:TaxSubtotal', namespaces=namespaces):
            tax_code = tax_subtotal.findtext('.//cac:TaxScheme/cbc:TaxTypeCode', namespaces=namespaces, default='')
            if tax_code == '0015':
                percent = float(tax_subtotal.findtext('cbc:Percent', namespaces=namespaces, default='0'))
                taxable = float(tax_subtotal.findtext('cbc:TaxableAmount', namespaces=namespaces, default='0'))
                tax = float(tax_subtotal.findtext('cbc:TaxAmount', namespaces=namespaces, default='0'))

                if percent == 1.0:
                    matrah1 += taxable
                    kdv1 += tax
                elif percent == 10.0:
                    matrah10 += taxable
                    kdv10 += tax
                elif percent == 20.0:
                    matrah20 += taxable
                    kdv20 += tax

        bedel = matrah1 + matrah10 + matrah20
        kdv_toplam = kdv1 + kdv10 + kdv20

        fatura_dict = {
            'F.TARİH': f_tarih,
            'F.NO': f_no,
            'VKN/TCKN': vkn_tckn,
            'FİRMA İSMİ': firma_ismi,
            'BEDEL': round(bedel, 2),
            'KDV': round(kdv_toplam, 2),
            'TOPLAM': round(toplam, 2),
            'MATRAH1 ': round(matrah1, 2),
            'KDV1': round(kdv1, 2),
            'MATRAH10': round(matrah10, 2),
            'KDV10': round(kdv10, 2),
            'MATRAH20': round(matrah20, 2),
            'KDV20': round(kdv20, 2)
        }

        urun_listesi = []
        for line in tree.findall('.//cac:InvoiceLine', namespaces=namespaces):
            urun_kodu = line.findtext('.//cac:Item/cac:SellersItemIdentification/cbc:ID', namespaces=namespaces, default='').strip()
            urun_adi = line.findtext('.//cac:Item/cbc:Name', namespaces=namespaces, default='').strip()
            miktar = float(line.findtext('.//cbc:InvoicedQuantity', namespaces=namespaces, default='0'))
            birim_fiyat = float(line.findtext('.//cac:Price/cbc:PriceAmount', namespaces=namespaces, default='0'))
            iskonto = float(line.findtext('.//cac:AllowanceCharge/cbc:Amount', namespaces=namespaces, default='0'))
            kdv_orani = float(line.findtext('.//cac:TaxTotal/cac:TaxSubtotal/cbc:Percent', namespaces=namespaces, default='0'))
            tutar = float(line.findtext('.//cbc:LineExtensionAmount', namespaces=namespaces, default='0'))

            urun_listesi.append({
                'Fatura Tarihi': f_tarih,
                'Fatura No': f_no,
                'Satıcı VKN/TCKN': vkn_tckn,
                'Satıcı Firma': firma_ismi,
                'Ürün Kodu': urun_kodu,
                'Ürün Adı': urun_adi,
                'Miktar': round(miktar, 2),
                'Birim Fiyat': round(birim_fiyat, 4),
                'İskonto Tutarı': round(iskonto, 2),
                'KDV Oranı': f"%{int(kdv_orani)}",
                'KDV Hariç Tutar': round(tutar, 2)
            })

        return fatura_dict, urun_listesi
    except Exception:
        return None, []

def _xslt_coz(raw_text: str):
    if not raw_text:
        return None
    metin = raw_text.strip()
    if '<xsl:stylesheet' in metin or '<xsl:transform' in metin:
        return metin.encode('utf-8')
    try:
        decoded = base64.b64decode("".join(metin.split()), validate=False)
        if decoded.startswith(b'PK\x03\x04'):
            mem_zip = io.BytesIO(decoded)
            if zipfile.is_zipfile(mem_zip):
                with zipfile.ZipFile(mem_zip) as z:
                    for name in z.namelist():
                        content = z.read(name)
                        if b'<xsl:stylesheet' in content or b'<xsl:transform' in content:
                            return content
        elif b'<xsl:stylesheet' in decoded or b'<xsl:transform' in decoded:
            return decoded
    except Exception:
        pass
    return None

def _html_wkhtmltopdf_uyumlu_hale_getir(html_str: str, fatura_uuid: str, temp_assets: list) -> str:
    """
    wkhtmltopdf 0.12.4'ün ES6 JS (JsBarcode/QRCode) ve dev Base64 satırlarında çökmesini önler;
    #qrvalue verisinden gerçek karekod görseli üretir ve gömülü logoları geçici dosyaya aktarır.
    """
    # 1. #qrvalue içindeki JSON / doğrulama metnini yakala
    qr_payload = ""
    qr_match = re.search(r'<div[^>]*id=["\']qrvalue["\'][^>]*>(.*?)</div>', html_str, flags=re.IGNORECASE | re.DOTALL)
    if qr_match:
        qr_payload = re.sub(r'\s+', ' ', html.unescape(qr_match.group(1))).strip()
    if not qr_payload and fatura_uuid:
        qr_payload = f"https://earsivportal.efatura.gov.tr/intragrs/sorgula.jsp?ettn={fatura_uuid}"

    # 2. Kargo barkod değerini yakala
    barcode_val = ""
    bc_match = re.search(r'<div[^>]*id=["\']cargo-barcode-value["\'][^>]*>(.*?)</div>', html_str, flags=re.IGNORECASE | re.DOTALL)
    if bc_match:
        barcode_val = html.unescape(bc_match.group(1)).strip()

    # 3. wkhtmltopdf'i kilitleyen tüm <script> bloklarını temizle (ES6 JsBarcode vb. dahil)
    html_str = re.sub(r'<script\b[^>]*>.*?</script>', '', html_str, flags=re.IGNORECASE | re.DOTALL)

    # 4. #qrcode alanına gerçek karekod <img> yerleştir
    if qr_payload and re.search(r'<div[^>]*id=["\']qrcode["\'][^>]*>', html_str, flags=re.IGNORECASE):
        qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=140x140&data={urllib.parse.quote(qr_payload)}"
        qr_img_tag = f'<div id="qrcode"><img src="{qr_url}" style="width:140px;height:140px;" alt="QR" /></div>'
        html_str = re.sub(r'<div[^>]*id=["\']qrcode["\'][^>]*>.*?</div>', qr_img_tag, html_str, count=1, flags=re.IGNORECASE | re.DOTALL)

    # 5. Kargo barkodu varsa görsel ekle, yoksa boş svg'yi temizle
    if barcode_val:
        bc_url = f"https://bwipjs-api.metafloor.com/?bcid=code128&text={urllib.parse.quote(barcode_val)}&scale=2&height=12&includetext"
        html_str = re.sub(r'<svg[^>]*id=["\']barcode["\'][^>]*>.*?</svg>', f'<img src="{bc_url}" alt="Barcode" />', html_str, count=1, flags=re.IGNORECASE | re.DOTALL)

    # 6. Büyük data:image/...;base64,... görsellerini geçici dosyaya yaz (QtWebKit satır taşması önlemi)
    def base64_dosyaya_yaz(m):
        prefix, ext, b64_data = m.group(1), m.group(2).lower(), m.group(3)
        if ext == 'jpeg':
            ext = 'jpg'
        elif 'svg' in ext:
            ext = 'svg'
        try:
            raw_img = base64.b64decode("".join(b64_data.split()), validate=False)
            fd, img_path = tempfile.mkstemp(suffix=f".{ext}", dir=TEMP_DIR)
            os.close(fd)
            with open(img_path, 'wb') as f_img:
                f_img.write(raw_img)
            temp_assets.append(img_path)
            file_uri = "file:///" + img_path.replace("\\", "/").lstrip("/")
            return f'{prefix}{file_uri}'
        except Exception:
            return m.group(0)

    html_str = re.sub(
        r'(src=["\'])data:image/([a-zA-Z0-9+.-]+);base64,([A-Za-z0-9+/=\s]{512,})',
        base64_dosyaya_yaz,
        html_str,
        flags=re.IGNORECASE
    )

    # 7. Geçersiz body style sözdizimini (margin-left=0.6in -> margin-left:0.6in) düzelt
    html_str = re.sub(r'margin-(left|right|top|bottom)\s*=\s*', r'margin-\1:', html_str, flags=re.IGNORECASE)

    return html_str

def xml_to_pdf(xml_path, output_pdf_path, fallback_xslt_path=None, bim_xslt_path=None):
    temp_assets = []
    try:
        with open(xml_path, 'rb') as f:
            raw_content = f.read()
            
        if raw_content.startswith(b'\xef\xbb\xbf'):
            raw_content = raw_content[3:]
            
        is_bim = b'1750051846' in raw_content or b'earsivbimxslt' in raw_content
            
        raw_content = re.sub(br'<\?xml-stylesheet[^>]*\?>', b'', raw_content)
        xml_parser = etree.XMLParser(recover=True, no_network=True, resolve_entities=False)
        tree = etree.fromstring(raw_content, parser=xml_parser)
        del raw_content
        
        namespaces = {
            'cac': 'urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2',
            'cbc': 'urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2'
        }
        uuid_node = tree.find('.//cbc:UUID', namespaces)
        fatura_uuid = uuid_node.text.strip() if uuid_node is not None and uuid_node.text else ""

        xslt_content = None
        
        # 1. Öncelik: DocumentType='XSLT' veya filename='.xslt' olan AdditionalDocumentReference
        for ref in tree.findall('.//cac:AdditionalDocumentReference', namespaces):
            doc_type = (ref.findtext('cbc:DocumentType', default='', namespaces=namespaces) or '').strip().upper()
            obj = ref.find('.//cbc:EmbeddedDocumentBinaryObject', namespaces)
            if obj is not None and obj.text:
                fname = (obj.get('filename') or '').strip().lower()
                mime = (obj.get('mimeCode') or '').strip().lower()
                if 'XSLT' in doc_type or fname.endswith('.xslt') or 'xslt' in mime:
                    xslt_content = _xslt_coz(obj.text)
                    if xslt_content:
                        break

        # 2. Yöntem: Tüm EmbeddedDocumentBinaryObject etiketleri
        if not xslt_content:
            for obj in tree.findall('.//cbc:EmbeddedDocumentBinaryObject', namespaces):
                if obj.text:
                    xslt_content = _xslt_coz(obj.text)
                    if xslt_content:
                        break

        # 3. Yöntem: XML içindeki diğer uzun metin düğümleri
        if not xslt_content:
            for elem in tree.iter():
                if elem.text and len(elem.text.strip()) > 100:
                    xslt_content = _xslt_coz(elem.text)
                    if xslt_content:
                        break

        if not xslt_content and is_bim and bim_xslt_path and os.path.exists(bim_xslt_path):
            with open(bim_xslt_path, 'rb') as f_bim:
                xslt_content = f_bim.read()

        if not xslt_content and fallback_xslt_path and os.path.exists(fallback_xslt_path):
            with open(fallback_xslt_path, 'rb') as f_sablon:
                xslt_content = f_sablon.read()

        if not xslt_content:
            return False, "Şablon bulunamadı."

        xslt_parser = etree.XMLParser(recover=True, no_network=True, resolve_entities=False)

        def _seq_to_or(m):
            lhs = m.group(1)
            items = [x.strip() for x in m.group(2).split(',')]
            return "(" + " or ".join(f"{lhs}={item}" for item in items) + ")"

        def sablon_derle(content_bytes):
            xslt_str = content_bytes.decode('utf-8', errors='ignore').lstrip('\ufeff')
            xslt_str = re.sub(r'<\?xml.*?\?>', '', xslt_str)
            xslt_str = re.sub(r'(<xsl:(?:stylesheet|transform)[^>]*?\bversion\s*=\s*["\'])2\.0(["\'])', r'\g<1>1.0\g<2>', xslt_str)
            xslt_str = re.sub(r'<xsl:import[^>]+href=["\']https?://[^"\']+["\'][^>]*?/?>', '', xslt_str, flags=re.IGNORECASE)
            xslt_str = re.sub(r'<xsl:include[^>]+href=["\']https?://[^"\']+["\'][^>]*?/?>', '', xslt_str, flags=re.IGNORECASE)
            xslt_str = re.sub(
                r"([a-zA-Z0-9_:@/.\-\[\]]+)\s*=\s*\(\s*('[^']*'(?:\s*,\s*'[^']*')*)\s*\)",
                _seq_to_or,
                xslt_str
            )
            xslt_root = etree.fromstring(xslt_str.encode('utf-8'), parser=xslt_parser)
            return etree.XSLT(xslt_root)

        transform = None
        try:
            transform = sablon_derle(xslt_content)
        except Exception:
            transform = None
        
        if transform is None and fallback_xslt_path and os.path.exists(fallback_xslt_path):
            try:
                with open(fallback_xslt_path, 'rb') as f_sablon:
                    transform = sablon_derle(f_sablon.read())
            except Exception:
                pass

        if transform is None:
            return False, "Şablon derlenemedi."

        html_dom = transform(tree)
        html_str = str(html_dom)
        html_str = _html_wkhtmltopdf_uyumlu_hale_getir(html_str, fatura_uuid, temp_assets)
        
        def resim_indirici(match):
            full_tag = match.group(0)
            resim_url = match.group(1)
            try:
                if 'qr.sovostr.com/qr?data=' in resim_url:
                    if fatura_uuid:
                        dogrulama_linki = f"https://earsivportal.efatura.gov.tr/intragrs/sorgula.jsp?ettn={fatura_uuid}"
                    else:
                        dogrulama_linki = html.unescape(urllib.parse.unquote(resim_url.split('data=', 1)[-1]))
                    safe_data = urllib.parse.quote(dogrulama_linki)
                    hedef_url = f"https://api.qrserver.com/v1/create-qr-code/?size=110x110&data={safe_data}"
                    yeni_tag_format = '<img src="{yeni_src}" style="width: 110px; height: 110px;" alt="QR Code" align="right" />'
                else:
                    hedef_url = urllib.parse.quote(resim_url, safe=":/&?=%")
                    yeni_tag_format = full_tag.replace(resim_url, "{yeni_src}")
                    
                req = urllib.request.Request(hedef_url, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req, timeout=2) as response:
                    img_data = response.read()
                    
                ext = "png"
                if "jpeg" in resim_url.lower() or "jpg" in resim_url.lower():
                    ext = "jpeg"
                fd, img_path = tempfile.mkstemp(suffix=f".{ext}", dir=TEMP_DIR)
                os.close(fd)
                with open(img_path, 'wb') as f_img:
                    f_img.write(img_data)
                temp_assets.append(img_path)
                file_uri = "file:///" + img_path.replace("\\", "/").lstrip("/")
                return yeni_tag_format.format(yeni_src=file_uri)
            except Exception:
                return full_tag 

        html_str = re.sub(r'<img[^>]*?src=["\'](https?://[^"\']+)["\'][^>]*>', resim_indirici, html_str, flags=re.IGNORECASE)
        html_str = re.sub(r'href=["\']https?://[^"\']+\.css["\']', 'href=""', html_str, flags=re.IGNORECASE)
        
        config = pdfkit.configuration(wkhtmltopdf=WK_PATH)
        options = {
            'page-size': 'A4', 
            'encoding': "UTF-8", 
            'enable-local-file-access': "",
            'no-outline': None, 
            'quiet': '',
            'load-error-handling': 'ignore',
            'load-media-error-handling': 'ignore',
            'zoom': '0.85' 
        }
        
        uyari_notu = ""
        try:
            try:
                pdfkit.from_string(html_str, output_pdf_path, configuration=config, options=options)
            except IOError as e:
                if not (os.path.exists(output_pdf_path) and os.path.getsize(output_pdf_path) > 10):
                    raise e
        except Exception as wk_err:
            if fallback_xslt_path and os.path.exists(fallback_xslt_path):
                with open(fallback_xslt_path, 'rb') as f_sablon:
                    transform_yedek = sablon_derle(f_sablon.read())
                    html_str_yedek = str(transform_yedek(tree))
                    html_str_yedek = re.sub(r'<img[^>]*?src=["\'](https?://[^"\']+)["\'][^>]*>', resim_indirici, html_str_yedek, flags=re.IGNORECASE)
                    pdfkit.from_string(html_str_yedek, output_pdf_path, configuration=config, options=options)
                    uyari_notu = f"Orijinal şablon PDF motorunda hata verdiği için yedek şablon kullanıldı ({wk_err})"
            else:
                return False, f"PDF Motoru çöktü: {wk_err}"
        
        if not os.path.exists(output_pdf_path) or os.path.getsize(output_pdf_path) < 10:
            return False, "PDF dosyası fiziksel olarak oluşturulamadı."
            
        return True, uyari_notu
    except Exception as e:
        return False, f"Teknik Hata: {str(e)}"
    finally:
        for asset_path in temp_assets:
            try:
                if os.path.exists(asset_path):
                    os.remove(asset_path)
            except Exception:
                pass

# ==========================================
# ANA EKRAN YÜZÜ
# ==========================================
st.title("🚀 E-Fatura Toplu İşlem & Dönüştürücü")
st.markdown("XML faturalarınızı veya faturaları içeren ZIP arşivlerini buraya yükleyin. İşlem tamamlandığında **4 farklı dosya türü** hemen aşağıda belirecektir.")

alternatifler = alternatif_sunucu_bilgisi()
sunucu_linkleri_md = " | ".join([f"[{ad}]({url})" for ad, url in alternatifler])
st.info(f"⚡ **Yoğunluk varsa bekleyin ya da alternatif sunuculara geçiş yapın:** {sunucu_linkleri_md}")

if "son_yukleme_imzasi" not in st.session_state:
    st.session_state.son_yukleme_imzasi = None

uploaded_files = st.file_uploader("Fatura Arşivlerinizi Seçin (XML/ZIP)", accept_multiple_files=True, type=['xml', 'zip'])

guncel_imza = tuple((f.name, f.size) for f in uploaded_files) if uploaded_files else None
yeni_dosya_yuklendi = bool(guncel_imza) and (guncel_imza != st.session_state.son_yukleme_imzasi)

buton_basildi = st.button("Faturaları Çevir & Dönüştür", type="primary")

if yeni_dosya_yuklendi:
    st.session_state.son_yukleme_imzasi = guncel_imza

oto_tetikle = yeni_dosya_yuklendi or buton_basildi

if oto_tetikle:
    if not uploaded_files:
        st.warning("Lütfen işlem yapmadan önce dosya yükleyin.")
    else:
        durum_metni = st.empty()
        ilerleme_cubugu = st.progress(0)

        if not ISLEM_KILIDI.acquire(blocking=False):
            durum_metni.warning(
                f"⏳ Yoğunluk var; bekleyin ya da alternatif sunuculara geçiş yapın: {sunucu_linkleri_md}"
            )
            ISLEM_KILIDI.acquire()

        try:
            durum_metni.info("Dosya yüklendi, arşivler açılıyor ve XML dosyaları taranıyor...")

            with tempfile.TemporaryDirectory() as work_dir:
                xml_dosyalari = []
                
                for uploaded_file in uploaded_files:
                    hedef_yol = os.path.join(work_dir, uploaded_file.name)
                    with open(hedef_yol, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                
                tum_arsivleri_ac(work_dir)

                for root, _, files in os.walk(work_dir):
                    for file in files:
                        tam_yol = os.path.join(root, file)
                        if file.lower().endswith('.xml'):
                            if tam_yol not in xml_dosyalari:
                                xml_dosyalari.append(tam_yol)
                        elif not file.lower().endswith(('.pdf', '.html', '.htm', '.xslt', '.png', '.jpg')):
                            try:
                                with open(tam_yol, 'rb') as tf:
                                    head = tf.read(250)
                                    if b'<?xml' in head or b'<Invoice' in head:
                                        if tam_yol not in xml_dosyalari:
                                            xml_dosyalari.append(tam_yol)
                            except Exception:
                                pass

                if not xml_dosyalari:
                    ilerleme_cubugu.empty()
                    durum_metni.empty()
                    st.error("Yüklenen dosyaların içinde geçerli bir XML bulunamadı.")
                else:
                    xml_dosyalari.sort(key=lambda x: faturanin_tarihini_bul(x))
                    toplam_fatura = len(xml_dosyalari)
                    
                    merger = PdfMerger()
                    basarili_sayisi = 0
                    basarisiz_sayisi = 0
                    hata_loglari = []
                    
                    fatura_listesi = []
                    urun_listesi = []
                    
                    varsayilan_sablon = os.path.join(BASE_DIR, "sablon.xslt")
                    bim_sablon = os.path.join(BASE_DIR, "bim_sablon.xslt")
                    
                    for idx, xml_yol in enumerate(xml_dosyalari):
                        durum_metni.info(f"Fatura işleniyor: {idx + 1} / {toplam_fatura} ({os.path.basename(xml_yol)})")
                        fatura_verisi, urunler = verileri_cikar(xml_yol)
                        if fatura_verisi: fatura_listesi.append(fatura_verisi)
                        if urunler: urun_listesi.extend(urunler)

                        pdf_cikti = os.path.join(work_dir, f"fatura_{idx}.pdf")
                        basarili_mi, hata_mesaji = xml_to_pdf(xml_yol, pdf_cikti, fallback_xslt_path=varsayilan_sablon, bim_xslt_path=bim_sablon)
                        
                        if basarili_mi:
                            merger.append(pdf_cikti)
                            basarili_sayisi += 1
                            if hata_mesaji:
                                hata_loglari.append(f"Fatura ({os.path.basename(xml_yol)}): {hata_mesaji}")
                        else:
                            basarisiz_sayisi += 1
                            hata_loglari.append(f"Fatura ({os.path.basename(xml_yol)}): {hata_mesaji}")

                        try:
                            os.remove(xml_yol)
                        except Exception:
                            pass
                        if idx % 15 == 0:
                            gc.collect()
                        ilerleme_cubugu.progress(min((idx + 1) / toplam_fatura, 1.0))
                    
                    ilerleme_cubugu.empty()

                    if basarili_sayisi > 0:
                        durum_metni.info("Birleştirilmiş PDF, CSV ve Excel dosyaları hazırlanıyor...")
                        st.success(f"✅ İşlem Tamamlandı! {basarili_sayisi} adet fatura dönüştürüldü.")
                        st.markdown("---")
                        
                        col1, col2 = st.columns(2)
                        col3, col4 = st.columns(2)
                        
                        final_pdf_yolu = os.path.join(work_dir, "BIRLESTIRILMIS_FATURALAR.pdf")
                        merger.write(final_pdf_yolu)
                        merger.close()
                        with open(final_pdf_yolu, "rb") as pdf_file:
                            PDFbyte = pdf_file.read()
                        try:
                            os.remove(final_pdf_yolu)
                        except Exception:
                            pass
                            
                        if len(PDFbyte) <= MAX_AUTO_DOWNLOAD_BYTES:
                            blob_b64 = base64.b64encode(PDFbyte).decode()
                            js_kodu = f"""
                            <script>
                                (function() {{
                                    const targetDoc = window.parent ? window.parent.document : document;
                                    const byteCharacters = atob("{blob_b64}");
                                    const byteNumbers = new Array(byteCharacters.length);
                                    for (let i = 0; i < byteCharacters.length; i++) {{
                                        byteNumbers[i] = byteCharacters.charCodeAt(i);
                                    }}
                                    const byteArray = new Uint8Array(byteNumbers);
                                    const blob = new Blob([byteArray], {{type: "application/pdf"}});
                                    const url = (window.parent || window).URL.createObjectURL(blob);
                                    const a = targetDoc.createElement("a");
                                    a.href = url;
                                    a.download = "BIRLESTIRILMIS_FATURALAR.pdf";
                                    targetDoc.body.appendChild(a);
                                    a.click();
                                    targetDoc.body.removeChild(a);
                                    setTimeout(() => (window.parent || window).URL.revokeObjectURL(url), 2000);
                                }})();
                            </script>
                            """
                            components.html(js_kodu, height=0)
                            del blob_b64
                        else:
                            st.info("Birleştirilmiş PDF 15 MB'tan büyük olduğu için tarayıcıyı kilitlememek adına otomatik indirilmedi; aşağıdaki **1. Birleştirilmiş PDF İndir** butonundan indirebilirsiniz.")
                        
                        with col1:
                            st.download_button(
                                label="📄 1. Birleştirilmiş PDF İndir",
                                data=PDFbyte,
                                file_name="BIRLESTIRILMIS_FATURALAR.pdf",
                                mime="application/pdf",
                                use_container_width=True
                            )
                        
                        if fatura_listesi:
                            df_fatura = pd.DataFrame(fatura_listesi)
                            
                            luca_cols = ['F.TARİH', 'F.NO', 'FİRMA İSMİ', 'BEDEL', 'KDV', 'TOPLAM', 'MATRAH1 ', 'KDV1', 'MATRAH10', 'KDV10', 'MATRAH20', 'KDV20']
                            df_csv = df_fatura[luca_cols]
                            csv_data = df_csv.to_csv(index=False, sep=';', decimal=',').encode('cp1254', errors='replace')
                            with col2:
                                st.download_button(
                                    label="📑 2. Luca CSV Aktarım",
                                    data=csv_data,
                                    file_name="LUCA_AKTARIM.csv",
                                    mime="text/csv",
                                    use_container_width=True
                                )

                            io_fatura = io.BytesIO()
                            df_fatura.to_excel(io_fatura, index=False, engine='openpyxl', sheet_name='Faturalar')
                            io_fatura.seek(0)
                            with col3:
                                st.download_button(
                                    label="📊 3. Fatura Excel Listesi",
                                    data=io_fatura,
                                    file_name="FATURA_LISTESI.xlsx",
                                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                    use_container_width=True
                                )
                                
                            if urun_listesi:
                                df_urun = pd.DataFrame(urun_listesi)
                                io_urun = io.BytesIO()
                                df_urun.to_excel(io_urun, index=False, engine='openpyxl', sheet_name='Ürünler')
                                io_urun.seek(0)
                                with col4:
                                    st.download_button(
                                        label="📦 4. Ürün Excel Listesi",
                                        data=io_urun,
                                        file_name="URUN_LISTESI.xlsx",
                                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                        use_container_width=True
                                    )
                        gc.collect()
                        durum_metni.empty()
                        
                        st.markdown("---")
                        if basarisiz_sayisi > 0 or hata_loglari:
                            st.info(f"Not: {basarisiz_sayisi} adet fatura atlandı, {len(hata_loglari)} kayıt notu var.")
                            with st.expander("⚠️ Hata / Şablon Detaylarını Görmek İçin Tıklayın"):
                                for log in hata_loglari:
                                    st.write(log)
                    else:
                        durum_metni.empty()
                        st.error("Hiçbir fatura dönüştürülemedi.")
                        for log in hata_loglari:
                            st.error(log)
        finally:
            ISLEM_KILIDI.release()

st.markdown("---")
st.caption(f"Alternatif sunucular: {sunucu_linkleri_md} | Güvenlik Notu: Yüklenen tüm faturalar ve oluşturulan belgeler, işlem biter bitmez sunucudan kalıcı olarak silinir.")
