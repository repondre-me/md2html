---
title: "EDI and GS1: Electronic Data Interchange Standards"
theme: dark
tocDepth: 3
numberHeadings: true
---

# EDI and GS1: Electronic Data Interchange Standards

## What Is EDI and GS1?

### What Is EDI?

**Electronic Data Interchange (EDI)** is the computer-to-computer exchange of business documents in a standardised electronic format between trading partners. EDI replaces paper-based processes like purchase orders, invoices, and despatch advices with structured electronic messages, reducing manual data entry, errors, and processing time.

EDI is not email attachments or PDFs — it is a structured, machine-readable format where each piece of information (item code, quantity, price, date) occupies a defined position in the message, allowing the receiver's system to process it automatically.

### What Is GS1?

**GS1** is a neutral, not-for-profit organisation that develops and maintains global standards for business communication. GS1 standards operate on three layers:

| Layer | Focus | Examples |
|-------|-------|----------|
| **Identify** | Unique identification keys for business entities | GTIN, GLN, SSCC |
| **Capture** | Barcode and RFID data carriers | EAN/UPC, GS1-128, EPC/RFID |
| **Share** | Electronic exchange of business data | EANCOM, GS1 XML, GDSN |

> **GS1 EDI** sits in the **Share** layer. It integrates electronic information sent between trading partners with the physical flow of goods by using GS1 identification keys (GTIN, GLN, SSCC) as the common language across all messages.

### Common Use Cases

| Scenario | EDI Messages Involved |
|----------|-----------------------|
| **Retail ordering** | PRICAT → ORDERS → ORDRSP → DESADV → RECADV → INVOIC |
| **Cross-border logistics** | IFTMIN → IFTMBC → DESADV → RECADV → IFTSTA |
| **Healthcare supply chain** | ORDERS → DESADV → INVOIC + GS1 Healthcare identifier extension |
| **Transport & warehousing** | HANMOV → INSDES → DESADV → RECADV → RETANN |
| **Financial reconciliation** | INVOIC → COMDIS → REMADV → PAYMUL — COACSU |

---

## GS1 EDI Standards Overview

### EANCOM (UN/EDIFACT Subset)

**GS1 EANCOM** is a GS1 subset of the **UN/EDIFACT** standard (United Nations Electronic Data Interchange for Administration, Commerce and Transport). It contains only the message elements required by business applications and mandated by the syntax — omitting optional elements not relevant to GS1 users.

Key characteristics:

- Based on **UN/EDIFACT D.16B** syntax
- Two active syntax editions: **Syntax 3** (2022) and **Syntax 4**
- Integrates GS1 identification keys (GTIN, GLN, SSCC) so that codes are recognised globally
- Used across retail, healthcare, transport, and technical industries
- Ready-to-use — eliminates the work of adapting the full UN/EDIFACT standard

> **Data format**: EANCOM messages use the UN/EDIFACT syntax — variable-length records with segment tags and element separators (typically `+` for element separation and `'` for segment termination). The messages are transmitted as plain text files, often compressed and sent via AS2, AS4, or SFTP.

### GS1 XML

**GS1 XML** is an alternative XML-based EDI standard that provides the same business semantics as EANCOM but uses XML syntax. It is designed for organisations that prefer XML-based integration, offering:

- Well-formed XML documents with XSD schemas
- Same GS1 business message definitions as EANCOM
- SOAP and REST-based transport options
- Support for Syntax 3 and Syntax 4 message versions

### GS1 eCom

GS1 eCom is the umbrella term covering both **EANCOM** and **GS1 XML**. Both standards carry the same business content — the choice is purely a syntax preference. GS1 provides implementation guidelines for both forms.

### Comparison

| Aspect | EANCOM (UN/EDIFACT) | GS1 XML |
|--------|---------------------|---------|
| **Syntax** | Fixed format, delimited | XML with XSD schemas |
| **File size** | Compact | Larger (verbose XML) |
| **Tooling** | Mature EDI translators | XML tools widely available |
| **Industry adoption** | Retail, transport, healthcare | Retail, GDSN |
| **Transport** | AS2, AS4, OFTP2, SFTP | AS4, SFTP, SOAP, REST |
| **Current edition** | 2022 (Syntax 3), Syntax 4 | 2022 (Syntax 3), Syntax 4 |

---

## EANCOM Message Structure

### Hierarchy

