# Optica universal DOCX · local template contract

Source C:\Users\lihao\Downloads\universal-template.docx | SHA-256 311e46ff6938f522a6e120cb22d9ad84f73b05bda206bfae4e8478f49cfd972a. Local reference copy is identical. Six pages rendered with Word 16.0, build 20625. Compare render/p-1.png through p-6.png. Inventory package.json, original numbering in numbering.xml, first sample of each paragraph role in examples.json and style.json. Original first page, continuation page, caption and image page, three-rule table page, back matter and references inspected as separate patterns.

One portrait US letter section, one column, margins and header offsets given below in twentieths of a point. No recurring header or footer in the source. Preserve page geometry. Add internal status and page number in unused margin. Rebuild the entire sample body from real named paragraph styles. Remove sample metadata, external hyperlinks, bookmarks, example figure and tables. No contact, rights, financial or conflict assertions to be inherited. Preserve listed unmodified package parts byte-for-byte. Relevant OOXML elements by style and table grid follow. Empty source slots may be repeated as needed. All native inline figures keep the next caption. Use centered three-rule tables, right-align numeric columns and repeat headers. Use native OMML for formulas, including structured scripts and sums. Retain reference number list, and consistent section labels. Provide CJK font fallback in the Chinese and workbook editions. Render and check all pages of all editions. Verify unchanged reference checksum after build.

## Page geometry

<sectPr><pgSz w="12240" h="15840" code="1"/><pgMar top="1872" right="2347" bottom="1872" left="2347" header="720" footer="720" gutter="0"/><cols space="720"/><docGrid linePitch="360"/></sectPr>

## Slot map

1. Title, author, affiliation, email and abstract each replace the matching original front block with a new paragraph of that style. Preserve bold abstract label. All multiple-author example variants are removed.
2. Headers 1 and 2, first and subsequent text, figures, captions, equations and tables repeat through the manuscript. Use a single inline graphic per figure. Remove instructions and all sample captions.
3. Back matter and bibliography replace all examples, retaining the proper run-in titles, reference style and order. Use an internal disclosure marked for confirmation. Author workbook preserves blanks explicitly.
4. Numbering, spacing, indentation, fonts, tab stops, paragraph keep rules and character properties inherit from the styles below. Page flow may be constrained with keepNext, keepLines and pageBreakBefore. No latent template text in text boxes or headers. Source inventory of controls, drawings, text boxes and fields (0, 1, 0, 1).

## Source table 2

<tblPr><tblW w="4556" type="dxa"/><jc val="center"/><tblBorders><top val="single" sz="4" space="0" color="auto"/><left val="single" sz="4" space="0" color="auto"/><bottom val="single" sz="4" space="0" color="auto"/><right val="single" sz="4" space="0" color="auto"/><insideH val="single" sz="4" space="0" color="auto"/><insideV val="single" sz="4" space="0" color="auto"/></tblBorders><tblLayout type="fixed"/><tblLook val="0000" firstRow="0" lastRow="0" firstColumn="0" lastColumn="0" noHBand="0" noVBand="0"/></tblPr>
<tblGrid><gridCol w="976"/><gridCol w="880"/><gridCol w="810"/><gridCol w="270"/><gridCol w="828"/><gridCol w="792"/></tblGrid>

## Named styles

<style type="paragraph" customStyle="1" styleId="01Title"><name val="01. Title"/><basedOn val="Normal"/><next val="02Author"/><rsid val="000615EE"/><pPr><spacing after="0" line="240" lineRule="auto"/></pPr><rPr><rFonts ascii="Arial" hAnsi="Arial"/><b/><spacing val="10"/><kern val="32"/><sz val="32"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="02Author-BOE"><name val="02. Author - BOE"/><basedOn val="01Title"/><next val="03AuthorAffiliation"/><rsid val="000615EE"/><pPr><spacing before="240" after="80"/></pPr><rPr><smallCaps/><color val="7C130E"/><spacing val="0"/><kern val="0"/><sz val="24"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="10BodySubsequentParagraph"><name val="10. Body Subsequent Paragraph"/><basedOn val="09BodyFirstParagraph"/><qFormat/><rsid val="00A568B6"/><pPr><spacing before="0"/><ind firstLine="288"/></pPr></style>

