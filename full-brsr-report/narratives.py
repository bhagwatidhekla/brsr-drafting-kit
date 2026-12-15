"""Qualitative answers for the fictional Trivenika Auto Components Ltd BRSR, FY2025-26.

These are company inputs written for the fictional company. Numbers inside the text are
filled from the calculation engine at build time (placeholders in braces), so text and
tables never disagree.
"""

MATERIAL_ISSUES = [
    # issue, R/O, rationale, approach to adapt or mitigate, financial implication (+ / -)
    ('GHG emissions and energy cost', 'Risk and opportunity',
     'Forging and die casting use gas-fired furnaces and grid power. Export OEMs ask for product carbon footprints and the EU CBAM covers some steel and aluminium inputs.',
     'Switch furnace oil to natural gas, add rooftop solar and green open access power, induction billet heating, and an SBTi-aligned target under review.',
     'Negative: higher energy and carbon costs. Positive: preferred-supplier status with OEMs that score carbon.'),
    ('Water use in water-stressed plants', 'Risk',
     'Sanand and Manesar sit in high water-stress areas and depend on industrial estate supply.',
     'Zero liquid discharge at Sanand, Pithampur and Hosur; reuse of treated water for cooling towers; rainwater harvesting at Chakan and Hosur.',
     'Negative: supply cuts could stop production; ZLD running costs.'),
    ('Occupational health and safety', 'Risk',
     'Hot forging presses, molten aluminium and heavy handling carry serious injury risk, mostly for contract workers.',
     'ISO 45001 at all plants, press guarding and interlocks, contractor safety passports, monthly safety audits led by the plant head.',
     'Negative: stoppages, compensation and loss of OEM trust after serious incidents.'),
    ('Contract labour and fair wages', 'Risk',
     'Contract workers are 48% of the workforce and many are paid at the state minimum wage.',
     'Monthly checks of contractor PF and ESI deposits, wage audits, grievance channels open to contract workers, skill paths to permanent roles.',
     'Negative: legal and reputational exposure if contractors fall short.'),
    ('Product quality and safety', 'Risk',
     'Steering and powertrain parts are safety-critical. A defect can trigger a vehicle recall.',
     'IATF 16949 quality system, 100% crack detection on safety-critical forgings, traceability by heat number.',
     'Negative: warranty and recall costs.'),
    ('Shift to electric vehicles', 'Opportunity',
     'EVs need fewer engine parts but more lightweight aluminium housings and e-axle parts.',
     'Sanand die-casting plant for EV motor and battery housings; R&D on lightweight forged parts.',
     'Positive: new revenue streams from EV programmes.'),
    ('Circularity of metal scrap', 'Opportunity',
     'Forging flash, turnings and aluminium runners are large waste streams with high recycling value.',
     'Closed-loop scrap return to steel mills, in-house remelting of aluminium runners, near-net-shape forging to cut flash.',
     'Positive: lower material cost and scrap revenue.'),
    ('Supply chain ESG performance', 'Risk',
     'OEMs expect tier-1 suppliers to manage labour, safety and environmental risk in tier-2 suppliers.',
     'Supplier code of conduct, ESG self-assessments and on-site audits for the largest suppliers by value.',
     'Negative: loss of business if tier-2 issues surface.'),
]

