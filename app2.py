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
import traceback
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
MAX_AUTO_DOWNLOAD_BYTES = 15 * 1024 * 1024  # 15 MB üstünde tarayıcıyı yormamak için butondan indir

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
                urllib.request.urlretrieve(
                    "https://github.com/wkhtmltopdf/wkhtmltopdf/releases/download/0.12.4/wkhtmltox-0.12.4_linux-generic-amd64.tar.xz",
                    tar_yolu,
                )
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
        birlesik = " ".join(
            [
                str(headers.get("Host") or headers.get("host") or ""),
                str(headers.get("Origin") or headers.get("origin") or ""),
                str(headers.get("Referer") or headers.get("referer") or ""),
            ]
        ).lower()
        for anahtar, _, _ in TUM_SUNUCULAR:
            if anahtar in birlesik:
                return anahtar
    except Exception:
        pass
    return "fatura-2"

def alternatif_sunucu_bilgisi():
    aktif = aktif_sunucu_anahtari()
    return [(ad, url) for anahtar, ad, url in TUM_SUNUCULAR if anahtar != aktif]

# ==========================================
# YARDIMCI FONKSİYONLAR
# ==========================================
def tum_arsivleri_ac(klasor_yolu):
    bulundu = True
    while bulundu:
        bulundu = False
        for root_dir, dirs, files in os.walk(klasor_yolu):
            for file in files:
                dosya_yolu = os.path.join(root_dir, file)
                if file.lower().endswith(".zip"):
                    if zipfile.is_zipfile(dosya_yolu):
                        try:
                            with zipfile.ZipFile(dosya_yolu, "r") as zip_ref:
                                zip_ref.extractall(root_dir)
                            os.remove(dosya_yolu)
                            bulundu = True
                        except Exception:
                            pass

def faturanin_tarihini_bul(xml_path):
    try:
        with open(xml_path, "rb") as f:
            raw = f.read()

        if raw.startswith(b"\xef\xbb\xbf"):
            icerik = raw[3:].decode("utf-8", errors="ignore")
        elif raw.startswith(b"\xff\xfe"):
            icerik = raw.decode("utf-16-le", errors="ignore")
        elif raw.startswith(b"\xfe\xff"):
            icerik = raw.decode("utf-16-be", errors="ignore")
        else:
            icerik = raw.decode("utf-8", errors="ignore")

        tarih_match = re.search(
            r"<(?:[\w.-]+:)?IssueDate\b[^>]*>([^<]+)</(?:[\w.-]+:)?IssueDate>", icerik
        )
        saat_match = re.search(
            r"<(?:[\w.-]+:)?IssueTime\b[^>]*>([^<]+)</(?:[\w.-]+:)?IssueTime>", icerik
        )

        tarih = tarih_match.group(1).strip() if tarih_match else "9999-99-99"
        saat = saat_match.group(1).strip() if saat_match else "00:00:00"

        if re.match(r"^\d{2}[./-]\d{2}[./-]\d{4}$", tarih):
            p = re.split(r"[./-]", tarih)
            tarih = f"{p[2]}-{p[1]}-{p[0]}"

        return f"{tarih} {saat}"
    except Exception:
        return "9999-99-99 00:00:00"

