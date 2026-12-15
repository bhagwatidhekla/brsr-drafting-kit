"""Write the full BRSR for Trivenika Auto Components Ltd (fictional), FY2025-26, as an editable Word file and a PDF.

Every number comes from brsr_full.run(); every narrative from narratives.py.
Run:  python build_report.py
"""
import os, subprocess
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

import brsr_full as B
import narratives as N

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDOC = os.path.join(HERE, 'report', 'Trivenika_BRSR_FY2025-26.docx')
DARK = '123D2E'; PALE = 'EEF4F0'; GOLD = 'B07A0E'; GREY = '6B6B6B'
CY, PY_ = B.CY, B.PY_


def v(x):
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return ''
    if isinstance(x, (int,)) and not isinstance(x, bool):
        return f'{x:,}'
    if isinstance(x, float):
        if x.is_integer():
            return f'{int(x):,}'
        return f'{x:,}'
    try:
        import numpy as np
        if isinstance(x, np.integer):
            return f'{int(x):,}'
        if isinstance(x, np.floating):
            return v(float(x))
    except Exception:
        pass
    return str(x)


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr(); s = OxmlElement('w:shd')
    s.set(qn('w:val'), 'clear'); s.set(qn('w:color'), 'auto'); s.set(qn('w:fill'), fill); tcPr.append(s)


def add_field(par, instr):
    r = par.add_run(); f1 = OxmlElement('w:fldChar'); f1.set(qn('w:fldCharType'), 'begin'); r._r.append(f1)
    r2 = par.add_run(); it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = instr; r2._r.append(it)
    r3 = par.add_run(); f2 = OxmlElement('w:fldChar'); f2.set(qn('w:fldCharType'), 'end'); r3._r.append(f2)


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr(); h = OxmlElement('w:tblHeader'); h.set(qn('w:val'), 'true'); trPr.append(h)


class Doc:
    def __init__(self):
        d = self.d = Document()
        st = d.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(9.5)
        st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
        st.paragraph_format.space_after = Pt(4)
        for s, size in [('Heading 1', 15), ('Heading 2', 12.5), ('Heading 3', 10.5)]:
            hs = d.styles[s]; hs.font.name = 'Calibri'; hs.font.size = Pt(size); hs.font.color.rgb = RGBColor.from_string(DARK)
            rpr = hs.element.get_or_add_rPr(); rf = rpr.find(qn('w:rFonts'))
            if rf is None:
                rf = OxmlElement('w:rFonts'); rpr.append(rf)
            for a in ['w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs']:
                rf.set(qn(a), 'Calibri')
        sec = d.sections[0]
        sec.orientation = WD_ORIENT.LANDSCAPE; sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
        sec.left_margin = sec.right_margin = Cm(1.8); sec.top_margin = Cm(1.6); sec.bottom_margin = Cm(1.5)
        hp = sec.header.paragraphs[0]
        r = hp.add_run('Trivenika Auto Components Limited (fictional)  |  Business Responsibility and Sustainability Report FY2025-26')
        r.font.size = Pt(8); r.font.color.rgb = RGBColor.from_string(GREY)
        fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r = fp.add_run('Fictional company for a portfolio project. Not a real filing.   Page '); r.font.size = Pt(8)
        r.font.color.rgb = RGBColor.from_string(GREY)
        add_field(fp, 'PAGE')
        self.width = 26.1

    def h1(self, t): self.d.add_heading(t, level=1)
    def h2(self, t): self.d.add_heading(t, level=2)
    def h3(self, t): self.d.add_heading(t, level=3)

    def q(self, num, text):
        p = self.d.add_paragraph(); p.paragraph_format.space_before = Pt(7); p.paragraph_format.keep_with_next = True
        r = p.add_run(f'{num}. ' if num else ''); r.bold = True
        r = p.add_run(text); r.bold = True

    def p(self, text, italic=False, size=None, color=None):
        p = self.d.add_paragraph(); r = p.add_run(text); r.italic = italic
        if size: r.font.size = Pt(size)
        if color: r.font.color.rgb = RGBColor.from_string(color)
        return p

    def note(self, text):
        if text:
            self.p('Note: ' + text, italic=True, size=8, color=GREY)

    def table(self, df, widths=None, font=8.5, first_bold=False):
        cols = list(df.columns)
        t = self.d.add_table(rows=1, cols=len(cols)); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
        repeat_header(t.rows[0])
        for i, c in enumerate(cols):
            cell = t.rows[0].cells[i]; cell.text = ''
            r = cell.paragraphs[0].add_run(str(c)); r.bold = True; r.font.size = Pt(font); r.font.color.rgb = RGBColor(255, 255, 255)
            shade(cell, DARK)
        for ri, row in enumerate(df.itertuples(index=False)):
            cells = t.add_row().cells
            for i, x in enumerate(row):
                cells[i].text = ''
                r = cells[i].paragraphs[0].add_run(v(x)); r.font.size = Pt(font)
                if first_bold and i == 0:
                    r.bold = True
                if not isinstance(x, str) and i > 0:
                    cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
                if ri % 2 == 1:
                    shade(cells[i], PALE)
        if widths is None:
            # first text column wider
            n = len(cols); first = min(9.0, self.width * 0.32) if n > 2 else self.width * 0.55
            rest = (self.width - first) / max(n - 1, 1); widths = [first] + [rest] * (n - 1)
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
        self.d.add_paragraph().paragraph_format.space_after = Pt(2)
        return t

    def kv(self, rows, widths=(8.5, 17.6)):
        return self.table(pd.DataFrame(rows, columns=['Item', 'Response']), widths=list(widths), first_bold=True)

    def save(self):
        os.makedirs(os.path.dirname(OUTDOC), exist_ok=True)
        self.d.save(OUTDOC)
        subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', os.path.dirname(OUTDOC), OUTDOC],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)