<style type="paragraph" customStyle="1" styleId="03AuthorAffiliation"><name val="03. Author Affiliation"/><basedOn val="NoSpacing"/><next val="04Email"/><qFormat/><rsid val="00CE587E"/><rPr><rFonts ascii="Times New Roman" hAnsi="Times New Roman"/><i/><sz val="18"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="02Author-OE"><name val="02. Author - OE"/><basedOn val="02Author-BOE"/><next val="03AuthorAffiliation"/><rsid val="00CE587E"/><rPr><color val="943634"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="02Author-OME"><name val="02. Author - OME"/><basedOn val="02Author-BOE"/><next val="03AuthorAffiliation"/><rsid val="00416CDD"/><rPr><color val="1478B6"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="04Email"><name val="04. Email"/><basedOn val="03AuthorAffiliation"/><next val="06AbstractBody"/><qFormat/><rsid val="00416CDD"/><rPr><color val="2E2EB1"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="25ReferenceSectionHeader"><name val="25. Reference Section Header"/><next val="26References"/><qFormat/><rsid val="00AD0FE4"/><pPr><spacing before="120" after="120" line="240" lineRule="auto"/></pPr><rPr><rFonts ascii="Arial" hAnsi="Arial"/><b/><sz val="18"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="06AbstractBody"><name val="06. Abstract Body"/><next val="07Copyright"/><qFormat/><rsid val="00BF64A9"/><pPr><spacing before="240" after="0" line="240" lineRule="auto"/><jc val="both"/></pPr><rPr><rFonts ascii="Times New Roman" hAnsi="Times New Roman"/><color val="000000" themeColor="text1"/><sz val="20"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="07Copyright"><name val="07. Copyright"/><basedOn val="06AbstractBody"/><next val="08SectionHeader1"/><rsid val="0036209C"/><pPr><spacing after="240"/></pPr><rPr><rFonts ascii="Arial" hAnsi="Arial"/><sz val="16"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="26References"><name val="26. References"/><qFormat/><rsid val="00C90584"/><pPr><numPr><numId val="1"/></numPr><spacing after="0" line="240" lineRule="auto"/></pPr><rPr><rFonts ascii="Times New Roman" hAnsi="Times New Roman"/><sz val="16"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="08SectionHeader1"><name val="08 Section Header 1"/><next val="09BodyFirstParagraph"/><qFormat/><rsid val="00BF64A9"/><pPr><numPr><numId val="5"/></numPr><spacing before="120" after="0" line="240" lineRule="auto"/></pPr><rPr><rFonts ascii="Arial" hAnsi="Arial"/><b/><sz val="20"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="09BodyFirstParagraph"><name val="09. Body First Paragraph"/><basedOn val="06AbstractBody"/><next val="10BodySubsequentParagraph"/><qFormat/><rsid val="00BF64A9"/><pPr><spacing before="120"/></pPr></style>

<style type="paragraph" customStyle="1" styleId="08SectionHeader2"><name val="08. Section Header 2"/><basedOn val="08SectionHeader1"/><next val="09BodyFirstParagraph"/><qFormat/><rsid val="00A568B6"/><pPr><numPr><numId val="0"/></numPr></pPr><rPr><b val="0"/><i/></rPr></style>

<style type="paragraph" customStyle="1" styleId="08SectionHeader3"><name val="08. Section Header 3"/><basedOn val="08SectionHeader2"/><next val="09BodyFirstParagraph"/><qFormat/><rsid val="005A33E2"/><rPr><i val="0"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="20FundingSectionHeader"><name val="20. Funding Section Header"/><basedOn val="08SectionHeader1"/><next val="21AcknowledgmentsSectionHeader"/><qFormat/><rsid val="00BA2412"/><pPr><numPr><numId val="0"/></numPr><spacing after="120"/><ind left="360" hanging="360"/></pPr><rPr><sz val="18"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="21AcknowledgmentsSectionHeader"><name val="21. Acknowledgments Section Header"/><basedOn val="20FundingSectionHeader"/><next val="22DisclosuresSectionHeader"/><qFormat/><rsid val="00A55B30"/></style>

<style type="paragraph" customStyle="1" styleId="12FigureCaptionShort"><name val="12. Figure Caption Short"/><basedOn val="09BodyFirstParagraph"/><next val="10BodySubsequentParagraph"/><qFormat/><rsid val="00FD5E0D"/><pPr><spacing after="120"/><ind left="720" right="720"/><jc val="center"/></pPr><rPr><sz val="16"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="12FigureCaptionLong"><name val="12. Figure Caption Long"/><basedOn val="12FigureCaptionShort"/><next val="10BodySubsequentParagraph"/><qFormat/><rsid val="00FD5E0D"/><pPr><jc val="both"/></pPr></style>

<style type="paragraph" customStyle="1" styleId="14TableCaption"><name val="14. Table Caption"/><basedOn val="09BodyFirstParagraph"/><next val="15TableBody"/><qFormat/><rsid val="0048331C"/><pPr><spacing before="240" after="160"/><jc val="center"/></pPr><rPr><b/><sz val="16"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="13Equation"><name val="13. Equation"/><basedOn val="10BodySubsequentParagraph"/><next val="10BodySubsequentParagraph"/><qFormat/><rsid val="00176184"/><pPr><tabs><tab val="center" pos="4320"/><tab val="right" pos="7560"/></tabs><spacing before="120"/><ind firstLine="0"/><jc val="left"/></pPr></style>

<style type="paragraph" customStyle="1" styleId="16TableFootnote"><name val="16. Table Footnote"/><basedOn val="09BodyFirstParagraph"/><next val="10BodySubsequentParagraph"/><rsid val="00432E94"/><pPr><spacing after="120"/></pPr><rPr><sz val="16"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="15TableBody"><name val="15. Table Body"/><basedOn val="09BodyFirstParagraph"/><next val="10BodySubsequentParagraph"/><qFormat/><rsid val="0048331C"/><pPr><spacing before="0" after="80"/></pPr><rPr><sz val="16"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="19ListNumber1"><name val="19. List Number 1"/><basedOn val="10BodySubsequentParagraph"/><rsid val="00FC5DCC"/><pPr><numPr><numId val="7"/></numPr><spacing before="120"/></pPr></style>