def verileri_cikar(xml_path):
    try:
        with open(xml_path, "rb") as f:
            raw_content = f.read()
        if raw_content.startswith(b"\xef\xbb\xbf"):
            raw_content = raw_content[3:]

        xml_parser = etree.XMLParser(recover=True, no_network=True, resolve_entities=False)
        tree = etree.fromstring(raw_content, parser=xml_parser)
        namespaces = {
            "cac": "urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2",
            "cbc": "urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2",
        }

        f_tarih = tree.findtext(".//cbc:IssueDate", namespaces=namespaces, default="")
        if f_tarih:
            parts = f_tarih.split("-")
            if len(parts) == 3:
                f_tarih = f"{parts[2]}.{parts[1]}.{parts[0]}"

        f_no = tree.findtext(".//cbc:ID", namespaces=namespaces, default="")
        fatura_uuid = tree.findtext(".//cbc:UUID", namespaces=namespaces, default="").strip()

        firma_ismi = tree.findtext(
            ".//cac:AccountingSupplierParty/cac:Party/cac:PartyName/cbc:Name",
            namespaces=namespaces,
            default="",
        ).strip()
        if not firma_ismi:
            first = tree.findtext(
                ".//cac:AccountingSupplierParty/cac:Party/cac:Person/cbc:FirstName",
                namespaces=namespaces,
                default="",
            ).strip()
            last = tree.findtext(
                ".//cac:AccountingSupplierParty/cac:Party/cac:Person/cbc:FamilyName",
                namespaces=namespaces,
                default="",
            ).strip()
            firma_ismi = f"{first} {last}".strip()

        firma_adres = tree.findtext(
            ".//cac:AccountingSupplierParty/cac:Party/cac:PostalAddress/cbc:StreetName",
            namespaces=namespaces,
            default="",
        ).strip()
        firma_sehir = tree.findtext(
            ".//cac:AccountingSupplierParty/cac:Party/cac:PostalAddress/cbc:CityName",
            namespaces=namespaces,
            default="",
        ).strip()
        firma_bolge = tree.findtext(
            ".//cac:AccountingSupplierParty/cac:Party/cac:PostalAddress/cbc:CitySubdivisionName",
            namespaces=namespaces,
            default="",
        ).strip()
        firma_vd = tree.findtext(
            ".//cac:AccountingSupplierParty/cac:Party/cac:PartyTaxScheme/cac:TaxScheme/cbc:Name",
            namespaces=namespaces,
            default="",
        ).strip()

        vkn_tckn = tree.findtext(
            ".//cac:AccountingSupplierParty/cac:Party/cac:PartyIdentification/cbc:ID",
            namespaces=namespaces,
            default="",
        ).strip()

        alici_ismi = tree.findtext(
            ".//cac:AccountingCustomerParty/cac:Party/cac:PartyName/cbc:Name",
            namespaces=namespaces,
            default="",
        ).strip()
        alici_vkn = tree.findtext(
            ".//cac:AccountingCustomerParty/cac:Party/cac:PartyIdentification/cbc:ID",
            namespaces=namespaces,
            default="",
        ).strip()
        alici_adres = tree.findtext(
            ".//cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:StreetName",
            namespaces=namespaces,
            default="",
        ).strip()
        alici_sehir = tree.findtext(
            ".//cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:CityName",
            namespaces=namespaces,
            default="",
        ).strip()
        alici_bolge = tree.findtext(
            ".//cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:CitySubdivisionName",
            namespaces=namespaces,
            default="",
        ).strip()
        alici_vd = tree.findtext(
            ".//cac:AccountingCustomerParty/cac:Party/cac:PartyTaxScheme/cac:TaxScheme/cbc:Name",
            namespaces=namespaces,
            default="",
        ).strip()
        toplam = float(
            tree.findtext(
                ".//cac:LegalMonetaryTotal/cbc:PayableAmount",
                namespaces=namespaces,
                default="0",
            )
        )

        matrah1 = matrah10 = matrah20 = 0.0
        kdv1 = kdv10 = kdv20 = 0.0

        for tax_subtotal in tree.findall("./cac:TaxTotal/cac:TaxSubtotal", namespaces=namespaces):
            tax_code = tax_subtotal.findtext(
                ".//cac:TaxScheme/cbc:TaxTypeCode", namespaces=namespaces, default=""
            )
            if tax_code == "0015":
                percent = float(
                    tax_subtotal.findtext("cbc:Percent", namespaces=namespaces, default="0")
                )
                taxable = float(
                    tax_subtotal.findtext(
                        "cbc:TaxableAmount", namespaces=namespaces, default="0"
                    )
                )
                tax = float(
                    tax_subtotal.findtext("cbc:TaxAmount", namespaces=namespaces, default="0")
                )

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
            "F.TARİH": f_tarih,
            "F.NO": f_no,
            "FATURA_UUID": fatura_uuid,
            "VKN/TCKN": vkn_tckn,
            "FİRMA İSMİ": firma_ismi,
            "FİRMA ADRES": firma_adres,
            "FİRMA ŞEHİR": firma_sehir,
            "FİRMA BÖLGE": firma_bolge,
            "FİRMA VD": firma_vd,
            "ALICI İSMİ": alici_ismi,
            "ALICI VKN/TCKN": alici_vkn,
            "ALICI ADRES": alici_adres,
            "ALICI ŞEHİR": alici_sehir,
            "ALICI BÖLGE": alici_bolge,
            "ALICI VD": alici_vd,
            "BEDEL": round(bedel, 2),
            "KDV": round(kdv_toplam, 2),
            "TOPLAM": round(toplam, 2),
            "MATRAH1 ": round(matrah1, 2),
            "KDV1": round(kdv1, 2),
            "MATRAH10": round(matrah10, 2),
            "KDV10": round(kdv10, 2),
            "MATRAH20": round(matrah20, 2),
            "KDV20": round(kdv20, 2),
        }

        urun_listesi = []
        for line in tree.findall(".//cac:InvoiceLine", namespaces=namespaces):
            urun_kodu = line.findtext(
                ".//cac:Item/cac:SellersItemIdentification/cbc:ID",
                namespaces=namespaces,
                default="",
            ).strip()
            urun_adi = line.findtext(
                ".//cac:Item/cbc:Name", namespaces=namespaces, default=""
            ).strip()
            miktar = float(
                line.findtext(".//cbc:InvoicedQuantity", namespaces=namespaces, default="0")
            )
            birim_fiyat = float(
                line.findtext(".//cac:Price/cbc:PriceAmount", namespaces=namespaces, default="0")
            )
            iskonto = float(
                line.findtext(
                    ".//cac:AllowanceCharge/cbc:Amount", namespaces=namespaces, default="0"
                )
            )
            kdv_orani = float(
                line.findtext(
                    ".//cac:TaxTotal/cac:TaxSubtotal/cbc:Percent",
                    namespaces=namespaces,
                    default="0",
                )
            )
            kdv_tutari = float(
                line.findtext(
                    ".//cac:TaxTotal/cac:TaxSubtotal/cbc:TaxAmount",
                    namespaces=namespaces,
                    default="0",
                )
            )
            miktar_node = line.find(".//cbc:InvoicedQuantity", namespaces=namespaces)
            birim = (miktar_node.get("unitCode") or "").strip() if miktar_node is not None else ""
            tutar = float(
                line.findtext(
                    ".//cbc:LineExtensionAmount", namespaces=namespaces, default="0"
                )
            )

            urun_listesi.append(
                {
                    "Fatura Tarihi": f_tarih,
                    "Fatura No": f_no,
                    "Satıcı VKN/TCKN": vkn_tckn,
                    "Satıcı Firma": firma_ismi,
                    "Ürün Kodu": urun_kodu,
                    "Ürün Adı": urun_adi,
                    "Miktar": round(miktar, 2),
                    "Birim Fiyat": round(birim_fiyat, 4),
                    "İskonto Tutarı": round(iskonto, 2),
                    "KDV Oranı": f"%{int(kdv_orani)}",
                    "KDV Tutarı": round(kdv_tutari, 2),
                    "Birim": birim,
                    "KDV Hariç Tutar": round(tutar, 2),
                }
            )

        return fatura_dict, urun_listesi
    except Exception:
        return None, []