POLICY_NAMES = {
    'P1': 'Code of Conduct; Anti-Bribery and Anti-Corruption Policy; Whistle-blower Policy',
    'P2': 'Quality Policy; Sustainable Sourcing and Supplier Code of Conduct',
    'P3': 'Health, Safety and Environment (HSE) Policy; Human Resources Policy',
    'P4': 'Stakeholder Engagement Policy',
    'P5': 'Human Rights Policy; POSH Policy',
    'P6': 'HSE Policy; Climate and Energy Policy',
    'P7': 'Public Policy Advocacy Policy',
    'P8': 'CSR Policy',
    'P9': 'Customer Quality and Data Privacy Policy; Information Security Policy',
}
CERTS = {
    'P1': '-', 'P2': 'IATF 16949:2016, ISO 9001:2015', 'P3': 'ISO 45001:2018 (all five plants)', 'P4': '-',
    'P5': 'Aligned with the UN Guiding Principles on Business and Human Rights', 'P6': 'ISO 14001:2015, ISO 50001:2018 (Chakan, Pithampur)',
    'P7': '-', 'P8': '-', 'P9': 'ISO/IEC 27001:2022 (IT systems)',
}
COMMITMENTS = {
    'P1': 'Zero tolerance to bribery; 100% of Board and KMP trained every year.',
    'P2': '50% of R&D on lower-impact products by FY2027-28.',
    'P3': 'Zero fatalities; LTIFR below 0.3 by FY2027-28.',
    'P4': 'Annual engagement with every key stakeholder group.',
    'P5': 'Human rights due diligence for suppliers covering 80% of spend by FY2027-28.',
    'P6': '30% cut in Scope 1 and 2 intensity per tonne by FY2029-30 from FY2024-25; 25% renewable electricity by FY2027-28.',
    'P7': 'Advocacy only through recognised industry associations.',
    'P8': 'Spend at least the statutory 2% CSR amount every year.',
    'P9': 'Zero customer data breaches; parts per million defect targets agreed with each OEM.',
}
PERFORMANCE = {
    'P1': 'All Board members and KMP trained in FY2025-26; no bribery cases.',
    'P2': '{rd_cy}% of R&D on lower-impact technologies in FY2025-26.',
    'P3': 'One contract worker fatality at Pithampur in FY2025-26; worker LTIFR {ltifr_w}.',
    'P4': 'Done for all six groups in FY2025-26.',
    'P5': 'Suppliers covering {vca_hr}% of spend assessed in FY2025-26.',
    'P6': 'Scope 1 and 2 intensity {ghg_t_cy} tCO2e per tonne in FY2025-26 against {ghg_t_py} in FY2024-25 ({ghg_t_chg}% change).',
    'P7': 'Met.',
    'P8': 'Spent Rs {csr_spent} crore against an obligation of Rs {csr_ob} crore.',
    'P9': 'No data breaches in FY2025-26.',
}

DIRECTOR_STATEMENT = (
    "FY2025-26 was a year of growth and of hard lessons. Revenue from operations rose {rev_growth}% to Rs {rev_cy} crore. "
    "We cut Scope 1 and 2 emissions per tonne by {ghg_t_chg_abs}%, mainly by moving our Pithampur heat treatment furnaces from furnace oil to natural gas and by buying wind and solar power through green open access. "
    "Renewable sources now give {ren_elec}% of our electricity. "
    "We lost a contract colleague in a forging press incident at Pithampur in October 2025. This is unacceptable. "
    "We have since fitted two-hand controls and light curtains on every press, put contract supervisors through the same safety training as our own staff, and linked plant heads' pay to leading safety indicators. "
    "Our next priorities are a science-based emissions target, deeper checks on labour practices in our supply chain, and lightweight parts for electric vehicles. "
    "As a top-500 listed company, our BRSR Core data is subject to reasonable assurance from FY2025-26."
)

SECTION_B_OTHER = {
    'highest_authority': 'Managing Director (DIN not shown in this fictional report).',
    'committee': 'Yes. The Risk Management and Sustainability Committee of the Board, chaired by an independent director, oversees ESG matters and meets every quarter.',
    'review': 'The Risk Management and Sustainability Committee reviews performance against all nine policies every quarter, and compliance with statutory requirements every quarter through the compliance certificate. The Board reviews both once a year.',
    'independent': 'Yes, for P2, P3, P6 and P9 through ISO and IATF certification audits by accredited certification bodies. The other policies are reviewed by internal audit. (Fictional.)',
}