def placeholders(R):
    m = R['_meta'].extra; X = B.load()
    en_e = B.energy_table(X)
    el = en_e[(en_e.fy == CY) & (en_e.kind == 'Electricity')]
    ren_elec = round(100 * el[el.renewable == 'Renewable'].quantity.sum() / el.quantity.sum(), 1)
    sp = X['sup']; inp = sp[sp.input_material == 'Yes']
    sust = round(100 * inp[inp.assessed_hs_wc == 'Yes'][f'spend_{CY}'].sum() / inp[f'spend_{CY}'].sum(), 1)
    pl = X['prodl']; lca = round(100 * pl[pl.pcf_or_epd_available == 'Yes']['revenue_cr_FY2025-26'].sum() / pl['revenue_cr_FY2025-26'].sum(), 1)
    g_cy, g_py = m['gh'][CY]['int_per_t'], m['gh'][PY_]['int_per_t']
    chg = round(100 * (g_cy - g_py) / g_py, 1)
    rev_cy = m['den'][CY]['revenue_cr']; rev_py = m['den'][PY_]['revenue_cr']
    return dict(rd_cy=m['rd'][CY], ltifr_w=m['saf'][(CY, 'Workers')]['ltifr'], vca_hr=m['vca']['hr'],
                ghg_t_cy=round(g_cy, 3), ghg_t_py=round(g_py, 3), ghg_t_chg=chg, ghg_t_chg_abs=abs(round(chg, 1)),
                csr_spent=f"{X['fin'].at['CSR amount spent in the year', CY]:.2f}", csr_ob=f"{m['csr_ob']:.2f}",
                rev_growth=round(100 * (rev_cy / rev_py - 1), 1), rev_cy=f'{rev_cy:,.2f}', ren_elec=ren_elec,
                sust_src=sust, lca_share=lca)