# ==========================================
# ŞABLON YARDIMCILARI (şablonu düzgün fatura)
# ==========================================
def _xslt_icerigini_coz(raw_text, kaynak_adi="XML"):
    if not raw_text:
        return None, None
    metin = str(raw_text).strip()
    if not metin:
        return None, None
    if "<xsl:stylesheet" in metin or "<xsl:transform" in metin:
        return metin.encode("utf-8"), f"{kaynak_adi} (doğrudan XSLT metni)"
    try:
        decoded = base64.b64decode("".join(metin.split()), validate=False)
        if decoded.startswith(b"PK\x03\x04"):
            mem_zip = io.BytesIO(decoded)
            if zipfile.is_zipfile(mem_zip):
                with zipfile.ZipFile(mem_zip) as z:
                    for name in z.namelist():
                        content = z.read(name)
                        if b"<xsl:stylesheet" in content or b"<xsl:transform" in content:
                            return content, f"{kaynak_adi} -> ZIP içindeki '{name}'"
        elif b"<xsl:stylesheet" in decoded or b"<xsl:transform" in decoded:
            return decoded, f"{kaynak_adi} (Base64 XSLT)"
    except Exception as exc:
        return None, f"{kaynak_adi} base64/ZIP çözme hatası: {exc}"
    return None, None

def _xslt_10_uyumla(xslt_str):
    xslt_str = xslt_str.lstrip("\ufeff")
    xslt_str = re.sub(r"<\?xml.*?\?>", "", xslt_str)
    xslt_str = re.sub(
        r'(<xsl:(?:stylesheet|transform)[^>]*?)\bversion\s*=\s*["\']2\.0["\']',
        r'\1version="1.0"',
        xslt_str,
    )
    xslt_str = re.sub(r'\s+xpath-default-namespace\s*=\s*["\'][^"\']*["\']', "", xslt_str)
    xslt_str = re.sub(r'\s+as\s*=\s*["\'][^"\']*["\']', "", xslt_str)
    xslt_str = re.sub(r'\s+exclude-result-prefixes\s*=\s*["\']#all["\']', "", xslt_str)
    xslt_str = re.sub(r'\s+use-character-maps\s*=\s*["\'][^"\']*["\']', "", xslt_str)
    xslt_str = re.sub(
        r"<xsl:character-map\b[^>]*>.*?</xsl:character-map>", "", xslt_str, flags=re.DOTALL
    )
    xslt_str = re.sub(
        r'<xsl:import[^>]+href=["\']https?://[^"\']+["\'][^>]*?/?>',
        "",
        xslt_str,
        flags=re.IGNORECASE,
    )
    xslt_str = re.sub(
        r'<xsl:include[^>]+href=["\']https?://[^"\']+["\'][^>]*?/?>',
        "",
        xslt_str,
        flags=re.IGNORECASE,
    )
    xslt_str = re.sub(
        r"format-number\(([^,()]+),([^,()]+),\s*['\"][^'\"]*['\"]\s*\)",
        r"format-number(\1,\2)",
        xslt_str,
    )
    xslt_str = re.sub(r"<xsl:sequence\b([^>]*)select=", r"<xsl:value-of\1select=", xslt_str)
    xslt_str = re.sub(r"</xsl:sequence>", "</xsl:value-of>", xslt_str)
    xslt_str = re.sub(r"/\.(cac|cbc|ext|ds|xades|ubl)\b", r"\1", xslt_str)
    return xslt_str

def _html_yapisi_iyi_mi(html_str: str) -> bool:
    if not html_str:
        return False
    s = html_str.strip()
    if len(s) < 80:
        return False
    lower = s.lower()
    if lower.count("<") < 12:
        return False
    if any(x in lower for x in ("<table", "<div", "<html", "<body", "<tr", "<td")):
        if "<?xml" in lower[:300] or "ubl:invoice" in lower[:800]:
            return False
        return True
    return False