<style type="paragraph" customStyle="1" styleId="05WebAddress"><name val="05. Web Address"/><basedOn val="04Email"/><next val="06AbstractBody"/><rsid val="00CB0396"/></style>

<style type="paragraph" customStyle="1" styleId="11Figure"><name val="11. Figure"/><basedOn val="09BodyFirstParagraph"/><next val="12FigureCaptionLong"/><qFormat/><rsid val="00FD5E0D"/><pPr><jc val="center"/></pPr><rPr><sz val="16"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="19ListNumber2"><name val="19. List Number 2"/><basedOn val="19ListNumber1"/><rsid val="00EC0262"/><pPr><numPr><numId val="8"/></numPr></pPr></style>

<style type="paragraph" customStyle="1" styleId="18ListUnnumbered"><name val="18. List Unnumbered"/><basedOn val="19ListNumber1"/><rsid val="00062D82"/><pPr><numPr><numId val="0"/></numPr><ind left="360"/></pPr></style>

<style type="paragraph" customStyle="1" styleId="17ListBulleted"><name val="17. List Bulleted"/><basedOn val="18ListUnnumbered"/><rsid val="00A035D7"/><pPr><numPr><numId val="9"/></numPr></pPr></style>

<style type="paragraph" customStyle="1" styleId="02Author-AO"><name val="02. Author - AO"/><basedOn val="02Author-BOE"/><next val="03AuthorAffiliation"/><qFormat/><rsid val="003A0A44"/><rPr><color val="auto"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="02Author-JOSAA"><name val="02. Author - JOSAA"/><basedOn val="02Author-AO"/><next val="03AuthorAffiliation"/><rsid val="005F4008"/><rPr><color val="4C265B"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="02Author-JOSAB"><name val="02. Author - JOSAB"/><basedOn val="02Author-JOSAA"/><next val="03AuthorAffiliation"/><rsid val="005F4008"/><rPr><color val="16A14C"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="02Author-Optica"><name val="02. Author - Optica"/><basedOn val="02Author-JOSAA"/><next val="03AuthorAffiliation"/><rsid val="005F4008"/><rPr><color val="007B4A"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="02Author-OL"><name val="02. Author - OL"/><basedOn val="02Author-Optica"/><next val="03AuthorAffiliation"/><rsid val="005F4008"/><rPr><color val="254982"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="22DisclosuresSectionHeader"><name val="22. Disclosures Section Header"/><basedOn val="21AcknowledgmentsSectionHeader"/><next val="23DataAvailabilitySectionHeader"/><qFormat/><rsid val="007F35CC"/></style>

<style type="paragraph" customStyle="1" styleId="08SectionHeader10"><name val="08. Section Header 1"/><next val="09BodyFirstParagraph"/><qFormat/><rsid val="00497360"/><pPr><spacing before="120" after="0" line="240" lineRule="auto"/><ind left="360" hanging="360"/></pPr><rPr><rFonts ascii="Arial" hAnsi="Arial"/><b/><sz val="20"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="02Author-AOP"><name val="02. Author - AOP"/><basedOn val="02Author-AO"/><rsid val="00092896"/><rPr><color val="8F043A"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="02Author-PRJ"><name val="02. Author - PRJ"/><basedOn val="02Author-Optica"/><rsid val="00BD2F0B"/><rPr><color val="7E2C2E"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="02Author"><name val="02. Author"/><basedOn val="02Author-AO"/><next val="03AuthorAffiliation"/><rsid val="00974BEF"/><rPr><color val="595959" themeColor="text1" themeTint="A6"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="02Author-OSAC"><name val="02. Author - OSAC"/><basedOn val="02Author-OME"/><next val="03AuthorAffiliation"/><rsid val="00D07434"/><rPr><color val="006E90"/></rPr></style>

<style type="paragraph" customStyle="1" styleId="23DataAvailabilitySectionHeader"><name val="23. Data Availability Section Header"/><basedOn val="22DisclosuresSectionHeader"/><rsid val="00BA2412"/></style>

<style type="paragraph" customStyle="1" styleId="24SupplementalDocumentSection"><name val="24. Supplemental Document Section"/><basedOn val="23DataAvailabilitySectionHeader"/><next val="25ReferenceSectionHeader"/><rsid val="00E321F1"/></style>

<style type="paragraph" customStyle="1" styleId="20Reference"><name val="20 Reference"/><basedOn val="Normal"/><qFormat/><rsid val="00A001CE"/><pPr><autoSpaceDE val="0"/><autoSpaceDN val="0"/><adjustRightInd val="0"/><spacing after="0" line="240" lineRule="auto"/><ind left="360" hanging="216"/></pPr><rPr><rFonts ascii="Calibri" eastAsia="Times New Roman" hAnsi="Calibri" cs="AdvOT9cb306be.B"/><spacing val="-6"/><sz val="17"/><szCs val="18"/></rPr></style>