An EANCOM transmission follows a four-level hierarchy:

```
Interchange (UNB ... UNZ)
  └── Message (UNH ... UNT)
        └── Segment Group (SG)
              ├── Segment (e.g. NAD, LIN, QTY)
              │     └── Data Element (e.g. 7140, C186)
              │           └── Element Value (e.g. "54012345678901")
              └── Nested Segment Groups
```

### Interchange Level

| Segment | Name | Purpose |
|---------|------|---------|
| **UNB** | Interchange Header | Sender/receiver IDs (GLNs), date/time, interchange reference, syntax identifier |
| **(messages)** | — | One or more EANCOM messages |
| **UNZ** | Interchange Trailer | Message count, interchange reference |

### Message Level

| Segment | Name | Purpose |
|---------|------|---------|
| **UNH** | Message Header | Message type (e.g. ORDERS), version, release, controlling agency (GS1 = UN) |
| **(segments)** | — | Business content organised in segment groups |
| **UNT** | Message Trailer | Segment count, message reference |

### Segment Groups

Segments are grouped into logical clusters called **Segment Groups** (SG). For example, the ORDERS message uses SG1 for party identification (NAD segments), SG7 for line item detail (LIN, QTY, PRI, MOA), and so on.

### GS1 Keys as Identifiers

A defining feature of EANCOM is the use of GS1 keys to identify entities in the data elements:

| GS1 Key | EANCOM Usage | Example in EANCOM |
|---------|-------------|-------------------|
| **GTIN** (Global Trade Item Number) | Identifies products in LIN and PIA segments | 05401234567890 (14 digits) |
| **GLN** (Global Location Number) | Identifies parties in NAD segments (buyer, seller, delivery location) | 5401234567890 (13 digits) |
| **SSCC** (Serial Shipping Container Code) | Identifies logistic units in DESADV (PCI + GIN segments) | 354012345678901234 (18 digits) |

---

## GS1 EDI Messages by Business Process

The EANCOM Syntax 3 standard defines the following messages, grouped by business process:

### Master Data

| Message | Name | Purpose |
|---------|------|---------|
| **PARTIN** | Party Information | Exchange of trading partner details (name, address, GLN, contacts) |
| **PRICAT** | Price/Sales Catalogue | Product catalogue with prices, descriptions, GTINs |
| **PRODAT** | Product Data | Detailed product specifications and attributes |
| **PROINQ** | Product Inquiry | Request for product information |

### Ordering

| Message | Name | Purpose |
|---------|------|---------|
| **QUOTES** | Quotation | Supplier's quoted prices and terms |
| **REQOTE** | Request for Quotation | Buyer's request for pricing |
| **CNTCND** | Contractual Conditions | Framework agreements and contract terms |
| **ORDERS** | Purchase Order | Order for goods or services |
| **ORDRSP** | Purchase Order Response | Acknowledgement, acceptance, or rejection of an order |
| **ORDCHG** | Purchase Order Change Request | Request to modify an existing purchase order |
| **OSTENQ** | Order Status Enquiry | Query about order status |
| **OSTRPT** | Order Status Report | Status update on an order |

### Transport and Delivery

| Message | Name | Purpose |
|---------|------|---------|
| **DESADV** | Despatch Advice | Notification that goods have been despatched |
| **RECADV** | Receiving Advice | Confirmation of goods received |
| **INSDES** | Instruction to Despatch | Request to release goods for despatch |
| **HANMOV** | Cargo/Goods Handling and Movement | Internal warehouse movement or cross-docking |
| **IFTMIN** | Transport Instruction | Transport order specifying pick-up and delivery |
| **IFTMBF** | Firm Booking | Confirmed transport booking |
| **IFTMBC** | Booking Confirmation | Acceptance of a transport booking |
| **IFTSTA** | Transport Status | Status update during transport |
| **IFCSUM** | Forwarding and Consolidation Summary | Consolidated shipment summary |
| **IFTMAN** | Arrival Notice | Notification of arrival |
| **RETANN** | Announcement of Return | Notification of returned goods |
| **RETINS** | Instruction for Return | Request to accept returned goods |

### Financial

| Message | Name | Purpose |
|---------|------|---------|
| **INVOIC** | Invoice | Commercial invoice for goods or services |
| **COMDIS** | Commercial Dispute | Dispute regarding an invoice |
| **REMADV** | Remittance Advice | Notification of payment |
| **PAYMUL** | Multiple Payment Order | Bulk payment instruction |
| **COACSU** | Commercial Account Summary | Period account summary |
| **TAXCON** | Tax Control | Tax-related information |