def fatura_html_sablonu(fatura, urunler):
    def tl(x):
        try:
            d = float(x or 0)
        except Exception:
            d = 0.0
        s = f"{abs(d):,.2f}"
        s = s.replace(",", "X").replace(".", ",").replace("X", ".")
        return (("-" if d < 0 else "") + s + " TL")

    firma = html.escape(fatura.get("FİRMA İSMİ", "") or "")
    vkn = html.escape(fatura.get("VKN/TCKN", "") or "")
    f_adres = html.escape(fatura.get("FİRMA ADRES", "") or "")
    f_sehir = html.escape(fatura.get("FİRMA ŞEHİR", "") or "")
    f_bolge = html.escape(fatura.get("FİRMA BÖLGE", "") or "")
    f_vd = html.escape(fatura.get("FİRMA VD", "") or "")
    f_no = html.escape(fatura.get("F.NO", "") or "")
    f_tarih = html.escape(fatura.get("F.TARİH", "") or "")
    uuid = (fatura.get("FATURA_UUID", "") or "").strip()
    alici = html.escape(fatura.get("ALICI İSMİ", "") or "")
    alici_vkn = html.escape(fatura.get("ALICI VKN/TCKN", "") or "")
    alici_adres = html.escape(fatura.get("ALICI ADRES", "") or "")
    alici_sehir = html.escape(fatura.get("ALICI ŞEHİR", "") or "")
    alici_bolge = html.escape(fatura.get("ALICI BÖLGE", "") or "")
    alici_vd = html.escape(fatura.get("ALICI VD", "") or "")

    if uuid:
        dogrulama_linki = f"https://earsivportal.efatura.gov.tr/intragrs/sorgula.jsp?ettn={uuid}"
    else:
        dogrulama_linki = ""
    safe_data = urllib.parse.quote(dogrulama_linki, safe="")
    qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=110x110&data={safe_data}"

    rows = []
    idx = 0
    gross = 0.0
    total_iskonto = 0.0
    for u in urunler:
        idx += 1
        try:
            miktar = float(u.get("Miktar", 0) or 0)
            fiyat = float(u.get("Birim Fiyat", 0) or 0)
            gross += miktar * fiyat
        except Exception:
            miktar = 0.0
            fiyat = 0.0
        try:
            total_iskonto += float(u.get("İskonto Tutarı", 0) or 0)
        except Exception:
            pass
        miktar_goster = f"{miktar:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        birim = u.get("Birim", "") or ""
        if birim:
            miktar_goster = miktar_goster + " " + birim
        rows.append(
            "<tr>"
            f"<td class='c'>{idx}</td>"
            f"<td>{html.escape(str(u.get('Ürün Kodu','') or ''))}</td>"
            f"<td>{html.escape(str(u.get('Ürün Adı','') or ''))}</td>"
            f"<td class='c'>{html.escape(miktar_goster)}</td>"
            f"<td class='r'>{tl(fiyat)}</td>"
            f"<td class='r'>{tl(u.get('İskonto Tutarı', 0))}</td>"
            f"<td class='c'>{html.escape(str(u.get('KDV Oranı','') or ''))}</td>"
            f"<td class='r'>{tl(u.get('KDV Tutarı', 0))}</td>"
            f"<td class='r'>—</td>"
            f"<td class='r'>{tl(u.get('KDV Hariç Tutar', 0))}</td>"
            "</tr>"
        )

    try:
        net = float(fatura.get("BEDEL", 0) or 0)
    except Exception:
        net = 0.0
    try:
        kdv_toplam = float(fatura.get("KDV", 0) or 0)
    except Exception:
        kdv_toplam = 0.0
    try:
        toplam = float(fatura.get("TOPLAM", 0) or 0)
    except Exception:
        toplam = 0.0
    ara = net + kdv_toplam

    kdv_satirlari = []
    for tutar_key, matrah_key, label in (
        ("KDV1", "MATRAH1 ", "%1"),
        ("KDV10", "MATRAH10", "%10"),
        ("KDV20", "MATRAH20", "%20"),
    ):
        try:
            t = float(fatura.get(tutar_key, 0) or 0)
        except Exception:
            t = 0.0
        try:
            m = float(fatura.get(matrah_key, 0) or 0)
        except Exception:
            m = 0.0
        if t:
            kdv_satirlari.append(
                "<tr><td class='nb'>KDV "
                + label
                + "</td><td class='nb r'>"
                + tl(m)
                + "</td><td class='nb r'>"
                + tl(t)
                + "</td></tr>"
            )

    firma_adres_satiri = html.escape(" | ".join([x for x in [f_bolge, f_sehir] if x]))
    alici_adres_satiri = html.escape(" | ".join([x for x in [alici_bolge, alici_sehir] if x]))

    return f"""<!DOCTYPE html>
<html><head><meta http-equiv="Content-Type" content="text/html; charset=UTF-8">
<style>
body{{font-family:'Tahoma','Times New Roman',Times,serif;font-size:11px;color:#666666;margin:16mm 13mm 12mm 13mm}}
h1{{font-size:1.5em;text-transform:none;margin:0 0 10px 0;text-align:center}}
h2{{font-size:1em;color:#7a1e1e;text-transform:uppercase;margin:7px 0 3px 0}}
table{{width:100%;border-collapse:collapse;font-size:11px}}
th,td{{border:1px solid #000;padding:2px 5px}}
th{{background:#ececec}}
td.r,th.r{{text-align:right}}
td.c,th.c{{text-align:center}}
.nb td,.nb th{{border:none;padding:1px 0}}
.box{{border:1px solid #000;padding:6px 8px;margin:5px 0}}
.w50{{width:50%;vertical-align:top}}
.qr{{text-align:center;border:1px solid #000;padding:3px}}
.tot td:first-child{{text-transform:uppercase;font-size:10.5px}}
.tot .r{{font-weight:bold}}
.grand{{font-size:12px;font-weight:bold;border-top:2px solid #000}}
.small{{font-size:9.5px;color:#555}}
</style></head>
<body>
<h1>E-ARŞİV FATURASI</h1>
<table class="nb"><tr>
<td class="w50">
  <h2>Satıcı (Gönderen)</h2>
  <div><b>{firma}</b></div>
  <div>{f_adres}</div>
  <div>{firma_adres_satiri}</div>
  <div>VKN/TCKN: {vkn}</div>
  <div>Vergi Dairesi: {f_vd}</div>
</td>
<td class="w50" style="text-align:center">
  <div class="qr"><img src="{qr_url}" style="width:100px;height:100px" alt="QR Kod"/></div>
  <div class="small">Doğrulama: {html.escape(dogrulama_linki)}</div>
</td>
</tr></table>

<div class="box">
  <table class="nb" style="width:100%"><tr>
    <td style="width:33%"><b>FATURA NO:</b> {f_no}</td>
    <td style="width:33%"><b>TARİH:</b> {f_tarih}</td>
    <td style="width:33%"><b>FATURA TİPİ / PARA BİRİMİ:</b> SATIŞ / TRY</td>
  </tr></table>
</div>

<h2>Alıcı (Müşteri)</h2>
<div class="box">
  <div><b>{alici}</b></div>
  <div>{alici_adres}</div>
  <div>{alici_adres_satiri}</div>
  <div>VKN/TCKN: {alici_vkn}</div>
  <div>Vergi Dairesi: {alici_vd}</div>
</div>

<table>
<thead><tr><th class="c">Sıra</th><th>Mal Hizmet Kodu</th><th>Mal Hizmet Adı</th><th class="c">Miktar</th><th class="r">Birim Fiyat</th><th class="r">İskonto Tutarı</th><th class="c">KDV Oranı</th><th class="r">KDV Tutarı</th><th class="r">Diğer Vergiler</th><th class="r">Mal Hizmet Tutarı</th></tr></thead>
<tbody>
{"".join(rows)}
</tbody>
</table>

<table class="tot">
<tr><td>Mal Hizmet Toplam Tutar</td><td class='r'>{tl(gross)}</td></tr>
<tr><td>İskonto Tutarı</td><td class='r'>{tl(total_iskonto)}</td></tr>
<tr><td>KDV Hariç Tutar</td><td class='r'>{tl(net)}</td></tr>
{"".join(kdv_satirlari)}
<tr><td>KDV Toplamı</td><td class='r'>{tl(kdv_toplam)}</td></tr>
<tr><td>Vergiler Dahil Toplam Tutar</td><td class='r'>{tl(ara)}</td></tr>
<tr class="grand"><td>ÖDENECEK TUTAR</td><td class='r'>{tl(toplam)}</td></tr>
</table>

<div class="small">Not: Bu belge fatura XML'i üzerinden otomatik olarak oluşturulmuştur; gösterilen veriler e-arşiv portalıyla aynı kaynaktan gelmektedir.</div>
</body></html>
"""

