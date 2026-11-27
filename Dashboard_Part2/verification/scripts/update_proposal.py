"""Apply verified additions to the original proposal, retaining its six sections."""
from pathlib import Path
import csv, json, re
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT=Path(__file__).resolve().parents[1]
PROJECT=ROOT.parent
S=json.loads((ROOT/'derived/audit_summary.json').read_text('utf-8'))
D=Document(ROOT/'backup/Fireworks_before_verification.docx')
P=list(D.paragraphs); T=list(D.tables)

def replace(i,text):
    P[i].text=text
    return P[i]

def after(anchor,text='',style=None):
    p=D.add_paragraph(text,style)
    anchor._p.addnext(p._p)
    return p

def table_after(anchor,headers,rows,widths):
    t=D.add_table(rows=1,cols=len(headers))
    for c,txt in zip(t.rows[0].cells,headers): c.text=txt
    for row in rows:
        for c,txt in zip(t.add_row().cells,row):c.text=str(txt)
    anchor._p.addnext(t._tbl)
    format_table(t,widths)
    return t

def paragraph_after_table(t,text,style=None):
    p=D.add_paragraph(text,style);t._tbl.addnext(p._p);return p

def format_table(t,widths=None):
    t.autofit=False;t.alignment=WD_TABLE_ALIGNMENT.CENTER
    if widths is None:
        widths=[1.35,5.15] if len(t.columns)==2 else [1.25,1.1,1.25,1.5,1.4]
    for col,w in zip(t.columns,widths):col.width=Inches(w)
    for ri,row in enumerate(t.rows):
        trpr=row._tr.get_or_add_trPr()
        ns=OxmlElement('w:cantSplit');trpr.append(ns)
        if ri==0:
            repeat=OxmlElement('w:tblHeader');trpr.append(repeat)
        for ci,cell in enumerate(row.cells):
            cell.width=Inches(widths[ci]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            pr=cell._tc.get_or_add_tcPr()
            borders=pr.find(qn('w:tcBorders'))
            if borders is None:borders=OxmlElement('w:tcBorders');pr.append(borders)
            for old in list(borders): borders.remove(old)
            for side in ['top','left','bottom','right']:
                edge=OxmlElement('w:'+side);edge.set(qn('w:val'),'single');edge.set(qn('w:sz'),'4');edge.set(qn('w:color'),'D1D5DB');borders.append(edge)
            for old in list(pr.findall(qn('w:tcMar'))):pr.remove(old)
            margins=OxmlElement('w:tcMar')
            for side in ['top','bottom','left','right']:
                e=OxmlElement('w:'+side);e.set(qn('w:w'),'85');e.set(qn('w:type'),'dxa');margins.append(e)
            pr.append(margins)
            shd=pr.find(qn('w:shd'))
            if shd is None:shd=OxmlElement('w:shd');pr.append(shd)
            shd.set(qn('w:fill'),'E9EEF3' if ri==0 else 'FFFFFF')
            for p in cell.paragraphs:
                p.paragraph_format.space_after=Pt(2);p.paragraph_format.space_before=Pt(2)
                p.paragraph_format.line_spacing=1.02;p.paragraph_format.keep_with_next=(ri==0)
                for r in p.runs:r.font.name='Calibri';r.font.size=Pt(10.5);r.font.color.rgb=RGBColor(0,0,0);r.bold=(ri==0)

def add_row(t,label,body):
    cells=t.add_row().cells;cells[0].text=label;cells[1].text=body

def link(p,label,url):
    h=OxmlElement('w:hyperlink');h.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
    r=OxmlElement('w:r');pr=OxmlElement('w:rPr');color=OxmlElement('w:color');color.set(qn('w:val'),'174A75');pr.append(color)
    u=OxmlElement('w:u');u.set(qn('w:val'),'single');pr.append(u);r.append(pr);t=OxmlElement('w:t');t.text=label;r.append(t);h.append(r);p._p.append(h)

# Preserve body content while giving headings real styles and keeping them with text.
normal=D.styles['Normal'];normal.font.name='Calibri';normal.font.size=Pt(11)
normal.paragraph_format.space_after=Pt(6);normal.paragraph_format.line_spacing=1.08
for name,size in [('Title',22),('Subtitle',12),('Heading 1',15),('Heading 2',12)]:
    s=D.styles[name];s.font.name='Calibri';s.font.size=Pt(size);s.font.color.rgb=RGBColor(0,0,0)
    s.paragraph_format.keep_with_next=True
    s.paragraph_format.space_before=Pt(12 if name.startswith('Heading') else 0)
    s.paragraph_format.space_after=Pt(6)
    pr=s.element.find(qn('w:pPr'))
    if pr is not None:
        for border in list(pr.findall(qn('w:pBdr'))):pr.remove(border)
for p in D.paragraphs:
    p.paragraph_format.widow_control=True
    for r in p.runs:
        r.font.name='Calibri'
        if not r.font.size or r.font.size.pt<=12:r.font.size=Pt(11)

replace(0,'Fireworks Drought and Wildfires in the United States').style='Title'
after(P[0],'Data Acquisition and Preparation Proposal','Subtitle')
replace(1,'Group members: ______________________________________________')
intro=after(P[1],'Verification date 29 October 2026')
after(intro,'We propose an interactive dashboard about reported fireworks-related wildfires and county-level drought in the contiguous United States. Official data access and a broader joining test support this design, while uneven county-code completeness limits comparisons across years. The verified evidence and reproducible checks accompany this proposal in the verification folder.')

heading_names={2:'1 Topic and Question Ladder',8:'2 Measurable Research Questions',32:'3 Evaluation of Candidate Data Sources',
 51:'4 Question Coverage Matrix and Data Integration',67:'5 Decision and Rationale',70:'6 AI Use Note',
 34:'Candidate A Forest Service wildfire records',40:'Candidate B County drought assessments',46:'Candidate C NOAA daily weather observations',
 53:'Join keys and timing',57:'Preparation decisions',66:'Compliance with the project requirements'}
for i,title in heading_names.items():
    replace(i,title).style='Heading 1' if i in [2,8,32,51,67,70] else 'Heading 2'
for i in [9,14,20,26]:
    P[i].paragraph_format.keep_with_next=True
    for r in P[i].runs:r.bold=True
for start,end in [(9,13),(14,18),(20,24),(26,30)]:
    for i in range(start,end):P[i].paragraph_format.keep_with_next=True
for i in [35,41,47]:P[i].paragraph_format.keep_with_next=True
replace(5,P[5].text.replace('Across the contiguous United States','Across the 48 contiguous states and the District of Columbia'))

replace(19,'County-weeks with no recorded fires will be included in frequency comparisons. A zero means no fire is recorded in FPA-FOD, not proof that no fire occurred. Reporting coverage and missing county identifiers will be displayed alongside counts. Year-boundary weeks will retain their number of observed days so that partial weeks are not compared as full weeks.')
replace(31,'Every comparison will display its sample size. As an initial display rule, groups with fewer than 10 matched fires will be flagged as sparse and excluded from county rankings; readers may inspect their records or aggregate to the state level. This is a project display rule, not a statistical guarantee. Counties without enough observations across drought levels will not support a within-county drought comparison.')
replace(33,'All three candidates were checked against official documentation and downloaded data on 29 October 2026. The retained evidence includes all 7,467 fireworks records under the study filters, a 100-record California comparison extract, 66,880 county-week drought records for a broader join test, and one NOAA station file. This audit establishes feasibility; it does not complete the nationwide analysis. References [1]-[11] and Appendix A identify the evidence.')

T[0].cell(1,1).text='The official archive provides bulk files and links to an ArcGIS REST service. Layer 0 is currently the seventh edition. Queries worked without an API key; at most 2,000 features are returned per response. We paginated in ascending objectid order. [1, 3]'
T[0].cell(2,1).text='The official seventh edition covers 1992-2024. We explicitly filter fire_year 2015-2024 and the 48 contiguous states plus DC. The live current-edition service may change, so its metadata and responses are archived locally. [1, 3]'
T[0].cell(7,1).text='The Forest Service catalog permits reuse without additional permission or fees and requests the dataset citation. This supports public display with attribution; the required credit is provided in Appendix B. [1]'
add_row(T[0],'Observed extract','7,467 fireworks records downloaded in four pages; 100 California records downloaded separately. Server-side count for all study causes: 803,537.')
add_row(T[0],'Quality checks','Fireworks: 7,467 unique FOD IDs; no missing dates or sizes and no nonpositive sizes. County FIPS missing in 1,490 records; all nonblank codes have five digits. The 100 California records have no missing dates, sizes or FIPS.')
replace(36,'The archive describes provenance and reuse; its metadata define the fields and units. The live layer schema was saved separately to document the exact API fields used. [1-3]')
replace(37,'The explicit study filter returned 803,537 fire records, of which 7,467 have nwcg_general_cause = Fireworks. The larger number is a server-side count; all 7,467 fireworks records were actually downloaded. The exact state list, WHERE clauses, field selection, retrieval times and SHA-256 checksums are retained in verification/scripts/verify_sources.py, derived/audit_summary.json and manifest.json.')
replace(38,'The fireworks extract has 7,467 distinct FOD IDs and no missing discovery dates or burned areas. Its first 100 records, ordered by objectid, include 70 missing county codes; the separate California extract includes none. These ordered samples are access checks, not representative estimates of nationwide quality.')
replace(39,'Across the complete fireworks extract, 1,490 records (19.95%) lack county FIPS, leaving 5,977 potentially eligible for county matching. Missingness is uneven: 43.02%-46.67% in 2015-2017, 3.05% in 2020, and 0% in 2021-2024. Appendix A reports each year, and the evidence folder includes a full state breakdown. A matched-only time series could therefore reflect changing data completeness as well as changing fire activity.')

T[1].cell(2,1).text='Official historical weekly statistics cover the proposed study period. We checked one county through 2015-2024 and downloaded all counties in CA, TX, FL and WA for 2015, 2020 and 2024. [4]'
T[1].cell(7,1).text='NDMC permits reuse of its credited material on its website and related websites with attribution and no implied endorsement. Third-party credits must be respected. Official USDM maps have a separate prescribed credit. [6, 7]'
add_row(T[1],'Observed extract','Broader test: 66,880 distinct county-assessment rows across 418 counties and 160 assessment dates in three selected years. Additional checks: California June-July 2024, 580 rows; Modoc County 2015-2024, 523 rows.')
add_row(T[1],'Quality checks','No duplicate county-date keys, missing cells, out-of-range percentages or violations of cumulative category ordering. No missing county-assessment combinations or internal weekly gaps within any state-year extract.')
replace(42,'The API documentation, DSCI definition, production timeline and permission pages were opened and saved with the downloaded responses. [4-8]')
replace(43,'A California request for 1 June-31 July 2024 returned 580 rows (58 counties and 10 assessments), dated 28 May-30 July. The API includes the preceding assessment whose validity interval overlaps the requested start date. These records contain no missing cells or duplicate county-date keys.')
replace(44,'The returned fields include MapDate, FIPS, County, State, None, D0-D4, ValidStart, ValidEnd and StatisticFormatID. Modoc County returned 523 assessments from 30 December 2014 through 31 December 2024, with seven-day spacing. The broader four-state test contains 66,880 unique rows; the gaps between the three selected years are deliberate sampling gaps, not missing weekly data.')
replace(45,'The downloads use statisticsType=1, the cumulative format: D1 is the percentage in moderate drought or worse. DSCI = D0 + D1 + D2 + D3 + D4, using these cumulative percentages; its range is 0-500 index points. It is a derived experimental summary, not a percentage or an independent measurement. [4, 5]')

T[2].cell(7,1).text='NOAA generally allows reuse of its own public-domain content with attribution and no implied endorsement. We checked NOAA-produced US station observations; this is not a blanket license assertion for all international inputs or third-party content. [11]'
add_row(T[2],'Observed extract','Station USW00023232, Sacramento AP ASOS. Selected TMAX, TMIN, PRCP and AWND for 2015-2024: 480 station-month-variable lines expand to 3,653 station-days.')
add_row(T[2],'Quality checks','TMAX and TMIN have no missing values; PRCP and AWND each have 3. There are 172 trace-precipitation flags and no nonblank quality flags in the selected variables. Preserve all flags.')
replace(48,'NOAA supplies the product page, station inventory, fixed-width format README and reuse guidance. The saved release string is 3.35-upd-2026102717, based on 3.35-por-2026102323. [9-11]')
replace(49,'The complete station file and inventory were downloaded, then filtered to 2015-2024 and the four selected variables. The parsed output contains 3,653 distinct days. Missing value -9999 becomes null; nonblank quality flags would also be excluded from numeric analyses. Trace precipitation remains explicitly flagged rather than silently interpreted as an ordinary zero. The raw file and parsed table are retained for inspection.')

# Make coverage descriptions precise without changing the research scope.
T[3].cell(3,2).text='Context only; no drought measure'
T[3].cell(3,3).text='Weather context; no fire cause'
T[3].cell(3,4).text='Station geography; needs spatial matching'
replace(54,'The event-to-assessment join is many-to-one: fips_code = FIPS, followed by the latest MapDate on or before the discovery date, with age limited to 0-6 days. Dates are handled as calendar dates; ArcGIS epoch milliseconds are decoded in UTC to preserve the published date. Validate unique county-date keys before joining, retain every input fire in an audit table, and assign an explicit exclusion reason rather than silently dropping unmatched records.')
replace(55,'This is retrospective alignment to assessed conditions. USDM uses observations through Tuesday morning and publishes on Thursday, so a Tuesday-dated assessment was not necessarily available before a Tuesday or Wednesday fire. The dashboard will label assessment dates and will not claim to reconstruct real-time information. Weekly county percentages also do not identify drought at an individual ignition point. [8]')
replace(56,'The expanded test includes every downloaded fireworks record in California, Texas, Florida and Washington for 2015, 2020 and 2024: 280 fires. These states and years were selected to exercise several geographies and early, middle and late study years, not to estimate a national match rate. Of the 280 fires, 66 lack FIPS and 214 have valid codes across 86 counties. All 214 eligible fires matched a county assessment aged 0-6 days: 100% of eligible records and 76.43% of all test records. No eligible record lacked an assessment.')
rows=[]
for r in S['join_panel']['by_state_year']:
    rows.append([r['state'],r['year'],r['fires'],r['missing_or_invalid_fips'],r['matched'],f"{r['matched_pct_all']:.1f}%"])
rows.append(['Total','',280,66,214,'76.4%'])
jt=table_after(P[56],['State','Year','All fires','No FIPS','Matched','Match of all'],rows,[.65,.65,.8,.95,.85,1.6])
note=paragraph_after_table(jt,'Table 1. Join results by state and year. Every row with eligible records has a 100% eligible-record match rate. TX 2015 has no eligible record, so its eligible-record rate is undefined. Detailed records and exclusion reasons are in derived/fireworks_join_panel.csv; denominators are in derived/join_summary.csv.')

replace(58,'Preserve the original downloads, version metadata and retrieval manifest. The current-edition Forest Service endpoint must be checked against the saved seventh-edition schema before future refreshes; do not silently combine editions.')
replace(59,'Store both county keys as five-character strings, preserving leading zeros. Do not infer a county from a partial code or county name. Any future coordinate-to-county recovery requires a separately documented boundary source, boundary vintage and spatial check.')
replace(60,'Check unique FOD IDs and county-date drought keys before joining. Check date/year consistency, positive fire sizes, percentages in 0-100, and cumulative order D0 >= D1 >= D2 >= D3 >= D4. Flag unexplained failures before aggregation.')
replace(61,'Assign cause groups in this order: Fireworks when nwcg_general_cause is Fireworks; Other human when classification is Human and general cause is another known cause; Natural when classification is Natural. Keep missing or unknown general causes separate, including records labeled Human with an unresolved detailed cause.')
replace(62,'Retain missing-FIPS fires for holiday timing and state summaries. County drought analyses use matched records and disclose exclusions by state and year. Compare the main 2015-2024 results with a 2021-2024 sensitivity view, where the fireworks extract has no missing FIPS; this does not remove other reporting biases.')
replace(63,'Build a county-week scaffold before counting fires so that weeks with no recorded events remain visible. A missing drought assessment stays null. Flag uncertain reporting coverage and partial weeks; do not interpret recorded counts as population-normalized risk or risk per fireworks use.')
replace(64,'Show sample size, missing-FIPS rate and join success rate beside geographic comparisons. Do not rank a county-year with fewer than 10 matched fires; aggregate to the state level when useful. Do not infer a temporal increase from matched counts alone when completeness changes.')
replace(65,'Use medians and upper quartiles alongside total burned area, with log-scaled displays where appropriate. Keep D1 and DSCI as related drought descriptors rather than independent evidence. Freeze these preparation rules before interpreting substantive results.')

field_heading=after(P[65],'Fields and derived measures','Heading 2')
field_rows=[
 ['fod_id; objectid','FPA-FOD','Identifiers','Use fod_id for event uniqueness; objectid for stable page ordering within this saved service snapshot.'],
 ['discovery_date; fire_year','FPA-FOD','Calendar date; year','Temporal attributes. Discovery is not necessarily ignition time.'],
 ['state; fips_code','FPA-FOD','2-letter state; 5-digit county','Geographic categories; fips_code is the county join key.'],
 ['nwcg_cause_classification; nwcg_general_cause','FPA-FOD','Categories','Use the mutually exclusive mapping above; retain unknowns.'],
 ['fire_size','FPA-FOD','Acres','Raw quantitative measure of final burned area.'],
 ['FIPS; MapDate','USDM','5-digit county; assessment date','Unique county-week key for matching.'],
 ['D0; D1; D2; D3; D4','USDM','Percent of county area','Raw cumulative quantitative fields. D1 means moderate drought or worse; D2 means severe drought or worse.'],
 ['DSCI','Derived from USDM','Index points 0-500','Sum cumulative D0-D4. These inputs are correlated; DSCI is not independent of them.'],
 ['fire_count','Derived from events','Recorded fires per county-week','Count unique FOD IDs after building the county-week scaffold.'],
 ['median_size; upper_quartile_size','Derived from events','Acres per fire','Median and 75th percentile in the chosen cause/place/time group; disclose n.'],
 ['fireworks_share','Derived from events','Percent','100 x fireworks / all fires with a known detailed cause under the same filters; undefined if denominator is zero.'],
]
ft=table_after(field_heading,['Field','Source','Unit or type','Meaning and handling'],field_rows,[1.85,.8,1.1,2.75])
paragraph_after_table(ft,'At least three quantitative attributes are available directly as fire_size, D1 and D2; DSCI and counts are additional derived measures. The retained D0-D4 fields express related aspects of drought, not five independent environmental factors.')

T[4].cell(2,1).text='803,537 eligible fire records are verified by a saved server count. Actual retained raw extracts already include 7,467 fireworks events plus 66,880 distinct drought county-weeks (74,347 records), before supplementary samples. This does not claim that the full all-cause dataset has been downloaded.'
T[4].cell(5,1).text='Raw: fire_size (acres), D1 and D2 (county area percentages). Additional derived measures: DSCI and fire_count. Related drought fields are explicitly identified as correlated.'
T[4].cell(7,1).text='Downloads came directly from the Forest Service, USDM and NOAA; NOAA is evaluated but not included in the initial analytical join.'
T[4].cell(8,1).text='The selected publishers permit the planned public reuse subject to attribution and relevant conditions. Appendix B provides the links and credits; no endorsement is implied.'
T[4].cell(9,1).text='The downloaded fire extracts use an explicit field allowlist of event IDs, dates, cause labels, fire size and geographic codes. They exclude fire names and other unnecessary free text. Drought tables contain area statistics; no personal names or contact fields are used.'

replace(68,'We selected FPA-FOD and the U.S. Drought Monitor because they support the central questions about the timing and size of fireworks-related fires and their association with county drought. The broader test confirms that valid county codes and dates can be joined. NOAA GHCN-Daily was evaluated with a downloaded station sample but rejected from the initial design because station-to-fire matching and additional weather-quality checks would expand the project. Missing county identifiers remain the main integration concern: 19.95% of fireworks records are affected, disproportionately in earlier years. We will disclose this loss, preserve unmatched records for eligible questions, and compare against the 2021-2024 sensitivity view.')
replace(71,'ChatGPT assisted with topic brainstorming, candidate discovery, question refinement, code writing, data retrieval and this proposal. On 29 October 2026, AI-assisted code downloaded official responses and recomputed the reported counts, missingness summaries and join results. Raw responses, source snapshots, exact request URLs, retrieval times, SHA-256 hashes and the verification script are retained in the accompanying verification folder.')
replace(72,'Verification confirmed all three candidates and the county-date join for 214 of 214 eligible fires in the broader test. It also corrected the all-cause study count to 803,537 under an explicit state list, revealed large differences in missing county codes across years, preserved the distinction between Natural and lightning, and distinguished assessment dates from publication dates. NOAA was evaluated but omitted from the initial join. The NOAA reuse policy was verified through web browsing because direct scripted access to that policy page returned HTTP 403; this access limitation is recorded separately.')
replace(73,'These checks establish access and data feasibility, not a July 4 peak, a drought effect or causation. The complete fireworks subset and the specified drought extracts have been downloaded and audited; full nationwide all-cause cleaning, joining and substantive analysis remain subsequent work. A successful sample join does not establish a nationwide match rate.')

# Append concise evidence and source registers while retaining the required six sections.
P[74]._element.getparent().remove(P[74]._element)
h=D.add_paragraph('Appendix A Verification evidence and reproduction','Heading 1')
D.add_paragraph('All evidence paths below are relative to the verification folder beside this document. manifest.json records the exact URL, final URL, timestamp, response size and SHA-256 of each successfully downloaded response. The offline command below validates these hashes before recomputing the audit. Source material and raw data are retained unchanged.')
et=D.add_table(rows=1,cols=2)
for c,x in zip(et.rows[0].cells,['Evidence','Location and purpose']):c.text=x
for row in [
 ['Official sources','sources/ contains Forest Service metadata and schema, USDM API/method/permission pages, and NOAA format/version material. noaa_policy_review.json records the browser-based policy check.'],
 ['Fire data','raw/count_*.json contains server counts; raw/fireworks_*.json contains the four download pages; raw/california_100.json contains the comparison sample.'],
 ['Drought data','raw/usdm_STATE_YEAR.csv contains the 12 state-year extracts. The additional California and Modoc checks have descriptive filenames in raw/.'],
 ['Weather data','raw/USW00023232.dly and raw/ghcnd-stations.txt contain the downloaded station data and inventory. derived/noaa_station_days.csv preserves parsed values and flags.'],
 ['Audit results','derived/audit_summary.json; derived/join_summary.csv; derived/fireworks_join_panel.csv; derived/fireworks_missingness_by_year.csv and by_state.csv.'],
 ['Reproduction','scripts/verify_sources.py uses only the Python 3 standard library. Run python verification/scripts/verify_sources.py --offline from the project folder. Omit --offline to download any missing inputs; existing verified snapshots remain cached.'],
 ]:
    for c,x in zip(et.add_row().cells,row):c.text=x
format_table(et,[1.3,5.2])
D.add_paragraph('Scope and query definitions','Heading 2')
D.add_paragraph('Study years are inclusive, 2015-2024. The geographic allowlist is AL, AZ, AR, CA, CO, CT, DE, DC, FL, GA, ID, IL, IN, IA, KS, KY, LA, ME, MD, MA, MI, MN, MS, MO, MT, NE, NV, NH, NJ, NM, NY, NC, ND, OH, OK, OR, PA, RI, SC, SD, TN, TX, UT, VT, VA, WA, WV, WI and WY. The fireworks subset additionally requires nwcg_general_cause = Fireworks. Each query requests only the fields listed in audit_summary.json and orders by objectid. Pagination offsets are 0, 2000, 4000 and 6000.')
D.add_paragraph('The join audit uses CA, TX, FL and WA in 2015, 2020 and 2024, without first discarding missing county codes. USDM requests use CountyStatistics/GetDroughtSeverityStatisticsByAreaPercent, the state abbreviation as aoi, 1 January-31 December as the requested interval, and statisticsType=1. Actual assessment dates may include the preceding December assessment. The saved manifest contains the complete encoded requests.')
D.add_paragraph('County-code missingness in all fireworks records','Heading 2')
mt=D.add_table(rows=1,cols=4)
for c,x in zip(mt.rows[0].cells,['Year','Fireworks records','Missing county FIPS','Excluded from county join']):c.text=x
for r in S['fireworks_by_year']:
    for c,x in zip(mt.add_row().cells,[r['fire_year'],r['records'],r['missing_or_invalid_fips'],f"{r['excluded_pct']:.2f}%"]):c.text=str(x)
for c,x in zip(mt.add_row().cells,['Total','7,467','1,490','19.95%']):c.text=x
format_table(mt,[.7,1.6,1.8,2.4])
D.add_paragraph('Missingness is also geographically uneven: for example, SD has 493 missing codes among 997 fireworks records, MT has 384 among 845, and WA has 151 among 441. These are data-completeness figures, not estimates of fire risk. Full state results are saved in derived/fireworks_missingness_by_state.csv.')

h=D.add_paragraph('Appendix B Sources and public display credits','Heading 1')
D.add_paragraph('All links below were checked on 29 October 2026. Numbered references support the source assessments and preparation rules above. Links to the actual data requests and archived files are retained in manifest.json.')
refs=[
 ('1','Short K C 2026 Spatial wildfire occurrence data for the United States 1992-2024 FPA_FOD_20260615 Seventh Edition','Forest Service Research Data Archive. Dataset citation, version and reuse permission.','https://www.fs.usda.gov/rds/archive/catalog/RDS-2013-0009.7'),
 ('2','Forest Service seventh-edition metadata','Field definitions, acres, county codes, collection and limitations.','https://www.fs.usda.gov/rds/archive/products/RDS-2013-0009.7/_metadata_RDS-2013-0009.7.html'),
 ('3','Forest Service current-edition ArcGIS layer 0','Exact API schema and query entry point; checked as seventh edition.','https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_FireOccurrenceCurrentEdition_01/MapServer/0'),
 ('4','US Drought Monitor web service documentation','County statistics, request parameters and cumulative versus categorical formats.','https://droughtmonitor.unl.edu/DmData/DataDownload/WebServiceInfo.aspx'),
 ('5','Akyuz F A 2017 Drought Severity and Coverage Index','USDM method and formula; 0-500 index-point scale.','https://droughtmonitor.unl.edu/About/AbouttheData/DSCI.aspx'),
 ('6','National Drought Mitigation Center web policy','Attribution-based reuse of NDMC material and conditions.','https://drought.unl.edu/WebPolicy.aspx'),
 ('7','US Drought Monitor permission','Credit wording for reproduced official maps.','https://droughtmonitor.unl.edu/About/Permission.aspx'),
 ('8','What is the US Drought Monitor','Collection method and Tuesday assessment versus Thursday publication.','https://droughtmonitor.unl.edu/About/WhatistheUSDM.aspx'),
 ('9','NOAA NCEI GHCN Daily product page','Dataset origin and access methods.','https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily'),
 ('10','NOAA GHCN Daily README','Fixed-width layout, units, missing codes, flags and recommended citation.','https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt'),
 ('11','NOAA Education and Outreach frequently asked questions','Using NOAA content section; credit, third-party content and endorsement conditions.','https://www.noaa.gov/office-education/outreach-communication/faq'),
]
for num,title,desc,url in refs:
    p=D.add_paragraph();r=p.add_run('['+num+'] '+title+'. ');r.bold=True;p.add_run(desc+' ');link(p,'Official source',url)
    p.paragraph_format.keep_together=True
    p.paragraph_format.space_after=Pt(4)
    p.paragraph_format.line_spacing=1.0
D.add_paragraph('Credits for the public dashboard','Heading 2')
D.add_paragraph('FPA-FOD: Short, Karen C. 2026. Spatial wildfire occurrence data for the United States, 1992-2024 [FPA_FOD_20260615]. 7th Edition. Fort Collins, CO: Forest Service Research Data Archive. DOI: 10.2737/RDS-2013-0009.7.')
D.add_paragraph('Drought data: U.S. Drought Monitor, National Drought Mitigation Center at the University of Nebraska-Lincoln and its USDA, NOAA and NASA partners. Accessed 29 October 2026. Project charts are derived analyses; they are not official USDM maps or endorsements. If an official map is reproduced, use the exact current credit supplied by reference [7].')
D.add_paragraph('DSCI: Akyuz, F. A. 2017. Drought Severity and Coverage Index. United States Drought Monitor. Reference [5].')
D.add_paragraph('NOAA candidate: Menne and colleagues, 2012. Global Historical Climatology Network - Daily, Version 3.35. NOAA NCEI. DOI: 10.7289/V5D21VHZ. Subset: USW00023232, TMAX/TMIN/PRCP/AWND, 2015-2024; accessed 29 October 2026. This source is evaluated but not used in the initial dashboard join.')

for t in T:format_table(t)
# Consolidate prose already covered by the comparable candidate tables.
replace(36,'Source references: archive and reuse [1], field metadata [2], and the saved live API schema [3].')
replace(37,'The saved all-cause count is 803,537; all 7,467 fireworks records were downloaded. The exact filters, selected fields, request URLs, retrieval times and checksums are retained in the script, audit_summary.json and manifest.json.')
replace(38,'The first 100 fireworks records contain 70 missing FIPS codes, illustrating why an ordered sample should not be generalized; the full-extract result below is the relevant completeness measure.')
replace(42,'Supporting documentation: API [4], DSCI [5], reuse [6, 7] and assessment timeline [8].')
replace(43,'The smaller California request spans 1 June-31 July 2024 but returns assessments dated 28 May-30 July, because the preceding assessment overlaps the start date. Modoc returns 523 weekly dates from 30 December 2014 to 31 December 2024. Both checks contain no missing cells or duplicate keys.')
replace(44,'In addition to county identifiers and D0-D4, the responses contain None, ValidStart, ValidEnd and StatisticFormatID. The gaps between the broader panel\'s three selected years are deliberate; each individual state-year extract has complete county-week combinations.')
replace(48,'Saved NOAA release: 3.35-upd-2026102717, based on 3.35-por-2026102323. Product, format and reuse references: [9-11].')
replace(49,'The raw station file, inventory and parsed daily values are retained. Missing value -9999 becomes null; nonblank quality flags would exclude values from numerical summaries. Preserve trace-precipitation flags rather than silently treating traces as ordinary zeros.')

# Keep short comparison tables intact and prevent a lone final row.
for table in [T[3],jt]:
    for row in table.rows[:-1]:
        for c in row.cells:
            for p in c.paragraphs:p.paragraph_format.keep_with_next=True
for table in [ft,T[4],et,mt]:
    for c in table.rows[-2].cells:
        for p in c.paragraphs:p.paragraph_format.keep_with_next=True
for c in jt.rows[-1].cells:
    for p in c.paragraphs:p.paragraph_format.keep_with_next=True
P[52].paragraph_format.keep_with_next=True
P[73].paragraph_format.keep_together=True
for p in D.paragraphs:
    if p.style.name=='Normal':
        p.paragraph_format.space_before=Pt(0)
        p.paragraph_format.space_after=Pt(5)
        p.paragraph_format.line_spacing=1.05
    if p.style.name in ['Title','Subtitle','Heading 1','Heading 2']:
        for r in p.runs:
            r.font.color.rgb=RGBColor(0,0,0)
            r.font.size=D.styles[p.style.name].font.size
        pr=p._p.get_or_add_pPr()
        for el in list(pr.findall(qn('w:pBdr'))):pr.remove(el)
    p.paragraph_format.widow_control=True
# Footers make the expanded evidence appendices easy to reference.
for section in D.sections:
    section.header_distance=Inches(.4);section.footer_distance=Inches(.4)
    p=section.footer.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    r=p.add_run();r.font.size=Pt(9)
    fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');r._r.addnext(fld)
D.core_properties.title='Fireworks Drought and Wildfires in the United States'
D.core_properties.subject='Data acquisition and preparation proposal with verified evidence'
D.save(PROJECT/'Fireworks(1).docx')
print('Updated',PROJECT/'Fireworks(1).docx')
