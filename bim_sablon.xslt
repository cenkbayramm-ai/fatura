<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2" xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2" xmlns:ccts="urn:un:unece:uncefact:documentation:2" xmlns:clm54217="urn:un:unece:uncefact:codelist:specification:54217:2001" xmlns:clm5639="urn:un:unece:uncefact:codelist:specification:5639:1988" xmlns:clm66411="urn:un:unece:uncefact:codelist:specification:66411:2001" xmlns:clmIANAMIMEMediaType="urn:un:unece:uncefact:codelist:specification:IANAMIMEMediaType:2003" xmlns:fn="http://www.w3.org/2005/xpath-functions" xmlns:link="http://www.xbrl.org/2003/linkbase" xmlns:n1="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2" xmlns:qdt="urn:oasis:names:specification:ubl:schema:xsd:QualifiedDatatypes-2" xmlns:udt="urn:un:unece:uncefact:data:specification:UnqualifiedDataTypesSchemaModule:2" xmlns:xbrldi="http://xbrl.org/2006/xbrldi" xmlns:xbrli="http://www.xbrl.org/2003/instance" xmlns:xdt="http://www.w3.org/2005/xpath-datatypes" xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version="1.0" exclude-result-prefixes="cac cbc ccts clm54217 clm5639 clm66411 clmIANAMIMEMediaType fn link n1 qdt udt xbrldi xbrli xdt xlink xs xsd xsi">
<xsl:decimal-format name="european" decimal-separator="," grouping-separator="." NaN=""/>
<xsl:output version="4.0" method="html" indent="no" encoding="UTF-8" doctype-public="-//W3C//DTD HTML 4.01 Transitional//EN" doctype-system="http://www.w3.org/TR/html4/loose.dtd"/>
<xsl:param name="SV_OutputFormat" select="'HTML'"/>
<xsl:variable name="XML" select="/"/>
<xsl:template match="/">
<html>
<head>
<style type="text/css"> body{background-color:#fff;font-family:'Tahoma',"Times New Roman",Times,serif;font-size:11px;color:#000}h1,h2{padding-bottom:3px;padding-top:3px;margin-bottom:5px;text-transform:uppercase;font-family:Arial,Helvetica,sans-serif}h1{font-size:1.4em;text-transform:none}h2{font-size:1em;color:brown}h3{font-size:1em;color:#000;text-align:justify;margin:0;padding:0}h4{font-size:1.1em;font-style:bold;font-family:Arial,Helvetica,sans-serif;color:#000;margin:0;padding:0}hr{border:0;color:#9e9e9e;background-color:#9e9e9e;height:1px;width:100%;text-align:left}p,ul,ol{margin-top:1.5em}ul,ol{margin-left:3em}blockquote{margin-left:3em;margin-right:3em;font-style:italic}a{text-decoration:none;color:#70a300}a:hover{border:0;color:#70a300}table{border-spacing:0}.borderRight{border-right:1px solid gray}#despatchTable{border-collapse:collapse;font-size:11px;float:right;border:2px solid black}#ettnTable{border-collapse:collapse;font-size:11px}#customerPartyTable{border-width:0;border-collapse:separate}#customerIDTable{border-width:2px;border-collapse:collapse}#customerIDTableTd{border-width:2px;border-collapse:collapse}#lineTable{border-width:2px;border-color:black;border-collapse:collapse}.lineTableTd{border:1px solid black;padding:1px;border-style:inset;background-color:#FFF}#lineTableTr{border-width:1px;padding:0;border-style:inset;border-color:black;background-color:#FFF}.lineTableBudgetTd{border-width:2px;padding:1px;border-style:inset;border-color:black;background-color:#FFF}.notesTable{border:2px solid black}#notesTableTd{border-width:0;border-color:black;border-collapse:collapse}.budgetContainerTable{border-width:0;border-collapse:collapse;background-color:#FFF} </style>
<title>e-Arşiv Fatura</title>
</head>
<body style="width:960px;">
<xsl:for-each select="$XML">
<table style="border-color:blue;width:960px;" border="0" cellspacing="0" width="960" cellpadding="0">
<tbody>
<tr valign="top">
<td width="40%" align="center">
<img style="width:127px;height:60px;" align="middle" alt="e-Arşiv Logo" src="data:image/png;base64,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"/>
<table align="center" border="0" width="100%">
<tbody>
<xsl:if test="normalize-space(//n1:Invoice/cac:AccountingSupplierParty/cac:Party/cac:PartyName/cbc:Name) != ''">
<tr align="center" valign="top">
<td>
<strong><xsl:text>Merkez Adresi :</xsl:text></strong><br/>
<strong><xsl:value-of select="normalize-space(//n1:Invoice/cac:AccountingSupplierParty/cac:Party/cac:PartyName/cbc:Name)"/></strong><br/>
</td>
</tr>
</xsl:if>
<xsl:if test="//n1:Invoice/cac:AccountingSupplierParty/cac:Party/cac:PostalAddress/cbc:StreetName">
<tr align="center" valign="top">
<td>
<xsl:value-of select="//n1:Invoice/cac:AccountingSupplierParty/cac:Party/cac:PostalAddress/cbc:StreetName"/><xsl:text> </xsl:text>
<xsl:value-of select="//n1:Invoice/cac:AccountingSupplierParty/cac:Party/cac:PostalAddress/cbc:BuildingName"/><xsl:text> No: </xsl:text>
<xsl:value-of select="//n1:Invoice/cac:AccountingSupplierParty/cac:Party/cac:PostalAddress/cbc:BuildingNumber"/><xsl:text> </xsl:text>
<xsl:value-of select="//n1:Invoice/cac:AccountingSupplierParty/cac:Party/cac:PostalAddress/cbc:PostalZone"/><xsl:text> </xsl:text>
<xsl:value-of select="//n1:Invoice/cac:AccountingSupplierParty/cac:Party/cac:PostalAddress/cbc:CitySubdivisionName"/><xsl:text> / </xsl:text>
<xsl:value-of select="//n1:Invoice/cac:AccountingSupplierParty/cac:Party/cac:PostalAddress/cbc:CityName"/><br/><br/>
</td>
</tr>
</xsl:if>
<xsl:for-each select="//n1:Invoice/cac:AccountingSupplierParty/cac:Party/cac:Contact/cbc:ElectronicMail">
<tr align="center" valign="top">
<td><b><xsl:text>E-Posta: </xsl:text></b><xsl:value-of select="."/></td>
</tr>
</xsl:for-each>
<xsl:for-each select="//n1:Invoice/cac:AccountingSupplierParty/cac:Party/cac:PartyTaxScheme/cac:TaxScheme/cbc:Name">
<tr align="center" valign="top">
<td><b><xsl:text>Vergi Dairesi: </xsl:text></b><xsl:value-of select="."/></td>
</tr>
</xsl:for-each>
<xsl:for-each select="//n1:Invoice/cac:AccountingSupplierParty/cac:Party/cac:PartyIdentification">
<xsl:if test="normalize-space(./cbc:ID/@schemeID) = 'VKN'">
<tr align="center" valign="top">
<td><span><b><xsl:text>Vergi Numarası: </xsl:text></b><xsl:value-of select="."/></span></td>
</tr>
</xsl:if>
</xsl:for-each>
<xsl:for-each select="//n1:Invoice/cac:AccountingSupplierParty/cac:Party/cbc:WebsiteURI">
<tr align="center" valign="top">
<td>
<b><xsl:text>Web Sitesi: </xsl:text></b><xsl:value-of select="."/><br/>
<xsl:for-each select="//n1:Invoice/cbc:Note">
<xsl:if test="substring(.,1,5) = 'UPHR:'"><xsl:value-of select="substring(.,6)"/><br/></xsl:if>
</xsl:for-each>
</td>
</tr>
</xsl:for-each>
<tr align="center" valign="top">
<td>
<hr/>
<xsl:for-each select="//n1:Invoice/cbc:Note">
<xsl:if test="substring(.,1,4) = 'UPA:'"><xsl:value-of select="normalize-space(substring(.,5))"/><br/></xsl:if>
</xsl:for-each>
</td>
</tr>
</tbody>
</table>
</td>
<td width="20%" align="center" valign="center" rowspan="2">
<center>
<img style="width:91px;" align="middle" alt="E-Fatura Logo" src="data:image/jpeg;base64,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"/>
</center>
</td>
<td width="40%" align="center" valign="middle" rowspan="2">
<table width="100%" id="despatchTable" border="1">
<xsl:if test="//n1:Invoice/cbc:CustomizationID">
<tr align="left"><td width="35%"><span style="font-weight:bold;"><xsl:text>Özelleştirme No:</xsl:text></span></td><td width="65%"><xsl:value-of select="//n1:Invoice/cbc:CustomizationID"/></td></tr>
</xsl:if>
<xsl:if test="//n1:Invoice/cbc:ProfileID">
<tr align="left"><td><span style="font-weight:bold;"><xsl:text>Senaryo:</xsl:text></span></td><td><xsl:value-of select="//n1:Invoice/cbc:ProfileID"/></td></tr>
</xsl:if>
<xsl:if test="//n1:Invoice/cbc:ID">
<tr align="left"><td><span style="font-weight:bold;"><xsl:text>Fatura No:</xsl:text></span></td><td><xsl:value-of select="//n1:Invoice/cbc:ID"/></td></tr>
</xsl:if>
<xsl:if test="//n1:Invoice/cbc:InvoiceTypeCode">
<tr align="left"><td><span style="font-weight:bold;"><xsl:text>Fatura Tipi:</xsl:text></span></td><td><xsl:value-of select="//n1:Invoice/cbc:InvoiceTypeCode"/></td></tr>
</xsl:if>
<xsl:if test="//n1:Invoice/cac:OrderReference/cbc:ID">
<tr style="height:13px"><td align="left"><span style="font-weight:bold;"><xsl:text>Sipariş No:</xsl:text></span></td><td align="left"><xsl:value-of select="//n1:Invoice/cac:OrderReference/cbc:ID"/></td></tr>
</xsl:if>
<xsl:if test="//n1:Invoice/cac:OrderReference/cbc:IssueDate">
<tr style="height:13px">
<td align="left"><span style="font-weight:bold;"><xsl:text>Sipariş Tarihi:</xsl:text></span></td>
<td align="left">
<xsl:value-of select="substring(//n1:Invoice/cac:OrderReference/cbc:IssueDate,9,2)"/>-<xsl:value-of select="substring(//n1:Invoice/cac:OrderReference/cbc:IssueDate,6,2)"/>-<xsl:value-of select="substring(//n1:Invoice/cac:OrderReference/cbc:IssueDate,1,4)"/>
</td>
</tr>
</xsl:if>
<xsl:for-each select="//n1:Invoice/cbc:Note">
<xsl:if test="substring(.,1,10) = 'UPR:Fatura' or substring(.,1,11) = 'UPR: Fatura'">
<tr style="height:13px">
<td align="left"><span style="font-weight:bold;"><xsl:value-of select="normalize-space(substring-before(substring(.,5),':'))"/><xsl:text>:</xsl:text></span></td>
<td align="left"><xsl:value-of select="normalize-space(substring-after(substring(.,5),':'))"/></td>
</tr>
</xsl:if>
</xsl:for-each>
</table>
</td>
</tr>
<tr align="center" valign="top">
<td width="40%" valign="middle" align="center">
<hr/>
<table id="customerPartyTable" align="center" border="0">
<tbody>
<xsl:for-each select="//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PartyIdentification">
<xsl:if test="normalize-space(./cbc:ID/@schemeID) = 'VKN'">
<tr>
<td>
<table align="center" border="0">
<tbody>
<xsl:if test="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PartyName/cbc:Name) != ''">
<tr align="center" valign="top"><td><span style="font-weight:bold;"><xsl:value-of select="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PartyName/cbc:Name)"/></span><br/></td></tr>
</xsl:if>
<tr align="center" valign="top">
<td>
<xsl:if test="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:StreetName) != ''"><span><xsl:value-of select="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:StreetName)"/></span></xsl:if>
<xsl:if test="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:BuildingName) != ''"><span><xsl:text> </xsl:text><xsl:value-of select="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:BuildingName)"/></span></xsl:if>
<xsl:if test="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:BuildingNumber) != ''"><span><xsl:text> NO: </xsl:text><xsl:value-of select="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:BuildingNumber)"/></span><br/></xsl:if>
</td>
</tr>
<tr align="center" valign="top">
<td>
<xsl:if test="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:PostalZone) != ''"><span><xsl:text> </xsl:text><xsl:value-of select="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:PostalZone)"/><xsl:text> </xsl:text></span></xsl:if>
<xsl:if test="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:CitySubdivisionName) != ''"><span><xsl:value-of select="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:CitySubdivisionName)"/><xsl:text> / </xsl:text></span></xsl:if>
<xsl:if test="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:CityName) != ''"><span><xsl:value-of select="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:CityName)"/></span><br/></xsl:if>
</td>
</tr>
<xsl:for-each select="//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PartyTaxScheme/cac:TaxScheme/cbc:Name">
<tr align="center" valign="top"><td><strong><xsl:text>Vergi Dairesi: </xsl:text></strong><xsl:value-of select="."/></td></tr>
</xsl:for-each>
<xsl:for-each select="//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PartyIdentification">
<xsl:if test="normalize-space(./cbc:ID/@schemeID) = 'VKN'">
<tr align="center" valign="top"><td><strong><xsl:text>Vergi Numarası: </xsl:text></strong><xsl:value-of select="."/></td></tr>
</xsl:if>
</xsl:for-each>
<xsl:for-each select="//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cbc:WebsiteURI">
<xsl:if test="normalize-space(.) != ''">
<tr align="center" valign="top"><td><strong><xsl:text>Web Sitesi: </xsl:text></strong><xsl:value-of select="normalize-space(.)"/></td></tr>
</xsl:if>
</xsl:for-each>
<xsl:for-each select="//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:Contact/cbc:ElectronicMail">
<xsl:if test="normalize-space(.) != ''">
<tr align="center" valign="top"><td><strong><xsl:text>E-Posta: </xsl:text></strong><xsl:value-of select="normalize-space(.)"/></td></tr>
</xsl:if>
</xsl:for-each>
</tbody>
</table>
</td>
</tr>
</xsl:if>
</xsl:for-each>
<xsl:for-each select="//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PartyIdentification">
<xsl:if test="normalize-space(./cbc:ID/@schemeID) = 'TCKN'">
<tr>
<td>
<table align="center" border="0">
<tbody>
<tr align="center" valign="top">
<td>
<xsl:if test="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:Person/cbc:FirstName) != ''"><span style="font-weight:bold;"><xsl:value-of select="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:Person/cbc:FirstName)"/><xsl:text> </xsl:text></span></xsl:if>
<xsl:if test="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:Person/cbc:MiddleName) != ''"><span style="font-weight:bold;"><xsl:value-of select="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:Person/cbc:MiddleName)"/><xsl:text> </xsl:text></span></xsl:if>
<xsl:if test="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:Person/cbc:FamilyName) != ''"><span style="font-weight:bold;"><xsl:value-of select="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:Person/cbc:FamilyName)"/></span><br/></xsl:if>
</td>
</tr>
<tr align="center" valign="top">
<td>
<xsl:if test="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:StreetName) != ''"><span><xsl:value-of select="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:StreetName)"/></span></xsl:if>
<xsl:if test="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:BuildingName) != ''"><span><xsl:text> </xsl:text><xsl:value-of select="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:BuildingName)"/></span></xsl:if>
<xsl:if test="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:BuildingNumber) != ''"><span><xsl:text> NO: </xsl:text><xsl:value-of select="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:BuildingNumber)"/></span><br/></xsl:if>
</td>
</tr>
<tr align="center" valign="top">
<td>
<xsl:if test="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:PostalZone) != ''"><span><xsl:text> </xsl:text><xsl:value-of select="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:PostalZone)"/><xsl:text> </xsl:text></span></xsl:if>
<xsl:if test="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:CitySubdivisionName) != ''"><span><xsl:value-of select="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:CitySubdivisionName)"/><xsl:text> / </xsl:text></span></xsl:if>
<xsl:if test="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:CityName) != ''"><span><xsl:value-of select="normalize-space(//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PostalAddress/cbc:CityName)"/></span><br/></xsl:if>
</td>
</tr>
<xsl:for-each select="//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PartyTaxScheme/cac:TaxScheme/cbc:Name">
<tr align="center" valign="top"><td><strong><xsl:text>Vergi Dairesi: </xsl:text></strong><xsl:value-of select="."/></td></tr>
</xsl:for-each>
<xsl:for-each select="//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:PartyIdentification">
<xsl:if test="normalize-space(./cbc:ID/@schemeID) = 'TCKN'">
<tr align="center" valign="top"><td><strong><xsl:text>Kimlik Numarası: </xsl:text></strong><xsl:value-of select="."/></td></tr>
</xsl:if>
</xsl:for-each>
<xsl:for-each select="//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cbc:WebsiteURI">
<xsl:if test="normalize-space(.) != ''">
<tr align="center" valign="top"><td><strong><xsl:text>Web Sitesi: </xsl:text></strong><xsl:value-of select="normalize-space(.)"/></td></tr>
</xsl:if>
</xsl:for-each>
<xsl:for-each select="//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:Contact/cbc:ElectronicMail">
<xsl:if test="normalize-space(.) != ''">
<tr align="center" valign="top"><td><strong><xsl:text>E-Posta: </xsl:text></strong><xsl:value-of select="normalize-space(.)"/></td></tr>
</xsl:if>
</xsl:for-each>
<xsl:if test="//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:Contact/cbc:Telephone or //n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:Contact/cbc:Telefax">
<tr align="center" valign="top">
<td>
<xsl:if test="//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:Contact/cbc:Telephone"><strong><xsl:text>Tel: </xsl:text></strong><xsl:value-of select="//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:Contact/cbc:Telephone"/><xsl:text> </xsl:text></xsl:if>
<xsl:if test="//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:Contact/cbc:Telefax"><strong><xsl:text>Faks: </xsl:text></strong><xsl:value-of select="//n1:Invoice/cac:AccountingCustomerParty/cac:Party/cac:Contact/cbc:Telefax"/></xsl:if>
</td>
</tr>
</xsl:if>
</tbody>
</table>
</td>
</tr>
</xsl:if>
</xsl:for-each>
</tbody>
</table>
</td>
</tr>
<tr align="left">
<td colspan="3">
<table id="ettnTable" width="960">
<tr>
<td align="left" width="50%" valign="bottom">
<xsl:for-each select="//n1:Invoice/cbc:Note">
<xsl:if test="substring(.,1,4) = 'UPL:'"><xsl:value-of select="substring(.,5)"/><br/></xsl:if>
</xsl:for-each>
<br/><xsl:text>ETTN: </xsl:text><xsl:value-of select="//n1:Invoice/cbc:UUID"/>
</td>
</tr>
</table>
</td>
</tr>
</tbody>
</table>
<div id="lineTableAligner"><span><xsl:text> </xsl:text></span></div>
<table border="1" id="lineTable" width="960">
<tbody>
<tr id="lineTableTr">
<td class="lineTableTd" align="center" width="10%"><span style="font-weight:bold;"><xsl:text>Malzeme Kodu/Code</xsl:text></span></td>
<td class="lineTableTd" align="center" width="55%"><span style="font-weight:bold;"><xsl:text>Açıklama/Description</xsl:text></span></td>
<td class="lineTableTd" align="center" width="15%"><span style="font-weight:bold;"><xsl:text>Miktar/Quantity</xsl:text></span></td>
<td class="lineTableTd" align="center" width="15%"><span style="font-weight:bold;"><xsl:text>Fiyat/Price</xsl:text></span></td>
<td class="lineTableTd" align="center" width="15%"><span style="font-weight:bold;"><xsl:text>İskonto/Discount</xsl:text></span></td>
<td class="lineTableTd" align="center" width="15%"><span style="font-weight:bold;"><xsl:text>KDV</xsl:text></span></td>
<td class="lineTableTd" align="center" width="15%"><span style="font-weight:bold;"><xsl:text>Tutarı/Amount</xsl:text></span></td>
</tr>
<xsl:for-each select="//n1:Invoice/cac:InvoiceLine">
<xsl:choose>
<xsl:when test="."><xsl:apply-templates select="."/></xsl:when>
<xsl:otherwise><xsl:apply-templates select="//n1:Invoice"/></xsl:otherwise>
</xsl:choose>
</xsl:for-each>
</tbody>
</table>
</xsl:for-each>
<table class="budgetContainerTable" style="margin-top:10px;">
<tr>
<td>
<table class="budgetContainerTable" width="620" style="width:620px;">
<tr class="budgetContainerTr">
<td>
<xsl:for-each select="//n1:Invoice/cbc:Note">
<xsl:if test="substring(.,1,4) = 'MIL:'"><xsl:value-of select="substring(.,5)"/><br/></xsl:if>
</xsl:for-each>
</td>
</tr>
</table>
</td>
<td>
<table class="budgetContainerTable" width="337" style="width:337px;">
<tr class="budgetContainerTr" align="right">
<td class="lineTableBudgetTd" align="right" width="270" style="width:270px;"><strong><xsl:text>Toplam Tutar:</xsl:text></strong></td>
<td class="lineTableBudgetTd" width="101" style="width:101px;" align="right">
<xsl:for-each select="n1:Invoice/cac:LegalMonetaryTotal/cbc:LineExtensionAmount"><xsl:call-template name="Curr_Type"/></xsl:for-each>
</td>
</tr>
<tr class="budgetContainerTr" align="right">
<td class="lineTableBudgetTd" align="right" width="270" style="width:270px;"><strong><xsl:text>Toplam İskonto:</xsl:text></strong></td>
<td class="lineTableBudgetTd" width="101" style="width:101px;" align="right">
<xsl:choose>
<xsl:when test="n1:Invoice/cac:LegalMonetaryTotal/cbc:AllowanceTotalAmount">
<xsl:for-each select="n1:Invoice/cac:LegalMonetaryTotal/cbc:AllowanceTotalAmount"><xsl:call-template name="Curr_Type"/></xsl:for-each>
</xsl:when>
<xsl:otherwise><xsl:text>0 TL</xsl:text></xsl:otherwise>
</xsl:choose>
</td>
</tr>
<xsl:for-each select="n1:Invoice/cac:TaxTotal/cac:TaxSubtotal">
<tr class="budgetContainerTr" align="right">
<td class="lineTableBudgetTd" align="right" width="270" style="width:270px;">
<strong>
<xsl:text>Hesaplanan </xsl:text><xsl:value-of select="cac:TaxCategory/cac:TaxScheme/cbc:Name"/>
<xsl:text> (</xsl:text><xsl:value-of select="cbc:TaxableAmount"/><xsl:text>) %</xsl:text><xsl:value-of select="cbc:Percent"/><xsl:text>:</xsl:text>
</strong>
</td>
<td class="lineTableBudgetTd" width="101" style="width:101px;" align="right">
<xsl:for-each select="cac:TaxCategory/cac:TaxScheme">
<xsl:text> </xsl:text><xsl:value-of select="format-number(../../cbc:TaxAmount, '###.##0,00', 'european')"/>
<xsl:if test="../../cbc:TaxAmount/@currencyID">
<xsl:text> </xsl:text>
<xsl:if test="../../cbc:TaxAmount/@currencyID = 'TRL' or ../../cbc:TaxAmount/@currencyID = 'TRY'"><xsl:text>TL</xsl:text></xsl:if>
<xsl:if test="../../cbc:TaxAmount/@currencyID != 'TRL' and ../../cbc:TaxAmount/@currencyID != 'TRY'"><xsl:value-of select="../../cbc:TaxAmount/@currencyID"/></xsl:if>
</xsl:if>
</xsl:for-each>
</td>
</tr>
</xsl:for-each>
<tr class="budgetContainerTr" align="right">
<td class="lineTableBudgetTd" align="right" width="270" style="width:270px;"><strong><xsl:text>Fatura Tutarı:</xsl:text></strong></td>
<td class="lineTableBudgetTd" width="101" style="width:101px;" align="right">
<xsl:for-each select="n1:Invoice/cac:LegalMonetaryTotal/cbc:PayableAmount"><xsl:call-template name="Curr_Type"/></xsl:for-each>
</td>
</tr>
</table>
</td>
</tr>
</table>
<table class="notesTable" width="960" align="left" height="50" cellpadding="2" cellspacing="2" style="margin-top:10px;margin-bottom:10px;width:960px;text-align:left;">
<tr>
<td id="notesTableTd">
<table style="width:100%;text-align:left;float:left;" width="100%" align="left" cellpadding="2" cellspacing="2">
<xsl:for-each select="//n1:Invoice/cbc:Note">
<xsl:choose>
<xsl:when test="substring(.,1,4) = 'N2C:'">
<tr align="left">
<td style="width:50%;text-align:left;"><xsl:value-of select="substring-before(substring(.,5),'!#')"/></td>
<td style="width:50%;text-align:left;"><xsl:value-of select="substring-after(substring(.,5),'!#')"/></td>
</tr>
</xsl:when>
<xsl:when test="substring(.,1,12) = ':N2C-AYIRAC:'">
<tr align="left"><td colspan="2"><hr/></td></tr>
</xsl:when>
</xsl:choose>
</xsl:for-each>
</table>
<div style="width:100%;text-align:left;float:left;">
<xsl:for-each select="//n1:Invoice/cbc:Note">
<xsl:choose>
<xsl:when test="substring(.,1,4) = 'NOT:'"><xsl:value-of select="substring(.,5)"/><br/></xsl:when>
<xsl:when test="substring(.,1,12) = ':NOT-AYIRAC:'"><hr/></xsl:when>
<xsl:when test="substring(.,1,5) = 'IMEI:'"><xsl:value-of select="."/><br/></xsl:when>
</xsl:choose>
</xsl:for-each>
</div>
</td>
</tr>
</table>
</body>
</html>
</xsl:template>
<xsl:template match="dateFormatter">
<xsl:value-of select="substring(.,9,2)"/>-<xsl:value-of select="substring(.,6,2)"/>-<xsl:value-of select="substring(.,1,4)"/>
</xsl:template>
<xsl:template match="//n1:Invoice/cac:InvoiceLine">
<tr id="lineTableTr">
<td class="lineTableTd" align="center"><span><xsl:text> </xsl:text><xsl:value-of select="./cac:Item/cac:SellersItemIdentification/cbc:ID"/></span></td>
<td class="lineTableTd" align="left"><span><xsl:text>    </xsl:text><xsl:value-of select="./cac:Item/cbc:Name"/></span></td>
<td class="lineTableTd" align="center">
<span>
<xsl:text> </xsl:text><xsl:value-of select="format-number(./cbc:InvoicedQuantity, '###.##0,####', 'european')"/><xsl:text> </xsl:text>
<xsl:if test="./cbc:InvoicedQuantity/@unitCode">
<xsl:for-each select="./cbc:InvoicedQuantity">
<xsl:text> </xsl:text>
<xsl:choose>
<xsl:when test="@unitCode = '26'"><span><xsl:text>Ton</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'BX'"><span><xsl:text>Kutu</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'LTR'"><span><xsl:text>LT</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'NIU'"><span><xsl:text>Adet</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'KGM'"><span><xsl:text>KG</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'KJO'"><span><xsl:text>kJ</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'GRM'"><span><xsl:text>G</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'MGM'"><span><xsl:text>MG</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'GT'"><span><xsl:text>GT</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'MTR'"><span><xsl:text>M</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'MMT'"><span><xsl:text>MM</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'KTM'"><span><xsl:text>KM</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'MLT'"><span><xsl:text>ML</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'MMQ'"><span><xsl:text>MM3</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'CLT'"><span><xsl:text>CL</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'CMK'"><span><xsl:text>CM2</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'CMQ'"><span><xsl:text>CM3</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'CMT'"><span><xsl:text>CM</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'MTK'"><span><xsl:text>M2</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'MTQ'"><span><xsl:text>M3</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'DAY'"><span><xsl:text> Gün</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'PA'"><span><xsl:text> Paket</xsl:text></span></xsl:when>
<xsl:when test="@unitCode = 'PK'"><span><xsl:text>KL</xsl:text></span></xsl:when>
</xsl:choose>
</xsl:for-each>
</xsl:if>
</span>
</td>
<td class="lineTableTd" align="right">
<span>
<xsl:text> </xsl:text><xsl:value-of select="format-number(./cac:Price/cbc:PriceAmount, '###.##0,####', 'european')"/><xsl:text> </xsl:text>
<xsl:if test="./cac:Price/cbc:PriceAmount/@currencyID">
<xsl:if test="./cac:Price/cbc:PriceAmount/@currencyID = 'TRL' or ./cbc:LineExtensionAmount/@currencyID = 'TRY'"><xsl:text>TL</xsl:text></xsl:if>
<xsl:if test="./cac:Price/cbc:PriceAmount/@currencyID != 'TRL' and ./cbc:LineExtensionAmount/@currencyID != 'TRY'"><xsl:value-of select="./cac:Price/cbc:PriceAmount/@currencyID"/></xsl:if>
</xsl:if>
</span>
</td>
<td class="lineTableTd" align="right">
<span>
<xsl:choose>
<xsl:when test="cac:AllowanceCharge/cbc:Amount">
<xsl:text> </xsl:text><xsl:value-of select="format-number(./cac:AllowanceCharge/cbc:Amount, '###.##0,####', 'european')"/><xsl:text> </xsl:text>
<xsl:if test="./cac:AllowanceCharge/cbc:Amount/@currencyID">
<xsl:if test="./cac:AllowanceCharge/cbc:Amount/@currencyID = 'TRL' or ./cac:AllowanceCharge/cbc:Amount/@currencyID = 'TRY'"><xsl:text>TL</xsl:text></xsl:if>
<xsl:if test="./cac:AllowanceCharge/cbc:Amount/@currencyID != 'TRL' and ./cac:AllowanceCharge/cbc:Amount/@currencyID != 'TRY'"><xsl:value-of select="./cac:AllowanceCharge/cbc:Amount/@currencyID"/></xsl:if>
</xsl:if>
</xsl:when>
<xsl:otherwise><xsl:text>0 TL</xsl:text></xsl:otherwise>
</xsl:choose>
</span>
</td>
<td class="lineTableTd" align="right">
<xsl:for-each select="./cac:TaxTotal/cac:TaxSubtotal"><span><xsl:text>%</xsl:text><xsl:value-of select="cbc:Percent"/></span></xsl:for-each>
</td>
<td class="lineTableTd" align="right">
<span>
<xsl:value-of select="format-number(./cbc:LineExtensionAmount, '###.##0,####', 'european')"/><xsl:text> </xsl:text>
<xsl:if test="./cbc:LineExtensionAmount/@currencyID">
<xsl:if test="./cbc:LineExtensionAmount/@currencyID = 'TRL' or ./cbc:LineExtensionAmount/@currencyID = 'TRY'"><xsl:text>TL</xsl:text></xsl:if>
<xsl:if test="./cbc:LineExtensionAmount/@currencyID != 'TRL' and ./cbc:LineExtensionAmount/@currencyID != 'TRY'"><xsl:value-of select="./cbc:LineExtensionAmount/@currencyID"/></xsl:if>
</xsl:if>
</span>
</td>
</tr>
</xsl:template>
<xsl:template name="Curr_Type">
<xsl:value-of select="format-number(., '###.##0,00', 'european')"/>
<xsl:if test="@currencyID">
<xsl:text> </xsl:text>
<xsl:choose>
<xsl:when test="@currencyID = 'TRL' or @currencyID = 'TRY'"><xsl:text>TL</xsl:text></xsl:when>
<xsl:otherwise><xsl:value-of select="@currencyID"/></xsl:otherwise>
</xsl:choose>
</xsl:if>
</xsl:template>
</xsl:stylesheet>