### Report and Planning

| Message | Name | Purpose |
|---------|------|---------|
| **DELFOR** | Delivery Schedule | Just-in-time delivery schedule |
| **SLSRPT** | Sales Data Report | Point-of-sale or sales data |
| **SLSFCT** | Sales Forecast Report | Predicted future sales |
| **INVRPT** | Inventory Report | Current stock levels |
| **MSCONS** | Metered Services Consumption | Utility/consumption data |
| **QALITY** | Quality Data | Quality inspection results |

### System

| Message | Name | Purpose |
|---------|------|---------|
| **CONTRL** | Syntax and Service Report | Syntax-level acknowledgement and error report |
| **APERAK** | Application Error and Acknowledgement | Application-level acknowledgement |
| **GENRAL** | General Message | Free-format message for non-standard data |

---

## Key Messages in Detail

### ORDERS — Purchase Order

The most widely used EANCOM message. A buyer sends ORDERS to a supplier to order goods or services.

**Key segments:**

| Segment | Role | Example |
|---------|------|---------|
| **BGM** | Beginning of message | `BGM+220::9+ORD-12345+9'` |
| **DTM** | Date/time | `DTM+137:20260622:102'` (document date) |
| **SG1 (NAD)** | Parties | Buyer GLN, seller GLN, delivery location GLN |
| **SG2 (RFF)** | References | Contract number, quote reference |
| **SG7 (LIN)** | Line item — GTIN | `LIN+1++54012345678901:SRV'` |
| **SG7 (QTY)** | Ordered quantity | `QTY+21:500:PCE'` |
| **SG7 (PRI)** | Net price | `PRI+AAA:12.50::KGM'` |
| **SG7 (MOA)** | Monetary amount | `MOA+203:6250.00'` |
| **CNT** | Control total | Total line items, total quantity |
| **UNT** | Message trailer | Segment count + message reference |

**Example (simplified):**

```
UNB+UNOC:3+5401234567890:14+5098765432109:14+220622:1200+REF001'
UNH+1+ORDERS:D:16B:UN:EAN011'
BGM+220::9+PO-20260622+9'
DTM+137:20260622:102'
NAD+BY+5401234567890::9'
NAD+SE+5098765432109::9'
LIN+1++54012345678901:SRV'
QTY+21:500:PCE'
PRI+AAA:12.50'
MOA+203:6250.00'
LIN+2++54012345678918:SRV'
QTY+21:200:PCE'
PRI+AAA:8.75'
MOA+203:1750.00'
CNT+2:2'
UNT+15+1'
UNZ+1+REF001'
```

> **Key point**: Each line item ships the GTIN of the product. The buyer and seller are identified by their GLNs in the NAD segments. No textual product descriptions are needed — the GTIN is the master key.

### DESADV — Despatch Advice

The supplier sends DESADV when goods are shipped. It informs the buyer what was shipped, when, how, and on which logistic units.

**Key segments:**

| Segment | Role |
|---------|------|
| **BGM** | `BGM+351::9+DES-001'` (despatch advice) |
| **DTM** | Despatch date, delivery date |
| **SG1 (NAD)** | Despatcher, delivery location |
| **SG4 (RFF)** | Purchase order reference |
| **SG10 (CPS)** | Hierarchical packaging structure |
| **SG11 (PAC)** | Package type (pallet, case, etc.) |
| **SG12 (PCI+GIN)** | SSCC for each logistic unit |
| **SG14 (LIN)** | GTIN of despatched products |
| **SG14 (QTY)** | Despatched quantity |
| **UNT** | Trailer |

**Example (simplified):**

```
UNB+UNOC:3+5098765432109:14+5401234567890:14+220622:1400+DES002'
UNH+1+DESADV:D:16B:UN:EAN010'
BGM+351::9+DES-20260622-001+9'
DTM+11:20260622:102'
NAD+SF+5098765432109::9'
NAD+ST+5401234567890::9'
RFF+ON+PO-20260622'
CPS+1'
PAC+1+201:::CT'
PCI+33E'
GIN+SSCC+354012345678901234'
CPS+2+1'
PAC+2+201:::CT'
LIN+1++54012345678901:SRV'
QTY+12:500:PCE'
UNT+15+1'
UNZ+1+DES002'
```