C = {
    # Principle 1
    'P1-E2': 'Nil. There were no fines, penalties, punishments, awards, compounding fees or settlement amounts paid, and no imprisonment or punishment, in proceedings with regulators, law enforcement agencies or judicial institutions, monetary or non-monetary, in FY2025-26. Materiality follows Regulation 30 of the LODR Regulations.',
    'P1-E3': 'Not applicable, as there were no such cases.',
    'P1-E4': 'Yes. The Anti-Bribery and Anti-Corruption Policy applies to directors, employees, contractors, agents and suppliers. It bans facilitation payments, sets limits on gifts and hospitality, and requires due diligence on agents. It is available at https://www.example.com/policies (fictional).',
    'P1-E5': 'Nil for directors, KMP, employees and workers in FY2025-26 and FY2024-25.',
    'P1-E6': 'Nil complaints on conflict of interest of directors or KMP in FY2025-26 and FY2024-25.',
    'P1-E7': 'Not applicable, as there were no such cases.',
    'P1-L2': 'Yes. Directors disclose their interests every year and whenever they change, under section 184 of the Companies Act, 2013. Directors do not take part in Board decisions where they have an interest. Related party transactions need Audit Committee approval.',
    # Principle 2
    'P2-E2a': 'Yes. The Supplier Code of Conduct covers labour, safety, environment and ethics. New suppliers complete an ESG self-assessment, and the largest suppliers by value receive on-site audits.',
    'P2-E2b': 'About {sust_src}% of inputs by value came from suppliers assessed against the Supplier Code of Conduct in FY2025-26.',
    'P2-E3': 'The company sells parts to vehicle makers, not to consumers, so products are not reclaimed at end of life. (a) Plastic packaging: covered under extended producer responsibility (EPR) as a brand owner for aftermarket spares packaging. (b) E-waste: sent to authorised recyclers. (c) Hazardous waste: sent to authorised recyclers, co-processors and the TSDF. (d) Other waste: metal scrap returned to steel mills and remelters.',
    'P2-E4': 'Yes. The company is registered as a brand owner under the Plastic Waste Management Rules, 2016 (as amended) for aftermarket packaging. Its waste collection plan is in line with the EPR plan submitted to the Central Pollution Control Board. Battery and e-waste EPR rules apply to the producers of those items, not to the company.',
    'P2-L1': 'Yes. A cradle-to-gate life cycle assessment under ISO 14040/14044 was done in FY2025-26 for two product lines: forged powertrain parts and die-cast EV motor and battery housings ({lca_share}% of turnover together). The studies were done by an external LCA consultant and the results are shared with OEM customers on request.',
    'P2-L2': 'The LCAs found that steel and aluminium making account for over 70% of the cradle-to-gate footprint. The company is moving to scrap-based steel and secondary aluminium where OEM specifications allow.',
    'P2-L4': 'Not applicable. Parts are fitted into vehicles and are not reclaimed by the company at end of life.',
    'P2-L5': 'Not applicable, for the same reason.',
    # Principle 3
    'P3-E3': 'Yes. All plants and the corporate office have ramps, lifts and accessible toilets in line with the Rights of Persons with Disabilities Act, 2016. Older buildings at Chakan were upgraded in FY2025-26.',
    'P3-E4': 'Yes. The Equal Opportunity Policy follows the Rights of Persons with Disabilities Act, 2016. It is available at https://www.example.com/policies (fictional).',
    'P3-E6': 'Yes for all four groups. Permanent and other-than-permanent employees and workers can raise grievances through their manager, the HR business partner, plant works committees, the anonymous ethics helpline and the whistle-blower channel. Contract workers also have a contractor-neutral helpline run by the company. Each case is logged and closed by the plant grievance committee.',
    'P3-E10a': 'Yes. All five plants and the corporate office hold ISO 45001:2018 certification. The system covers employees, contract workers and visitors.',
    'P3-E10b': 'Hazards are identified through hazard identification and risk assessment (HIRA) for routine and non-routine tasks, job safety analysis before new jobs, and management of change reviews. HIRA is reviewed every year and after every incident.',
    'P3-E10c': 'Yes. Workers report hazards through near-miss cards, a mobile app and safety committee meetings. Every worker has a written right to stop work that is unsafe, without penalty.',
    'P3-E10d': 'Yes. Every plant has an occupational health centre, and employees and workers have health insurance and annual health checks.',
    'P3-E12': 'Press guarding with two-hand controls and light curtains; lock-out tag-out; safety passports for contract workers; daily toolbox talks; monthly safety audits by the plant head; and an annual third-party safety audit at every plant.',
    'P3-E15': 'After the fatality at Pithampur, an independent root cause analysis was done. Every forging press now has two-hand controls and light curtains, and the findings were shared across all plants. The two high-consequence injuries of FY2024-25 led to new guarding on die-casting machines and hot-metal handling.',
    'P3-L1': 'Yes for employees and workers. Term life cover and an ex-gratia payment apply to all permanent and contract employees and workers.',
    'P3-L2': 'Contractors upload monthly PF and ESI challans to the vendor portal. The company checks them before releasing payments and holds back payment if dues are not deposited.',
    'P3-L4': 'Yes. The company offers pre-retirement planning, extended health cover for retirees, and outplacement support where roles end.',
    'P3-L6': 'Suppliers with low audit scores receive corrective action plans with deadlines, which are checked at follow-up audits. Three suppliers were dropped in FY2025-26 for not closing safety gaps.',
    # Principle 4
    'P4-E1': 'Stakeholders are people and groups who affect or are affected by the company. The company identifies them through its stakeholder engagement policy and the materiality assessment, which maps influence and impact.',
    'P4-L1': 'The Risk Management and Sustainability Committee receives a summary of stakeholder feedback every quarter. Material issues from engagement are discussed by the Board once a year.',
    'P4-L2': 'Yes. Feedback from OEM customers on carbon footprints led to the FY2025-26 LCA studies and the green open access power contract. Community feedback on dust at Pithampur led to a new road-sweeping and tree-planting programme.',
    'P4-L3': 'Contract workers, women workers and nearby village communities are treated as vulnerable or marginalised groups. Actions included a contractor-neutral helpline, women\'s safety committees at every plant, and health camps in villages around Pithampur and Chakan.',
    # Principle 5
    'P5-E4': 'Yes. The Chief Human Resources Officer is the focal point. The Risk Management and Sustainability Committee oversees human rights.',
    'P5-E5': 'Complaints go through the grievance channels in P3, the POSH internal committees and the whistle-blower channel. Each case is investigated within 30 days and reported to the Audit Committee.',
    'P5-E8': 'The POSH and Whistle-blower Policies protect complainants. Identities are kept confidential and any retaliation is a disciplinary offence.',
    'P5-E9': 'Yes. Supplier and contractor agreements include clauses on child labour, forced labour, minimum wages, safety and non-discrimination.',
    'P5-E11': 'No significant risks were found. Minor gaps in contractor rest-day records were corrected.',
    'P5-L1': 'Grievances on wages led to a monthly wage-slip check for contract workers.',
    'P5-L2': 'The company did a human rights due diligence in FY2025-26 covering its own plants and suppliers covering {vca_hr}% of spend, following the UN Guiding Principles.',
    'P5-L3': 'Yes. All plants and the corporate office are accessible to differently-abled visitors.',
    'P5-L5': 'Three suppliers received corrective action plans on working hours. Follow-up audits are due in FY2026-27.',
    # Principle 6
    'P6-E2': 'No. None of the plants is a designated consumer under the Perform, Achieve and Trade (PAT) scheme.',
    'P6-E5': 'Yes. Pithampur, Hosur and Sanand run zero liquid discharge (ZLD) systems: effluent goes through an ETP, reverse osmosis and an evaporator, and the water is reused in cooling towers and washing. Chakan and Manesar send treated effluent to the common effluent treatment plant of their industrial estates.',
    'P6-E8': 'Yes. Projects in FY2025-26: furnace oil to natural gas at Pithampur heat treatment; induction billet heaters at Chakan; 1.2 MWp of new rooftop solar at Pithampur; 9,000 MWh of green open access power at Chakan; compressed air leak programme at all plants.',
    'P6-E10': 'Waste is segregated at source. Metal scrap goes back to steel mills and remelters. Used oil goes to authorised re-refiners. Spent emulsion and paint sludge go to co-processing in cement kilns. ETP sludge goes to the state TSDF. Coolant-free dry machining trials aim to cut spent emulsion. No hazardous chemicals are used in the products.',
    'P6-E11': 'None. No plant or office is in or near an ecologically sensitive area where environmental approvals or clearances are needed.',
    'P6-E12': 'No environmental impact assessment was needed for projects in FY2025-26. The Sanand expansion fell below the threshold for prior environmental clearance.',
    'P6-E13': 'Yes. The company complies with the Water Act, Air Act, Environment (Protection) Act and their rules. There were no cases of non-compliance in FY2025-26.',
    'P6-L3': 'Not applicable, as no operations are in ecologically sensitive areas.',
    'P6-L5': 'Yes. Each plant has a business continuity plan covering fire, flood, utility failure, cyber attacks and supply disruption, tested every year through drills.',
    'P6-L6': 'The main adverse impacts in the value chain are emissions from steel and aluminium making. The company is working with suppliers on scrap-based steel and secondary aluminium.',
    'P6-L8': 'Nil. The company did not generate or procure green credits under the Green Credit Rules, 2023 in FY2025-26. Its top ten value chain partners were not asked, as value chain disclosure applies only to the top 250 listed entities.',
    # Principle 7
    'P7-E1a': '5',
    'P7-E2': 'Not applicable. There were no adverse orders on anti-competitive conduct.',
    'P7-L1': 'The company takes part in policy discussions on auto component manufacturing, EV adoption and industrial decarbonisation only through its industry associations. It does not make political donations.',
    # Principle 8
    'P8-E1': 'No social impact assessment was required under applicable laws for projects in FY2025-26.',
    'P8-E2': 'Not applicable. No project needed rehabilitation and resettlement.',
    'P8-E3': 'Communities raise grievances through plant security desks, the CSR team, community meetings and the website. Each is logged and answered within 15 days.',
    'P8-L1': 'Not applicable, as no SIA was done.',
    'P8-L3': 'The company does not yet have a preferential procurement policy for vulnerable or marginalised groups. It buys canteen services and uniforms from women\'s self-help groups near Chakan and Hosur.',
    'P8-L4': 'Not applicable. The company owns no intellectual property based on traditional knowledge.',
    'P8-L5': 'Not applicable.',
    # Principle 9
    'P9-E1': 'Customers are vehicle makers. Complaints come through OEM quality portals, key account managers and supplier quality engineers. Each complaint is closed through an 8D problem-solving report. Customer satisfaction is tracked through OEM supplier scorecards.',
    'P9-E5': 'Yes. The Data Privacy Policy and Information Security Policy cover customer drawings, specifications and personal data, aligned with ISO/IEC 27001:2022 and the Digital Personal Data Protection Act, 2023.',
    'P9-E6': 'After the voluntary recall of one batch of steering knuckles, 100% magnetic crack detection was added on that line. There were no issues on advertising, delivery of essential services, cyber security or data privacy.',
    'P9-L1': 'Product and company information is at https://www.example.com (fictional) and on OEM supplier portals.',
    'P9-L2': 'Technical data sheets and fitment guides explain safe handling and fitment for aftermarket customers. OEM customers receive production part approval (PPAP) documents for every part.',
    'P9-L3': 'Not applicable. The company does not provide essential services.',
    'P9-L4': 'Yes. Part numbers, heat codes and handling instructions are marked on parts and packaging. OEM supplier scorecards serve as customer satisfaction surveys; the company met its scorecard targets with ten of its twelve domestic OEM customers.',
}