def xml_to_pdf(
    xml_path,
    output_pdf_path,
    fallback_xslt_path=None,
    bim_xslt_path=None,
    fatura_verisi=None,
    urunler=None,
):
    notlar = []
    try:
        with open(xml_path, "rb") as f:
            raw_content = f.read()

        if raw_content.startswith(b"\xef\xbb\xbf"):
            raw_content = raw_content[3:]

        is_bim = b"1750051846" in raw_content or b"earsivbimxslt" in raw_content

        raw_content = re.sub(br"<\?xml-stylesheet[^>]*\?>", b"", raw_content)
        xml_parser = etree.XMLParser(recover=True, no_network=True, resolve_entities=False)
        tree = etree.fromstring(raw_content, parser=xml_parser)
        del raw_content

        for elem in tree.iter():
            if elem.text and type(elem.tag) == str:
                tag_name = etree.QName(elem).localname
                if any(x in tag_name for x in ["Amount", "Quantity", "Price", "Percent", "Rate"]):
                    metin = elem.text.strip()
                    if re.match(r"^-?\d+\.\d{3,}$", metin):
                        try:
                            deger = float(metin)
                            if "Price" in tag_name:
                                elem.text = f"{deger:.4f}".rstrip("0").rstrip(".")
                                if not elem.text:
                                    elem.text = "0"
                            elif "Quantity" in tag_name:
                                elem.text = f"{deger:.2f}".rstrip("0").rstrip(".")
                                if not elem.text:
                                    elem.text = "0"
                            else:
                                elem.text = f"{deger:.2f}"
                        except Exception:
                            pass

        namespaces = {
            "cac": "urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2",
            "cbc": "urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2",
        }
        uuid_node = tree.find(".//cbc:UUID", namespaces)
        fatura_uuid = (
            uuid_node.text.strip() if uuid_node is not None and uuid_node.text else ""
        )

        xslt_content = None
        xslt_kaynagi = None

        # BIM faturalarında gömülü XSLT (2.0 + JS) genellikle bozuk HTML üretir → atla
        if not is_bim:
            for idx_obj, obj in enumerate(
                tree.findall(".//cbc:EmbeddedDocumentBinaryObject", namespaces), start=1
            ):
                xslt_content, coz_not = _xslt_icerigini_coz(
                    obj.text, f"EmbeddedDocumentBinaryObject#{idx_obj}"
                )
                if xslt_content:
                    xslt_kaynagi = coz_not
                    break
                if coz_not:
                    notlar.append(f"XSLT Uyarı: {coz_not}")

            if not xslt_content:
                for elem in tree.iter():
                    if elem.text and len(elem.text.strip()) > 100:
                        tag_adi = (
                            etree.QName(elem).localname if type(elem.tag) == str else "elem"
                        )
                        xslt_content, coz_not = _xslt_icerigini_coz(
                            elem.text, f"Düğüm <{tag_adi}>"
                        )
                        if xslt_content:
                            xslt_kaynagi = coz_not
                            break
                        if coz_not:
                            notlar.append(f"XSLT Uyarı: {coz_not}")
        else:
            notlar.append(
                "BIM faturası tespit edildi; gömülü XSLT atlandı (XSLT 2.0/JS uyumsuzluğu)."
            )

        if not xslt_content and is_bim and bim_xslt_path and os.path.exists(bim_xslt_path):
            with open(bim_xslt_path, "rb") as f_bim:
                xslt_content = f_bim.read()
                xslt_kaynagi = f"bim_sablon.xslt ({bim_xslt_path})"

        if not xslt_content and fallback_xslt_path and os.path.exists(fallback_xslt_path):
            with open(fallback_xslt_path, "rb") as f_sablon:
                xslt_content = f_sablon.read()
                xslt_kaynagi = f"sablon.xslt ({fallback_xslt_path})"

        transform = None
        xslt_parser = etree.XMLParser(recover=True, no_network=True, resolve_entities=False)

        def _seq_to_or(m):
            lhs = m.group(1)
            items = [x.strip() for x in m.group(2).split(",")]
            return "(" + " or ".join(f"{lhs}={item}" for item in items) + ")"

        def sablon_derle(content_bytes):
            xslt_str = _xslt_10_uyumla(content_bytes.decode("utf-8", errors="ignore"))
            xslt_str = re.sub(
                r"([a-zA-Z0-9_:@/-]+)\s*=\s*\(\s*('[^']*'(?:\s*,\s*'[^']*')*)\s*\)",
                _seq_to_or,
                xslt_str,
            )
            xslt_root = etree.fromstring(xslt_str.encode("utf-8"), parser=xslt_parser)
            return etree.XSLT(xslt_root)

        if xslt_content and not is_bim:
            try:
                transform = sablon_derle(xslt_content)
            except Exception as exc:
                notlar.append(f"XSLT Derleme Hatası [{xslt_kaynagi}]: {exc}")
        elif xslt_content and is_bim:
            # BIM XSLT denenebilir ama kalite kontrolü ile yedeklenecek
            try:
                transform = sablon_derle(xslt_content)
            except Exception as exc:
                notlar.append(f"BIM XSLT Derleme Hatası [{xslt_kaynagi}]: {exc}")

        if transform is None and fallback_xslt_path and os.path.exists(fallback_xslt_path) and not is_bim:
            try:
                with open(fallback_xslt_path, "rb") as f_sablon:
                    transform = sablon_derle(f_sablon.read())
                notlar.append(f"XSLT Bilgi: Yedek sablon.xslt derlendi ({fallback_xslt_path}).")
            except Exception as exc:
                notlar.append(f"Yedek sablon.xslt Derleme Hatası: {exc}")

        html_str = None
        if transform is not None:
            try:
                html_str = str(transform(tree))
                if not html_str or not html_str.strip():
                    notlar.append(
                        f"XSLT Çalıştırma Uyarısı [{xslt_kaynagi}]: Dönüşüm boş HTML üretti."
                    )
                    html_str = None
                elif not _html_yapisi_iyi_mi(html_str):
                    notlar.append(
                        f"XSLT Çalıştırma Uyarısı [{xslt_kaynagi}]: Çıktı yapısal HTML değil. "
                        "Yedek şablona geçiliyor."
                    )
                    html_str = None
            except Exception as exc:
                notlar.append(f"XSLT Çalıştırma Hatası [{xslt_kaynagi}]: {exc}")
                html_str = None

        # BIM veya kalitesiz çıktı → her zaman temiz HTML şablonu
        if not html_str or is_bim:
            if fatura_verisi is None or urunler is None:
                fatura_verisi, urunler = verileri_cikar(xml_path)
            if not fatura_verisi:
                return False, " | ".join(notlar) + " | Fatura verisi çıkarılamadı."
            html_str = fatura_html_sablonu(fatura_verisi, urunler)
            notlar.append(
                "Yedek HTML Şablonu (fatura_html_sablonu) kullanıldı"
                + (" [BIM faturası]" if is_bim else "")
                + "."
            )

        def resim_indirici(match):
            full_tag = match.group(0)
            resim_url = match.group(1)
            try:
                if "qr.sovostr.com/qr?data=" in resim_url or fatura_uuid:
                    if fatura_uuid:
                        dogrulama_linki = (
                            f"https://earsivportal.efatura.gov.tr/intragrs/sorgula.jsp?ettn={fatura_uuid}"
                        )
                    else:
                        dogrulama_linki = html.unescape(
                            urllib.parse.unquote(resim_url.split("data=", 1)[-1])
                        )
                    safe_data = urllib.parse.quote(dogrulama_linki)
                    hedef_url = (
                        f"https://api.qrserver.com/v1/create-qr-code/?size=110x110&data={safe_data}"
                    )
                    yeni_tag_format = (
                        '<img src="{yeni_src}" style="width: 110px; height: 110px;" '
                        'alt="QR Code" align="right" />'
                    )
                else:
                    hedef_url = urllib.parse.quote(resim_url, safe=":/&?=")
                    yeni_tag_format = full_tag.replace(resim_url, "{yeni_src}")

                req = urllib.request.Request(hedef_url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=2) as response:
                    img_data = response.read()

                ext = "png"
                if "jpeg" in resim_url.lower() or "jpg" in resim_url.lower():
                    ext = "jpeg"
                yeni_src = (
                    f"data:image/{ext};base64,{base64.b64encode(img_data).decode('utf-8')}"
                )
                return yeni_tag_format.format(yeni_src=yeni_src)
            except Exception as exc:
                notlar.append(f"Görsel/QR İndirme Uyarısı ({resim_url[:80]}): {exc}")
                return full_tag

        html_str = re.sub(
            r'<img[^>]*?src=["\'](https?://[^"\']+)["\'][^>]*>',
            resim_indirici,
            html_str,
            flags=re.IGNORECASE,
        )
        html_str = re.sub(
            r'href=["\']https?://[^"\']+\.css["\']',
            'href=""',
            html_str,
            flags=re.IGNORECASE,
        )

        if not os.path.exists(WK_PATH):
            motoru_indir()

        config = pdfkit.configuration(wkhtmltopdf=WK_PATH)
        options = {
            "page-size": "A4",
            "encoding": "UTF-8",
            "enable-local-file-access": "",
            "enable-javascript": "",
            "javascript-delay": 300,
            "no-outline": None,
            "quiet": "",
            "load-error-handling": "ignore",
            "load-media-error-handling": "ignore",
            "zoom": "0.85",
        }

        try:
            try:
                pdfkit.from_string(
                    html_str, output_pdf_path, configuration=config, options=options
                )
            except IOError as e:
                if not (
                    os.path.exists(output_pdf_path) and os.path.getsize(output_pdf_path) > 10
                ):
                    raise e
        except Exception as pdf_exc:
            notlar.append(f"PDF Motoru Hatası (ilk deneme): {pdf_exc}")
            if fallback_xslt_path and os.path.exists(fallback_xslt_path) and not is_bim:
                try:
                    with open(fallback_xslt_path, "rb") as f_sablon:
                        transform_yedek = sablon_derle(f_sablon.read())
                        html_str_yedek = str(transform_yedek(tree))
                        html_str_yedek = re.sub(
                            r'<img[^>]*?src=["\'](https?://[^"\']+)["\'][^>]*>',
                            resim_indirici,
                            html_str_yedek,
                            flags=re.IGNORECASE,
                        )
                        pdfkit.from_string(
                            html_str_yedek,
                            output_pdf_path,
                            configuration=config,
                            options=options,
                        )
                        notlar.append(
                            "PDF Motoru Yedek Denemesi: sablon.xslt ile başarılı oldu."
                        )
                except Exception as yedek_exc:
                    notlar.append(f"PDF Motoru Hatası (yedek sablon.xslt): {yedek_exc}")
                    return False, " | ".join(notlar)
            else:
                return False, " | ".join(notlar)

        if not os.path.exists(output_pdf_path) or os.path.getsize(output_pdf_path) < 10:
            notlar.append("PDF Hatası: Çıktı dosyası oluşmadı veya 10 bayttan küçük.")
            return False, " | ".join(notlar)

        return True, " | ".join(notlar)
    except Exception as e:
        tb_satir = traceback.format_exc().strip().splitlines()[-3:]
        notlar.append(f"Teknik Hata: {e} ({' / '.join(tb_satir)})")
        return False, " | ".join(notlar)