The CPS/PAC/PCI segments describe the packaging hierarchy — which SSCCs contain which GTINs and quantities. This enables the receiver to verify deliveries against SSCC scans.

### RECADV — Receiving Advice

The buyer sends RECADV after receiving and checking the goods. It confirms what was received, what was accepted, and what was rejected or damaged.

**Key segments:**

| Segment | Role |
|---------|------|
| **BGM** | `BGM+631::9+REC-001'` (receiving advice) |
| **RFF** | Reference to DESADV and ORDERS |
| **SG2 (NAD)** | Receiver, despatcher |
| **SG8 (LIN)** | GTIN of received product |
| **SG8 (QTY)** | Received quantity, accepted quantity, rejected quantity |
| **SG12 (PCI+GIN)** | SSCC reference |

### INVOIC — Invoice

The supplier sends INVOIC to bill for goods or services delivered.

**Key segments:**

| Segment | Role |
|---------|------|
| **BGM** | `BGM+380::9+INV-001'` (invoice) |
| **DTM** | Invoice date, due date, period |
| **SG1 (NAD)** | Seller (invoicing party), buyer, payer |
| **SG2 (RFF)** | Purchase order reference, DESADV reference |
| **SG24 (LIN)** | GTIN of invoiced item |
| **SG24 (QTY)** | Invoiced quantity |
| **SG24 (PRI)** | Unit price |
| **SG24 (MOA)** | Line amount, tax amount |
| **SG33 (TAX)** | VAT/tax breakdown |
| **SG50 (MOA)** | Total invoice amount, payment terms |

### PRICAT — Price/Sales Catalogue

The supplier sends PRICAT to publish their current product catalogue — GTINs, descriptions, prices, and effective dates.

**Key segments:**

| Segment | Role |
|---------|------|
| **BGM** | `BGM+9::9+CAT-001'` (catalogue) |
| **DTM** | Effective dates, expiry dates |
| **SG1 (NAD)** | Catalogue provider |
| **SG6 (LIN)** | GTIN of catalogue item |
| **SG6 (PIA)** | Additional product IDs (e.g. manufacturer part number) |
| **SG6 (IMD)** | Item description |
| **SG7 (QTY)** | Pack size, minimum order quantity |
| **SG7 (PRI)** | Catalogue price, trade discount tiers |

### PARTIN — Party Information

Trading partners exchange PARTIN to share GLNs and party details. This is typically exchanged once (or updated when changes occur) before any transaction messages flow.

**Key segments:**

| Segment | Role |
|---------|------|
| **BGM** | `BGM+36::9+PIN-001'` (party info) |
| **SG1 (NAD)** | Party GLN, name, address |
| **SG1 (CTA)** | Contact person |
| **SG1 (COM)** | Communication (phone, fax, email) |
| **SG2 (RFF)** | Tax identifier, DUNS number |

---

## EDI Communication Protocols

EDI messages must be transported between trading partners. The following protocols are commonly used:

| Protocol | Type | Security | Reliability | Common Use |
|----------|------|----------|-------------|------------|
| **AS2** | HTTP(S) | S/MIME encryption + digital signature | MDN (Message Disposition Notification) | Retail, CPG (Walmart, Target, etc.) |
| **AS4** | Web services (ebMS) | WS-Security + encryption | Receipt + non-repudiation | European retail, healthcare |
| **OFTP2** | TCP/IP | Encryption + digital signature | End-to-end acknowledgement | Automotive (VDA), European retail |
| **SFTP** | File transfer | SSH key/password | None in-protocol — relies on file check | General purpose |
| **SOAP (GS1 XML)** | HTTP(S) | WS-Security | SOAP response | GDSN, XML-based EDI |

> **AS2** is the dominant protocol in North American retail. **AS4** is increasingly mandated for European healthcare and public procurement. **OFTP2** is widely used in the German automotive supply chain.

---

## Implementation

### Getting Started

The GS1 implementation roadmap follows these steps:

1. **Obtain a GLN** for your organisation — this is your identifier in all EDI messages
2. **Assign GTINs** to your products (GS1 Company Prefix → GTIN allocation)
3. **Choose your EDI standard** — EANCOM (UN/EDIFACT) or GS1 XML
4. **Select a communication protocol** — AS2, AS4, OFTP2, or SFTP
5. **Set up an EDI translator** — commercial or open-source solution that maps between your internal data format and EDI messages
6. **Exchange PARTIN** with your trading partner to share GLNs and contact details
7. **Test and certify** — typically an end-to-end test of message pairs (ORDERS ↔ ORDRSP, DESADV ↔ RECADV)
8. **Go live** — migrate from parallel paper/EDI to live-only EDI

> **Implementation guidelines** are available at [gs1.org/ecom-implementation](https://www.gs1.org/standards/ecom-implementation). GS1 recommends working with a GS1 Member Organisation for local support and certification.

### EDI Translator Architecture

```
ERP/WMS (your internal system)
    │
    ▼
EDI Translator (maps data ↔ EDI format)
    │
    ├── Outbound: Internal format → EANCOM/XML → send
    └── Inbound: Receive → EANCOM/XML → Internal format
    │
    ▼
Communication Adapter (AS2, AS4, SFTP, ...)
    │
    ▼
Trading Partner (buyer/supplier)
```

### Best Practices

| Practice | Details |
|----------|---------|
| **Use GS1 keys consistently** | Always use GTIN, GLN, SSCC in all EDI messages — never substitute internal codes |
| **Agree message pair flows** | Define exactly which messages will be exchanged, in what sequence, and expected response times |
| **Validate early** | Use GS1 validation tools before going live with a partner |
| **Handle acknowledgements** | Always process CONTRL (syntax level) and APERAK/ORDRSP (business level) responses |
| **Design for change** | GTINs and GLNs change — your system must handle updates via PRICAT and PARTIN |
| **Monitor transmission** | Log all send/receive events; MDN receipts for AS2, file detection for SFTP |
| **Plan for 1:Many** | A single EDI implementation connects to many trading partners — design for multi-tenant mapping |
| **Respect business cycles** | Some partners only process EDI on specific schedules; plan time-windows and deadlines |

### Common Pitfalls

| Pitfall | Impact |
|---------|--------|
| GTIN/GLN mismatch between EDI and internal system | Order fails to process — manual intervention required |
| Incorrect UN/EDIFACT syntax version | Receiver CONTRL error — message rejected |
| Missing CONTRL/APERAK handling | Unacknowledged messages — no visibility into failures |
| SSCC not assigned before DESADV | Inconsistent logistic unit tracking in supply chain |
| No DESADV before RECADV | Receiving team cannot pre-stage for inbound goods |

---

## References

- **GS1 EANCOM Standard:** [https://www.gs1.org/standards/eancom](https://www.gs1.org/standards/eancom) — Official GS1 EANCOM page with specification and message definitions
- **How GS1 EANCOM Works:** [https://www.gs1.org/how-gs1-eancom-works](https://www.gs1.org/how-gs1-eancom-works) — Business context and benefits of EANCOM
- **GS1 EANCOM Syntax 3 (2022):** [https://www.gs1.org/eancom/syntax-3](https://www.gs1.org/eancom/syntax-3) — Full message catalogue for UN/EDIFACT D.16B-based edition
- **GS1 EANCOM Syntax 4:** [https://www.gs1.org/standards/edi/eancom](https://www.gs1.org/standards/edi/eancom) — Next-generation EANCOM syntax edition
- **GS1 EDI Implementation:** [https://www.gs1.org/standards/ecom-implementation](https://www.gs1.org/standards/ecom-implementation) — Getting started guide and implementation resources
- **GS1 EDI Standards Overview:** [https://www.gs1.org/standards/edi](https://www.gs1.org/standards/edi) — Full GS1 EDI portfolio including EANCOM and GS1 XML
- **GS1 Identification Keys:** [https://www.gs1.org/id-keys](https://www.gs1.org/id-keys) — GTIN, GLN, SSCC and other GS1 key standards
- **GTIN (Global Trade Item Number):** [https://www.gs1.org/standards/id-keys/gtin](https://www.gs1.org/standards/id-keys/gtin) — GTIN specification and allocation rules
- **UN/EDIFACT Standard:** [https://unece.org/trade/uncefact](https://unece.org/trade/uncefact) — United Nations rules for EDI for Administration, Commerce and Transport
- **GS1 General Specifications:** [https://www.gs1.org/genspecs](https://www.gs1.org/genspecs) — Barcode and data carrier standards (Capture layer)