STAKEHOLDERS = [
    ['Employees and workers', 'No (contract workers and women workers: Yes)', 'Town halls, works committees, intranet, grievance channels', 'Daily to quarterly', 'Safety, wages, careers, well-being'],
    ['Customers (OEMs and distributors)', 'No', 'Key account meetings, OEM portals, supplier scorecards', 'Monthly', 'Quality, delivery, cost, carbon footprint'],
    ['Suppliers and contractors', 'Yes (MSME suppliers)', 'Supplier meets, audits, vendor portal', 'Quarterly', 'Code of conduct, payments, capacity building'],
    ['Investors and shareholders', 'No', 'AGM, earnings calls, stock exchange filings', 'Quarterly', 'Performance, strategy, ESG risks'],
    ['Communities', 'Yes', 'Village meetings, CSR projects, grievance desk', 'Monthly', 'Health, education, dust and noise'],
    ['Government and regulators', 'No', 'Filings, inspections, industry forums', 'As needed', 'Compliance, approvals, policy'],
]

ASSOCIATIONS = [
    ['Automotive Component Manufacturers Association of India (ACMA)', 'National'],
    ['Confederation of Indian Industry (CII)', 'National'],
    ['Society of Indian Automobile Manufacturers (SIAM), associate member', 'National'],
    ['Association of Indian Forging Industry (AIFI)', 'National'],
    ['Mahratta Chamber of Commerce, Industries and Agriculture', 'State'],
]