# ==========================================
# ANA EKRAN YÜZÜ
# ==========================================
st.title("🚀 E-Fatura Toplu İşlem & Dönüştürücü")
st.markdown(
    "XML faturalarınızı veya faturaları içeren ZIP arşivlerini buraya yükleyin. "
    "İşlem tamamlandığında **4 farklı dosya türü** hemen aşağıda belirecektir."
)

alternatifler = alternatif_sunucu_bilgisi()
sunucu_linkleri_md = " | ".join([f"[{ad}]({url})" for ad, url in alternatifler])
st.info(
    f"⚡ **Yoğunluk varsa bekleyin ya da alternatif sunuculara geçiş yapın:** {sunucu_linkleri_md}"
)

if "son_yukleme_imzasi" not in st.session_state:
    st.session_state.son_yukleme_imzasi = None
if "oto_indirilen_imza" not in st.session_state:
    st.session_state.oto_indirilen_imza = None

uploaded_files = st.file_uploader(
    "Fatura Arşivlerinizi Seçin (XML/ZIP)", accept_multiple_files=True, type=["xml", "zip"]
)

guncel_imza = (
    tuple((f.name, f.size) for f in uploaded_files) if uploaded_files else None
)
yeni_dosya_yuklendi = bool(guncel_imza) and (
    guncel_imza != st.session_state.son_yukleme_imzasi
)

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
            durum_metni.info(
                "Dosya yüklendi, arşivler açılıyor ve XML dosyaları taranıyor..."
            )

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
                        if file.lower().endswith(".xml"):
                            if tam_yol not in xml_dosyalari:
                                xml_dosyalari.append(tam_yol)
                        elif not file.lower().endswith(
                            (".pdf", ".html", ".htm", ".xslt", ".png", ".jpg")
                        ):
                            try:
                                with open(tam_yol, "rb") as tf:
                                    head = tf.read(250)
                                    if b"<?xml" in head or b"<Invoice" in head:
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
                        durum_metni.info(
                            f"Fatura işleniyor: {idx + 1} / {toplam_fatura} ({os.path.basename(xml_yol)})"
                        )
                        fatura_verisi, urunler = verileri_cikar(xml_yol)
                        if fatura_verisi:
                            fatura_listesi.append(fatura_verisi)
                        if urunler:
                            urun_listesi.extend(urunler)

                        pdf_cikti = os.path.join(work_dir, f"fatura_{idx}.pdf")
                        basarili_mi, hata_mesaji = xml_to_pdf(
                            xml_yol,
                            pdf_cikti,
                            fallback_xslt_path=varsayilan_sablon,
                            bim_xslt_path=bim_sablon,
                            fatura_verisi=fatura_verisi,
                            urunler=urunler,
                        )

                        if basarili_mi:
                            merger.append(pdf_cikti)
                            basarili_sayisi += 1
                            if hata_mesaji:
                                hata_loglari.append(
                                    f"[BAŞARILI / UYARI] {os.path.basename(xml_yol)}: {hata_mesaji}"
                                )
                        else:
                            basarisiz_sayisi += 1
                            hata_loglari.append(
                                f"[HATA] {os.path.basename(xml_yol)}: {hata_mesaji}"
                            )

                        try:
                            os.remove(xml_yol)
                        except Exception:
                            pass
                        if idx % 15 == 0:
                            gc.collect()
                        ilerleme_cubugu.progress(min((idx + 1) / toplam_fatura, 1.0))

                    ilerleme_cubugu.empty()

                    if basarili_sayisi > 0:
                        durum_metni.info(
                            "Birleştirilmiş PDF, CSV ve Excel dosyaları hazırlanıyor..."
                        )
                        st.success(
                            f"✅ İşlem Tamamlandı! {basarili_sayisi} adet fatura dönüştürüldü."
                        )
                        st.markdown("---")

                        col1, col2 = st.columns(2)
                        col3, col4 = st.columns(2)

                        final_pdf_yolu = os.path.join(
                            work_dir, "BIRLESTIRILMIS_FATURALAR.pdf"
                        )
                        merger.write(final_pdf_yolu)
                        merger.close()
                        with open(final_pdf_yolu, "rb") as pdf_file:
                            PDFbyte = pdf_file.read()
                        try:
                            os.remove(final_pdf_yolu)
                        except Exception:
                            pass

                        islem_anahtari = (guncel_imza, basarili_sayisi, len(PDFbyte))
                        if (
                            len(PDFbyte) <= MAX_AUTO_DOWNLOAD_BYTES
                            and st.session_state.oto_indirilen_imza != islem_anahtari
                        ):
                            st.session_state.oto_indirilen_imza = islem_anahtari
                            blob_b64 = base64.b64encode(PDFbyte).decode("ascii")
                            js_kodu = f"""
                            <script>
                                setTimeout(function() {{
                                    try {{
                                        var b64 = "{blob_b64}";
                                        var binary = atob(b64);
                                        var len = binary.length;
                                        var bytes = new Uint8Array(len);
                                        for (var i = 0; i < len; i++) {{
                                            bytes[i] = binary.charCodeAt(i);
                                        }}
                                        var blob = new Blob([bytes], {{type: "application/pdf"}});
                                        var url = URL.createObjectURL(blob);
                                        var a = document.createElement("a");
                                        a.href = url;
                                        a.download = "BIRLESTIRILMIS_FATURALAR.pdf";
                                        document.body.appendChild(a);
                                        a.click();
                                        document.body.removeChild(a);
                                        setTimeout(function() {{ URL.revokeObjectURL(url); }}, 4000);
                                    }} catch (err) {{
                                        console.warn("Otomatik indirme engellendi:", err);
                                    }}
                                }}, 250);
                            </script>
                            """
                            components.html(js_kodu, height=1)
                            del blob_b64
                        elif len(PDFbyte) > MAX_AUTO_DOWNLOAD_BYTES:
                            st.info(
                                "Birleştirilmiş PDF 15 MB'tan büyük olduğu için tarayıcıyı kilitlememek adına "
                                "otomatik indirilmedi; aşağıdaki **1. Birleştirilmiş PDF İndir** butonundan indirebilirsiniz."
                            )

                        with col1:
                            st.download_button(
                                label="📄 1. Birleştirilmiş PDF İndir",
                                data=PDFbyte,
                                file_name="BIRLESTIRILMIS_FATURALAR.pdf",
                                mime="application/pdf",
                                use_container_width=True,
                            )

                        if fatura_listesi:
                            df_fatura = pd.DataFrame(fatura_listesi)

                            luca_cols = [
                                "F.TARİH",
                                "F.NO",
                                "FİRMA İSMİ",
                                "BEDEL",
                                "KDV",
                                "TOPLAM",
                                "MATRAH1 ",
                                "KDV1",
                                "MATRAH10",
                                "KDV10",
                                "MATRAH20",
                                "KDV20",
                            ]
                            df_csv = df_fatura[luca_cols]
                            csv_data = df_csv.to_csv(
                                index=False, sep=";", decimal=","
                            ).encode("cp1254", errors="replace")
                            with col2:
                                st.download_button(
                                    label="📑 2. Luca CSV Aktarım",
                                    data=csv_data,
                                    file_name="LUCA_AKTARIM.csv",
                                    mime="text/csv",
                                    use_container_width=True,
                                )

                            io_fatura = io.BytesIO()
                            df_fatura.to_excel(
                                io_fatura,
                                index=False,
                                engine="openpyxl",
                                sheet_name="Faturalar",
                            )
                            io_fatura.seek(0)
                            with col3:
                                st.download_button(
                                    label="📊 3. Fatura Excel Listesi",
                                    data=io_fatura,
                                    file_name="FATURA_LISTESI.xlsx",
                                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                    use_container_width=True,
                                )

                            if urun_listesi:
                                df_urun = pd.DataFrame(urun_listesi)
                                io_urun = io.BytesIO()
                                df_urun.to_excel(
                                    io_urun,
                                    index=False,
                                    engine="openpyxl",
                                    sheet_name="Ürünler",
                                )
                                io_urun.seek(0)
                                with col4:
                                    st.download_button(
                                        label="📦 4. Ürün Excel Listesi",
                                        data=io_urun,
                                        file_name="URUN_LISTESI.xlsx",
                                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                        use_container_width=True,
                                    )
                        gc.collect()
                        durum_metni.empty()

                        st.markdown("---")
                        if basarisiz_sayisi > 0:
                            st.info(
                                f"Not: {basarisiz_sayisi} adet fatura sorunlu olduğu için atlandı."
                            )
                        if hata_loglari:
                            with st.expander(
                                f"⚠️ Hata & Şablon Loglarını Görmek İçin Tıklayın ({len(hata_loglari)} kayıt)",
                                expanded=True,
                            ):
                                st.text_area(
                                    "İşlem Logları",
                                    value="\n".join(hata_loglari),
                                    height=240,
                                )
                    else:
                        durum_metni.empty()
                        st.error("Hiçbir fatura dönüştürülemedi.")
                        if hata_loglari:
                            with st.expander(
                                f"⚠️ Hata & Şablon Loglarını Görmek İçin Tıklayın ({len(hata_loglari)} kayıt)",
                                expanded=True,
                            ):
                                st.text_area(
                                    "İşlem Logları",
                                    value="\n".join(hata_loglari),
                                    height=240,
                                )
        finally:
            ISLEM_KILIDI.release()

st.markdown("---")
st.caption(
    f"Alternatif sunucular: {sunucu_linkleri_md} | Güvenlik Notu: Yüklenen tüm faturalar ve oluşturulan belgeler, "
    "işlem biter bitmez sunucudan kalıcı olarak silinir."
)