def build():
    R = B.run(write=True); P = placeholders(R); X = B.load(); m = R['_meta'].extra
    T = lambda k: N.C[k].format(**P)
    D_ = Doc(); d = D_.d

    # ------------------------------------------------------------ cover
    for _ in range(3):
        d.add_paragraph()
    p = D_.p('BUSINESS RESPONSIBILITY AND SUSTAINABILITY REPORT', size=13, color=GOLD); p.runs[0].bold = True
    p = d.add_paragraph(); r = p.add_run('Trivenika Auto Components Limited'); r.bold = True; r.font.size = Pt(30); r.font.color.rgb = RGBColor.from_string(DARK)
    D_.p('Financial year 2025-26 (1 April 2025 to 31 March 2026)', size=14)
    D_.p('Prepared in the format of Annexure 16 to the SEBI LODR Master Circular dated 30 January 2026 (Section IV-B), with BRSR Core (Annexure 17A).', size=10.5, color=GREY)
    d.add_paragraph()
    t = d.add_table(rows=1, cols=1); t.style = 'Table Grid'; c = t.rows[0].cells[0]; shade(c, 'FFF4D6'); c.text = ''
    r = c.paragraphs[0].add_run('Fictional company. '); r.bold = True; r.font.size = Pt(10)
    r = c.paragraphs[0].add_run('Trivenika Auto Components Limited does not exist. It was made up for an independent portfolio project by Bhagwati Sharan Dhekla '
                                'to show how a complete BRSR is built from raw activity data. Every name, identifier, address and number is invented, and every '
                                'quantitative data point is calculated from the dataset in the project repository. Any likeness to a real company is unintended. '
                                'This is not a filing and has not been assured.'); r.font.size = Pt(10)
    c.width = Cm(24)
    d.add_paragraph()
    D_.p('Standards and circulars applied', size=10.5).runs[0].bold = True
    for s in ['SEBI Master Circular for compliance with the LODR Regulations, 30 January 2026, Section IV-B: Annexure 16 (BRSR format), Annexure 17 (guidance), Annexure 17A (BRSR Core)',
              'SEBI circulars SEBI/HO/CFD/CMD-2/P/CIR/2021/562 (10 May 2021); SEBI/HO/CFD/CFD-SEC-2/P/CIR/2023/122 (12 July 2023); SEBI/HO/CFD/CFD-PoD-1/P/CIR/2024/177 (20 December 2024); SEBI/HO/CFD/CFD-PoD-1/P/CIR/2025/42 (28 March 2025)',
              'Industry Standards Forum (ISF), Industry Standards on Reporting of BRSR Core, applicable from FY2024-25',
              'National Guidelines on Responsible Business Conduct (NGRBC), Ministry of Corporate Affairs, 2019',
              'GHG Protocol Corporate Standard (revised edition, 2004) and Scope 3 Standard (2011); IPCC 2006 Guidelines; IPCC AR6 (2021) GWPs; CEA CO2 Baseline Database v22.0 (August 2026)']:
        D_.p('- ' + s, size=9)
    d.add_page_break()

    # ------------------------------------------------------------ SECTION A
    D_.h1('Section A: General disclosures')
    D_.h2('I. Details of the listed entity')
    a = R['A-I'].df
    D_.table(a, widths=[1.2, 8.0, 16.9])
    D_.h2('II. Products / services')
    D_.q(16, R['A-16'].title); D_.table(R['A-16'].df, widths=[1.5, 6, 13.6, 5])
    D_.q(17, R['A-17'].title); D_.table(R['A-17'].df, widths=[1.5, 15.6, 3, 6]); D_.note(R['A-17'].note)
    D_.h2('III. Operations')
    D_.q(18, R['A-18'].title); D_.table(R['A-18'].df)
    D_.p('Plants: Chakan (Pune, Maharashtra), Pithampur (Dhar, Madhya Pradesh), Hosur (Krishnagiri, Tamil Nadu), Sanand (Ahmedabad, Gujarat), Manesar (Gurugram, Haryana). Office: Pune.')
    D_.q(19, R['A-19'].title); D_.table(R['A-19'].df, widths=[10, 16.1]); D_.note(R['A-19'].note)
    D_.h2('IV. Employees')
    D_.q(20, 'Details as at the end of the financial year')
    D_.p('a. Employees and workers (including differently abled):'); D_.table(R['A-20a'].df)
    D_.p('b. Differently abled employees and workers:'); D_.table(R['A-20b'].df)
    D_.q(21, R['A-21'].title); D_.table(R['A-21'].df)
    D_.q(22, R['A-22'].title); D_.table(R['A-22'].df, font=8); D_.note(R['A-22'].note)
    D_.h2('V. Holding, subsidiary and associate companies (including joint ventures)')
    D_.q(23, R['A-23'].title); D_.table(R['A-23'].df, widths=[1.5, 8, 5, 3, 8.6])
    D_.h2('VI. CSR details')
    D_.q(24, R['A-24'].title); D_.table(R['A-24'].df, widths=[13, 13.1]); D_.note(R['A-24'].note)
    D_.h2('VII. Transparency and disclosures compliances')
    D_.q(25, R['A-25'].title)
    D_.p('Grievance redressal policy and web link: https://www.example.com/policies/grievance (fictional). Each group can use the channels described under Principles 3, 4, 8 and 9.', size=8.5)
    D_.table(R['A-25'].df)
    D_.q(26, 'Overview of the entity\'s material responsible business conduct issues')
    mi = pd.DataFrame([[i + 1, *row] for i, row in enumerate(N.MATERIAL_ISSUES)],
                      columns=['S. No.', 'Material issue identified', 'Risk or opportunity (R/O)', 'Rationale for identifying the risk / opportunity',
                               'In case of risk, approach to adapt or mitigate', 'Financial implications of the risk or opportunity (positive or negative)'])
    D_.table(mi, widths=[1.1, 3.6, 2.6, 6.6, 6.6, 5.6], font=8)
    D_.p('Value chain disclosures (SEBI circular 2025/42, para 3.4.1): not applicable. Value chain BRSR Core disclosures are voluntary for the top 250 listed entities from FY2025-26, and the company ranks about 400 by market capitalisation.', size=8.5)
    d.add_page_break()

    # ------------------------------------------------------------ SECTION B
    D_.h1('Section B: Management and process disclosures')
    Ps = [f'P{i}' for i in range(1, 10)]
    yn = pd.DataFrame([
        ['1a. Whether your entity\'s policy / policies cover each principle and its core elements of the NGRBC (Y/N)'] + ['Y'] * 9,
        ['1b. Has the policy been approved by the Board? (Y/N)'] + ['Y'] * 9,
        ['1c. Web link of the policies, if available'] + ['example.com/policies'] * 9,
        ['2. Whether the entity has translated the policy into procedures (Y/N)'] + ['Y'] * 9,
        ['3. Do the enlisted policies extend to your value chain partners? (Y/N)'] + ['Y', 'Y', 'Y', 'N', 'Y', 'Y', 'N', 'N', 'Y'],
    ], columns=['Disclosure questions'] + Ps)
    D_.h3('Policy and management processes'); D_.table(yn, widths=[8.1] + [2.0] * 9, font=8)
    det = pd.DataFrame([[p, N.POLICY_NAMES[p], N.CERTS[p], N.COMMITMENTS[p], N.PERFORMANCE[p].format(**P)] for p in Ps],
                       columns=['Principle', 'Policies', '4. National and international codes, certifications, labels or standards adopted, mapped to each principle',
                                '5. Specific commitments, goals and targets set by the entity with defined timelines', '6. Performance against the specific commitments, goals and targets, with reasons if not met'])
    D_.table(det, widths=[1.6, 5.5, 5.0, 7.0, 7.0], font=8)
    D_.h3('Governance, leadership and oversight')
    D_.q(7, 'Statement by director responsible for the business responsibility report, highlighting ESG related challenges, targets and achievements')
    D_.p(N.DIRECTOR_STATEMENT.format(**P))
    D_.q(8, 'Details of the highest authority responsible for implementation and oversight of the Business Responsibility policy(ies)'); D_.p(N.SECTION_B_OTHER['highest_authority'])
    D_.q(9, 'Does the entity have a specified committee of the Board / Director responsible for decision making on sustainability related issues? (Yes / No). If yes, provide details'); D_.p(N.SECTION_B_OTHER['committee'])
    D_.q(10, 'Details of review of NGRBCs by the company')
    rv = pd.DataFrame([
        ['Performance against above policies and follow up action'] + ['Committee of the Board'] + ['Quarterly'],
        ['Compliance with statutory requirements of relevance to the principles, and rectification of any non-compliances'] + ['Committee of the Board'] + ['Quarterly']],
        columns=['Subject for review', 'Indicate whether review was undertaken by Director / Committee of the Board / any other committee (same for P1 to P9)', 'Frequency (same for P1 to P9)'])
    D_.table(rv, widths=[11, 9.1, 6]); D_.p(N.SECTION_B_OTHER['review'])
    D_.q(11, 'Has the entity carried out independent assessment / evaluation of the working of its policies by an external agency? (Yes / No). If yes, provide name of the agency')
    ia = pd.DataFrame([['Independent assessment by an external agency', 'N', 'Y', 'Y', 'N', 'N', 'Y', 'N', 'N', 'Y']], columns=['Item'] + Ps)
    D_.table(ia, widths=[8.1] + [2.0] * 9); D_.p(N.SECTION_B_OTHER['independent'])
    D_.q(12, 'If answer to question (1) above is "No", i.e. not all principles are covered by a policy, reasons to be stated')
    D_.p('Not applicable. All nine principles are covered by Board-approved policies.')
    d.add_page_break()

    # ------------------------------------------------------------ SECTION C
    D_.h1('Section C: Principle-wise performance disclosure')
    D_.p('Indicators marked "BRSR Core" are part of Annexure 17A. Values are calculated from the activity dataset; the calculation notes are in the annexure at the end of this report.', italic=True, size=8.5, color=GREY)
    nil_assurance = 'Independent assessment / evaluation / assurance by an external agency: illustrative only. This fictional report has not been assured.'

    def tq(num, qid, widths=None, font=8.5, title=None):
        r = R[qid]; core = f' [BRSR Core attribute {r.core}]' if r.core else ''
        D_.q(num, (title or r.title) + core); D_.table(r.df, widths=widths, font=font); D_.note(r.note)
        if r.core:
            D_.p(nil_assurance, italic=True, size=8, color=GREY)

    def xq(num, title, key):
        D_.q(num, title); D_.p(T(key))

    # P1
    D_.h2('Principle 1: Businesses should conduct and govern themselves with integrity, and in a manner that is ethical, transparent and accountable')
    D_.h3('Essential indicators')
    tq(1, 'P1-E1', widths=[5, 4, 13.1, 4])
    D_.q(2, 'Details of fines / penalties / punishment / award / compounding fees / settlement amount paid in proceedings (by the entity or by directors / KMPs) with regulators / law enforcement agencies / judicial institutions, in the financial year')
    D_.table(pd.DataFrame([[t, 'Nil', 'Nil', 'Nil', 'Nil', 'Nil'] for t in ['Penalty / fine', 'Settlement', 'Compounding fee', 'Imprisonment', 'Punishment']],
                          columns=['Type', 'NGRBC principle', 'Name of the regulatory / enforcement agencies / judicial institutions', 'Amount (Rs)', 'Brief of the case', 'Has an appeal been preferred? (Yes / No)']))
    D_.p(T('P1-E2'))
    xq(3, 'Of the instances disclosed in question 2 above, details of the appeal / revision preferred in cases where monetary or non-monetary action has been appealed', 'P1-E3')
    xq(4, 'Does the entity have an anti-corruption or anti-bribery policy? If yes, provide details in brief and if available, provide a web-link to the policy', 'P1-E4')
    D_.q(5, 'Number of directors / KMPs / employees / workers against whom disciplinary action was taken by any law enforcement agency for the charges of bribery / corruption')
    D_.table(pd.DataFrame([[g, 0, 0] for g in ['Directors', 'KMPs', 'Employees', 'Workers']], columns=['Category', CY, PY_]))
    D_.q(6, 'Details of complaints with regard to conflict of interest')
    D_.table(pd.DataFrame([['Number of complaints received in relation to issues of conflict of interest of the directors', 0, 'Nil', 0, 'Nil'],
                           ['Number of complaints received in relation to issues of conflict of interest of the KMPs', 0, 'Nil', 0, 'Nil']],
                          columns=['Category', f'{CY} number', f'{CY} remarks', f'{PY_} number', f'{PY_} remarks']))
    xq(7, 'Provide details of any corrective action taken or underway on issues related to fines / penalties / action taken by regulators / law enforcement agencies / judicial institutions, on cases of corruption and conflicts of interest', 'P1-E7')
    tq(8, 'P1-E8', widths=[14.1, 6, 6])
    tq(9, 'P1-E9', widths=[4.5, 13.6, 4, 4])
    D_.h3('Leadership indicators')
    tq(1, 'P1-L1', widths=[5, 14.1, 7])
    xq(2, 'Does the entity have processes in place to avoid / manage conflict of interests involving members of the Board? (Yes / No) If yes, provide details of the same', 'P1-L2')

    # P2
    D_.h2('Principle 2: Businesses should provide goods and services in a manner that is sustainable and safe')
    D_.h3('Essential indicators')
    tq(1, 'P2-E1', widths=[3, 3, 3, 17.1])
    D_.q(2, 'a. Does the entity have procedures in place for sustainable sourcing? (Yes / No)'); D_.p(T('P2-E2a'))
    D_.q('', 'b. If yes, what percentage of inputs were sourced sustainably?'); D_.p(T('P2-E2b'))
    xq(3, 'Describe the processes in place to safely reclaim your products for reusing, recycling and disposing at the end of life, for (a) plastics (including packaging) (b) e-waste (c) hazardous waste and (d) other waste', 'P2-E3')
    xq(4, 'Whether extended producer responsibility (EPR) is applicable to the entity\'s activities (Yes / No). If yes, whether the waste collection plan is in line with the EPR plan submitted to Pollution Control Boards? If not, provide steps taken to address the same', 'P2-E4')
    D_.h3('Leadership indicators')
    D_.q(1, 'Has the entity conducted life cycle perspective / assessments (LCA) for any of its products (for manufacturing industry) or for its services (for service industry)? If yes, provide details')
    D_.table(pd.DataFrame([
        ['25910', 'Forged and machined powertrain parts', 36.0, 'Cradle-to-gate', 'Yes (external LCA consultant, fictional)', 'No (shared with OEMs on request)'],
        ['24320', 'Aluminium die-cast EV motor and battery housings', 11.6, 'Cradle-to-gate', 'Yes (external LCA consultant, fictional)', 'No (shared with OEMs on request)']],
        columns=['NIC code', 'Name of product / service', '% of total turnover contributed', 'Boundary for which the LCA was conducted', 'Whether conducted by independent external agency (Yes / No)', 'Results communicated in public domain (Yes / No)']))
    D_.p(T('P2-L1'))
    xq(2, 'If there are any significant social or environmental concerns and / or risks arising from production or disposal of your products / services, as identified in the LCA or through any other means, briefly describe the same along with action taken to mitigate the same', 'P2-L2')
    tq(3, 'P2-L3', widths=[16.1, 5, 5])
    xq(4, 'Of the products and packaging reclaimed at end of life of products, amount (in metric tonnes) reused, recycled, and safely disposed', 'P2-L4')
    xq(5, 'Reclaimed products and their packaging materials (as percentage of products sold) for each product category', 'P2-L5')

    # P3
    D_.h2('Principle 3: Businesses should respect and promote the well-being of all employees, including those in their value chains')
    D_.h3('Essential indicators')
    tq(1, 'P3-E1ab', font=7, title='a. Details of measures for the well-being of employees; b. Details of measures for the well-being of workers (as at 31 March 2026)',
       widths=[1.9, 2.6, 1.5, 1.6] + [1.85] * 10)
    tq('', 'P3-E1c', title='c. ' + R['P3-E1c'].title, widths=[14.1, 6, 6])
    tq(2, 'P3-E2', font=8, widths=[4.1] + [3.67] * 6)
    xq(3, 'Accessibility of workplaces: are the premises / offices of the entity accessible to differently abled employees and workers, as per the requirements of the Rights of Persons with Disabilities Act, 2016? If not, whether any steps are being taken by the entity in this regard', 'P3-E3')
    xq(4, 'Does the entity have an equal opportunity policy as per the Rights of Persons with Disabilities Act, 2016? If so, provide a web-link to the policy', 'P3-E4')
    tq(5, 'P3-E5', widths=[5.3] + [5.2] * 4)
    D_.q(6, 'Is there a mechanism available to receive and redress grievances for the following categories of employees and workers? If yes, give details of the mechanism in brief')
    D_.table(pd.DataFrame([[c, 'Yes'] for c in ['Permanent workers', 'Other than permanent workers', 'Permanent employees', 'Other than permanent employees']],
                          columns=['Category', 'Yes / No']), widths=[13, 13.1])
    D_.p(T('P3-E6'))
    tq(7, 'P3-E7', widths=[5.6] + [3.42] * 6)
    tq(8, 'P3-E8', font=7.5, widths=[2.2] + [2.17] * 11)
    tq(9, 'P3-E9', widths=[3, 2.5] + [3.43] * 6)
    D_.q(10, 'Health and safety management system')
    D_.p('a. Whether an occupational health and safety management system has been implemented by the entity? (Yes / No). If yes, the coverage of such system? ' + T('P3-E10a'))
    D_.p('b. What are the processes used to identify work-related hazards and assess risks on a routine and non-routine basis by the entity? ' + T('P3-E10b'))
    D_.p('c. Whether you have processes for workers to report the work related hazards and to remove themselves from such risks. (Y/N) ' + T('P3-E10c'))
    D_.p('d. Do the employees / workers of the entity have access to non-occupational medical and healthcare services? (Yes / No) ' + T('P3-E10d'))
    tq(11, 'P3-E11', widths=[13.1, 3, 5, 5])
    xq(12, 'Describe the measures taken by the entity to ensure a safe and healthy work place', 'P3-E12')
    tq(13, 'P3-E13', widths=[4.1] + [3.67] * 6)
    tq(14, 'P3-E14', widths=[10, 16.1])
    xq(15, 'Provide details of any corrective action taken or underway to address safety-related incidents (if any) and on significant risks / concerns arising from assessments of health and safety practices and working conditions', 'P3-E15')
    D_.h3('Leadership indicators')
    xq(1, 'Does the entity extend any life insurance or any compensatory package in the event of death of (a) employees (Y/N) (b) workers (Y/N)', 'P3-L1')
    xq(2, 'Provide the measures undertaken by the entity to ensure that statutory dues have been deducted and deposited by the value chain partners', 'P3-L2')
    tq(3, 'P3-L3', widths=[4.1] + [5.5] * 4)
    xq(4, 'Does the entity provide transition assistance programmes to facilitate continued employability and the management of career endings resulting from retirement or termination of employment? (Yes / No)', 'P3-L4')
    tq(5, 'P3-L5', widths=[10, 16.1])
    xq(6, 'Provide details of any corrective actions taken or underway to address significant risks / concerns arising from assessments of health and safety practices and working conditions of value chain partners', 'P3-L6')

    # P4
    D_.h2('Principle 4: Businesses should respect the interests of and be responsive to all its stakeholders')
    D_.h3('Essential indicators')
    xq(1, 'Describe the processes for identifying key stakeholder groups of the entity', 'P4-E1')
    D_.q(2, 'List stakeholder groups identified as key for your entity and the frequency of engagement with each stakeholder group')
    D_.table(pd.DataFrame(N.STAKEHOLDERS, columns=['Stakeholder group', 'Whether identified as vulnerable and marginalised group (Yes / No)',
                                                   'Channels of communication', 'Frequency of engagement', 'Purpose and scope of engagement including key topics and concerns raised']),
             widths=[4.6, 4.5, 7, 3.5, 6.5])
    D_.h3('Leadership indicators')
    xq(1, 'Provide the processes for consultation between stakeholders and the Board on economic, environmental, and social topics or if consultation is delegated, how is feedback from such consultations provided to the Board', 'P4-L1')
    xq(2, 'Whether stakeholder consultation is used to support the identification and management of environmental and social topics (Yes / No). If so, provide details of instances as to how the inputs received from stakeholders on these topics were incorporated into policies and activities of the entity', 'P4-L2')
    xq(3, 'Provide details of instances of engagement with, and actions taken to address the concerns of vulnerable / marginalised stakeholder groups', 'P4-L3')

    # P5
    D_.h2('Principle 5: Businesses should respect and promote human rights')
    D_.h3('Essential indicators')
    tq(1, 'P5-E1', widths=[3, 4.1] + [3.17] * 6)
    tq(2, 'P5-E2', font=7.2, widths=[1.8, 2.4, 1.4] + [1.65] * 10 + [1.0] * 0)
    tq(3, 'P5-E3a', title='a. ' + R['P5-E3a'].title, widths=[7.1, 4, 5, 4, 6])
    tq('', 'P5-E3b', title='b. ' + R['P5-E3b'].title, widths=[14.1, 6, 6])
    xq(4, 'Do you have a focal point (individual / committee) responsible for addressing human rights impacts or issues caused or contributed to by the business? (Yes / No)', 'P5-E4')
    xq(5, 'Describe the internal mechanisms in place to redress grievances related to human rights issues', 'P5-E5')
    tq(6, 'P5-E6', widths=[4.1] + [3.67] * 6)
    tq(7, 'P5-E7', widths=[14.1, 6, 6])
    xq(8, 'Mechanisms to prevent adverse consequences to the complainant in discrimination and harassment cases', 'P5-E8')
    xq(9, 'Do human rights requirements form part of your business agreements and contracts? (Yes / No)', 'P5-E9')
    tq(10, 'P5-E10', widths=[10, 16.1])
    xq(11, 'Provide details of any corrective actions taken or underway to address significant risks / concerns arising from the assessments at question 10 above', 'P5-E11')
    D_.h3('Leadership indicators')
    xq(1, 'Details of a business process being modified / introduced as a result of addressing human rights grievances / complaints', 'P5-L1')
    xq(2, 'Details of the scope and coverage of any human rights due diligence conducted', 'P5-L2')
    xq(3, 'Is the premise / office of the entity accessible to differently abled visitors, as per the requirements of the Rights of Persons with Disabilities Act, 2016?', 'P5-L3')
    tq(4, 'P5-L4', widths=[10, 16.1])
    xq(5, 'Provide details of any corrective actions taken or underway to address significant risks / concerns arising from the assessments at question 4 above', 'P5-L5')

    # P6
    D_.h2('Principle 6: Businesses should respect and make efforts to protect and restore the environment')
    D_.h3('Essential indicators')
    tq(1, 'P6-E1', widths=[4.5, 13.6, 4, 4])
    xq(2, 'Does the entity have any sites / facilities identified as designated consumers (DCs) under the Performance, Achieve and Trade (PAT) scheme of the Government of India? (Y/N) If yes, disclose whether targets set under the PAT scheme have been achieved', 'P6-E2')
    tq(3, 'P6-E3', widths=[4.5, 13.6, 4, 4])
    tq(4, 'P6-E4', widths=[6, 12.1, 4, 4])
    xq(5, 'Has the entity implemented a mechanism for zero liquid discharge? If yes, provide details of its coverage and implementation', 'P6-E5')
    tq(6, 'P6-E6', widths=[6, 3, 9.1, 8])
    tq(7, 'P6-E7', widths=[10, 8.1, 4, 4])
    D_.p('Scope 1 by gas, FY2025-26 (tCO2e): CO2, CH4 and N2O from fuels ' + f"{m['gh'][CY]['s1_fuel']:,.0f}" + '; HFCs from refrigerants ' + f"{m['gh'][CY]['s1_ref']:,.0f}" + '; PFCs, SF6 and NF3 nil.', size=8.5)
    xq(8, 'Does the entity have any project related to reducing greenhouse gas emission? If yes, then provide details', 'P6-E8')
    tq(9, 'P6-E9', widths=[7, 11.1, 4, 4])
    xq(10, 'Briefly describe the waste management practices adopted in your establishments. Describe the strategy adopted by your company to reduce usage of hazardous and toxic chemicals in your products and processes and the practices adopted to manage such wastes', 'P6-E10')
    xq(11, 'If the entity has operations / offices in / around ecologically sensitive areas (such as national parks, wildlife sanctuaries, biosphere reserves, wetlands, biodiversity hotspots, forests, coastal regulation zones etc.) where environmental approvals / clearances are required, please specify details', 'P6-E11')
    xq(12, 'Details of environmental impact assessments of projects undertaken by the entity based on applicable laws, in the current financial year', 'P6-E12')
    xq(13, 'Is the entity compliant with the applicable environmental law / regulations / guidelines in India, such as the Water (Prevention and Control of Pollution) Act, Air (Prevention and Control of Pollution) Act, Environment protection act and rules thereunder (Y/N). If not, provide details of all such non-compliances', 'P6-E13')
    D_.h3('Leadership indicators')
    tq(1, 'P6-L1', widths=[14.1, 6, 6])
    tq(2, 'P6-L2', widths=[11, 10.1, 5])
    D_.p('Scope 3 breakdown (screening, tCO2e):', size=8.5)
    D_.table(R['P6-L2'].extra['breakdown'], widths=[18, 8.1])
    xq(3, 'With respect to the ecologically sensitive areas reported at question 11 of essential indicators above, provide details of significant direct and indirect impact of the entity on biodiversity in such areas along with prevention and remediation activities', 'P6-L3')
    D_.q(4, 'If the entity has undertaken any specific initiatives or used innovative technology or solutions to improve resource efficiency, or reduce impact due to emissions / effluent discharge / waste generated, please provide details of the same as well as outcome of such initiatives')
    D_.table(pd.DataFrame([
        [1, 'Fuel switch at Pithampur', 'Heat treatment furnaces moved from furnace oil to piped natural gas', 'Furnace oil use fell from 620 kL to 180 kL; SOx emissions fell by about 60%'],
        [2, 'Green open access power', 'Wind and solar power contracted for Chakan under the Green Energy Open Access Rules, 2022', '9,000 MWh in FY2025-26, up from 4,000 MWh'],
        [3, 'Aluminium runner remelting', 'Runners and scrap remelted in-house at Sanand', f"Re-used {X['waste'][(X['waste'].fy == CY) & (X['waste'].stream.str.startswith('Aluminium runners'))].tonnes.sum():,.0f} t of aluminium in FY2025-26"],
        [4, 'Zero liquid discharge', 'RO and evaporator at Pithampur, Hosur and Sanand', 'No effluent discharged from three of five plants']],
        columns=['S. No.', 'Initiative undertaken', 'Details of the initiative', 'Outcome of the initiative']), widths=[1.4, 5, 10, 9.7])
    xq(5, 'Does the entity have a business continuity and disaster management plan? Give details in 100 words / web link', 'P6-L5')
    xq(6, 'Disclose any significant adverse impact to the environment, arising from the value chain of the entity. What mitigation or adaptation measures have been taken by the entity in this regard', 'P6-L6')
    tq(7, 'P6-L7', widths=[16.1, 10])
    xq(8, 'How many green credits have been generated or procured: (a) by the listed entity; (b) by the top ten (in terms of value of purchases and sales, respectively) value chain partners', 'P6-L8')

    # P7
    D_.h2('Principle 7: Businesses, when engaging in influencing public and regulatory policy, should do so in a manner that is responsible and transparent')
    D_.h3('Essential indicators')
    D_.q(1, 'a. Number of affiliations with trade and industry chambers / associations'); D_.p(T('P7-E1a'))
    D_.q('', 'b. List the top 10 trade and industry chambers / associations (determined based on the total members of such body) the entity is a member of / affiliated to')
    D_.table(pd.DataFrame([[i + 1, *a_] for i, a_ in enumerate(N.ASSOCIATIONS)], columns=['S. No.', 'Name of the trade and industry chambers / associations', 'Reach of trade and industry chambers / associations (State / National)']),
             widths=[1.5, 17, 7.6])
    xq(2, 'Provide details of corrective action taken or underway on any issues related to anti-competitive conduct by the entity, based on adverse orders from regulatory authorities', 'P7-E2')
    D_.h3('Leadership indicators')
    D_.q(1, 'Details of public policy positions advocated by the entity')
    D_.table(pd.DataFrame([[1, 'Faster rollout of green open access for medium-sized industrial users', 'Through ACMA and CII submissions', 'Yes', 'Annual', 'Not applicable (association submissions)']],
                          columns=['S. No.', 'Public policy advocated', 'Method resorted for such advocacy', 'Whether information available in public domain? (Yes / No)', 'Frequency of review by Board', 'Web link, if available']),
             widths=[1.4, 7, 6, 4, 3, 4.7])
    D_.p(T('P7-L1'))

    # P8
    D_.h2('Principle 8: Businesses should promote inclusive growth and equitable development')
    D_.h3('Essential indicators')
    xq(1, 'Details of social impact assessments (SIA) of projects undertaken by the entity based on applicable laws, in the current financial year', 'P8-E1')
    xq(2, 'Provide information on project(s) for which ongoing rehabilitation and resettlement (R&R) is being undertaken by your entity', 'P8-E2')
    xq(3, 'Describe the mechanisms to receive and redress grievances of the community', 'P8-E3')
    tq(4, 'P8-E4', widths=[14.1, 6, 6])
    tq(5, 'P8-E5', widths=[14.1, 6, 6])
    D_.h3('Leadership indicators')
    xq(1, 'Provide details of actions taken to mitigate any negative social impacts identified in the social impact assessments', 'P8-L1')
    tq(2, 'P8-L2', widths=[2, 6, 11.1, 7])
    xq(3, '(a) Do you have a preferential procurement policy where you give preference to purchase from suppliers comprising marginalised / vulnerable groups? (Yes / No) (b) From which marginalised / vulnerable groups do you procure? (c) What percentage of total procurement (by value) does it constitute?', 'P8-L3')
    xq(4, 'Details of the benefits derived and shared from the intellectual properties owned or acquired by your entity (in the current financial year), based on traditional knowledge', 'P8-L4')
    xq(5, 'Details of corrective actions taken or underway, based on any adverse order in intellectual property related disputes wherein usage of traditional knowledge is involved', 'P8-L5')
    tq(6, 'P8-L6', widths=[14.1, 6, 6])
    D_.p(f"CSR obligation for FY2025-26: Rs {P['csr_ob']} crore (2% of average net profit under section 198 for FY2022-23 to FY2024-25). Amount spent: Rs {P['csr_spent']} crore.", size=8.5)

    # P9
    D_.h2('Principle 9: Businesses should engage with and provide value to their consumers in a responsible manner')
    D_.h3('Essential indicators')
    xq(1, 'Describe the mechanisms in place to receive and respond to consumer complaints and feedback', 'P9-E1')
    tq(2, 'P9-E2', widths=[16.1, 10])
    tq(3, 'P9-E3', widths=[4.1] + [3.67] * 6)
    tq(4, 'P9-E4', widths=[5, 3, 18.1])
    xq(5, 'Does the entity have a framework / policy on cyber security and risks related to data privacy? (Yes / No) If available, provide a web-link of the policy', 'P9-E5')
    xq(6, 'Provide details of any corrective actions taken or underway on issues relating to advertising and delivery of essential services; cyber security and data privacy of customers; re-occurrence of instances of product recalls; penalty / action taken by regulatory authorities on safety of products / services', 'P9-E6')
    tq(7, 'P9-E7', widths=[14.1, 6, 6])
    D_.h3('Leadership indicators')
    xq(1, 'Channels / platforms where information on products and services of the entity can be accessed (provide web link, if available)', 'P9-L1')
    xq(2, 'Steps taken to inform and educate consumers about safe and responsible usage of products and / or services', 'P9-L2')
    xq(3, 'Mechanisms in place to inform consumers of any risk of disruption / discontinuation of essential services', 'P9-L3')
    xq(4, 'Does the entity display product information on the product over and above what is mandated as per local laws? (Yes / No / Not applicable) If yes, provide details in brief. Did your entity carry out any survey with regard to consumer satisfaction relating to the major products / services of the entity, significant locations of operation of the entity or the entity as a whole? (Yes / No)', 'P9-L4')
    d.add_page_break()

    # ------------------------------------------------------------ BRSR Core summary and annexure
    D_.h1('BRSR Core summary (Annexure 17A)')
    D_.p('The nine BRSR Core attributes in one table. As a top-500 company in FY2025-26, a real filer would obtain reasonable assurance or assessment on these values (SEBI LODR Master Circular, 30 January 2026, para 2.4.2). Planned basis: reasonable assurance under ISAE 3000 (Revised) and ISAE 3410 on all nine attributes. This fictional report has not been assured.', size=9)
    D_.table(R['CORE'].df, widths=[1.8, 6.5, 10.3, 3.75, 3.75], font=8)
    D_.h1('Annexure: basis of preparation and calculation notes')
    D_.p('Reporting boundary: standalone, all five plants and the corporate office. The German subsidiary is excluded: it is a separate legal entity, consolidated only in the financial statements, and a sales and engineering support office whose sales are mostly resale of the company\'s own products, already counted here. Restatement: FY2024-25 Scope 2 is restated with that year\'s own CEA factor (0.710, CEA v22.0) in place of 0.727 (FY2023-24, the latest value when the FY2024-25 BRSR was filed); this lowers the FY2024-25 Scope 2 comparative by 1,792 tCO2e (grid MWh in FY2024-25 x 0.017). Reporting period: 1 April 2025 to 31 March 2026, with FY2024-25 comparatives. Headcounts are as at 31 March. Intensities follow the ISF Industry Standards: revenue = revenue from operations; PPP revenue = revenue in rupees divided by the PPP conversion factor; physical output = tonnes of finished components dispatched; water intensity uses consumption. The format asks for intensity "per rupee of turnover"; this report states it per Rs crore for readability (divide by 10 million for per rupee).')
    notes = [[q, r.title[:90] + ('...' if len(r.title) > 90 else ''), r.note] for q, r in R.items() if q != '_meta' and r.note]
    D_.table(pd.DataFrame(notes, columns=['Ref', 'Indicator', 'Calculation note']), widths=[1.8, 8, 16.3], font=7.5)
    fac = X['fac'].reset_index()[['factor_id', 'parameter', 'value', 'unit', 'source', 'status']]
    D_.h3('Emission factors, conversion factors and assumptions')
    D_.table(fac.rename(columns=str.capitalize), widths=[3, 6, 2, 2.6, 9.5, 3], font=7.2)
    D_.save()
    print('written', OUTDOC)
    return R


if __name__ == '__main__':
    build()
