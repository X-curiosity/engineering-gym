"""Read individual exercises from fixed educational sources. Never run source TeX."""
from functools import lru_cache
from html.parser import HTMLParser
from io import BytesIO
import logging
import math
import re
import time
from unicodedata import normalize
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler
from xml.etree import ElementTree as ET

from exercises import COURSES, MIT

OCW = 'https://ocw.mit.edu/courses/'
MODEL = 'https://www.ibiblio.org/kuphaldt/socratic/model/'
REPO = 'openstax/osbooks-university-physics-bundle'
CNXML = f'https://raw.githubusercontent.com/{REPO}/main/modules/'
HOSTS = {'ocw.mit.edu', 'www.ibiblio.org', 'raw.githubusercontent.com'}
UA = 'EngineeringGym/1.1 (+https://github.com/X-curiosity/engineering-gym)'
last = {}
logging.getLogger('pypdf').setLevel(logging.ERROR)


class DirectOnly(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


@lru_cache(maxsize=24)
def download(url):
    parts = urlsplit(url)
    if parts.scheme != 'https' or parts.netloc not in HOSTS or '..' in parts.path or parts.query or parts.fragment:
        raise ValueError('Unexpected source URL')
    delay = 2.1 if parts.netloc == 'www.ibiblio.org' else .45
    time.sleep(max(0, last.get(parts.netloc, 0) + delay - time.monotonic()))
    last[parts.netloc] = time.monotonic()
    limit = 4_000_000 if url.endswith('.pdf') else 1_500_000
    with build_opener(DirectOnly).open(Request(url, headers={'User-Agent': UA}), timeout=9) as response:
        data = response.read(limit+1)
    if not data or len(data) > limit:
        raise ValueError('Unexpected document size')
    return data


def clean(text):
    return ' '.join(normalize('NFKC', text).replace('\xad','').split())


class Resource(HTMLParser):
    pdf = None
    licensed = False

    def handle_starttag(self, tag, attrs):
        if tag != 'a':
            return
        a = dict(attrs)
        if 'download-file' in (a.get('class') or '').split():
            self.pdf = a.get('href')
        if a.get('href') == 'https://creativecommons.org/licenses/by-nc-sa/4.0/':
            self.licensed = True


@lru_cache(maxsize=12)
def document(course, slug):
    from pypdf import PdfReader
    from pypdf.errors import PyPdfError
    root = COURSES[course][2]
    if not re.fullmatch('[a-z0-9_-]+', slug):
        raise ValueError('Unexpected resource name')
    page = Resource()
    page.feed(download(f'{OCW}{root}/resources/{slug}/').decode())
    if not page.licensed or not re.fullmatch(f'/courses/{root}/[A-Za-z0-9_.-]+[.]pdf',page.pdf or ''):
        raise ValueError('Cannot confirm MIT resource or license')
    url = 'https://ocw.mit.edu'+page.pdf
    data = download(url)
    if not data.startswith(b'%PDF-'):
        raise ValueError('Not a PDF')
    try:
        pdf = PdfReader(BytesIO(data))
        return url, [clean(p.extract_text()) for p in pdf.pages[:4]]
    except (PyPdfError, KeyError, TypeError, RecursionError, OverflowError) as exc:
        raise ValueError('Could not read course PDF') from exc


def source(key, label, link, where, author, solution=None):
    record = dict(key=key, name=label, link=link, where=where, credit=author)
    if solution:
        record['solution'] = solution
    return record


def mit_source(course, slug, loc, url, page, solution=None):
    code, author, _ = COURSES[course]
    return source(f'mit/{slug}/{loc}', 'MIT OCW', f'{url}#page={page}', code+' · '+loc, author, solution)


def mit_exercise(topic, record):
    course, slug, number, loc, pattern, expected, title, level, prompt, *rest = record
    url,pages = document(course,slug)
    match = re.search(pattern, pages[number-1])
    if not match or match.groups() != expected:
        raise ValueError('Source problem changed: '+title)
    return [title,topic,level,prompt.format(*match.groups()),*rest,mit_source(course,slug,loc,url,number)]


# OpenStax review questions with stable exercise IDs. Check both the problem
# statement's inputs and presence of an answer before selecting it.
PHYSICS = {
  12: [
    ('m58404','1167585748069','2','4-2-heat-engines','Heat Engines',r'([\d.]+) J of work.*?([\d.]+) J of heat',('100.0','50.0'),
     'Where the Heat Goes',0,'A heat engine delivers {0} J of work and rejects {1} J to the surroundings. What is its thermal efficiency as a percentage?',100*2/3,'%',
     'Account for both destinations of the input heat.','η = W / (W + Qout)','Add output work to rejected heat to get 150 J of input.|Divide 100 by 150 and convert to percent.','Thermal efficiency','Thermal_efficiency'),
    ('m58397','1172100584093','2','3-3-first-law-of-thermodynamics','First Law',r'([\d.]+) J of work.*?increased by ([\d.]+) J',('500','80'),
     'Expanding Gas',1,'A gas performs {0} J of boundary work as its internal energy rises by {1} J. Find the heat transferred into the gas.',580,'J',
     'Work done by the gas carries energy out.','Q = ΔU + Wout','Take the work done by the gas as positive.|The heat input must supply both the 500 J leaving as work and the 80 J retained.','First law','First_law_of_thermodynamics'),
    ('m58406','1167583627980','2','4-5-the-carnot-cycle','Carnot Cycle',r'(20)°C and (200)°C extracts (1000) J',('20','200','1000'),
     'The Reversible Limit',2,'An engine draws {2} J per cycle from a reservoir at {1} °C with a sink at {0} °C. Find the maximum work per cycle.',1000*180/473.15,'J',
     'Convert both temperatures to kelvin.','Wmax = Qin (1 − Tc/Th)','The hot and cold temperatures are 473.15 K and 293.15 K.|A reversible engine reaches the limit. Multiply 1,000 J by 180/473.15.','Carnot cycle','Carnot_heat_engine')],
  3: [
    ('m58609','1170901514534','3','10-3-radioactive-decay','Radioactive Decay (a)',r'strontium-(91).*?is (9.70) h',('91','9.70'),
     'A Strontium Clock',1,'The half-life of strontium-{0} is {1} hours. What is its decay constant per second?',math.log(2)/34920,'s⁻¹',
     'Convert the half-life into seconds.','λ = ln(2) / T½','The half-life lasts 9.70 × 3,600 = 34,920 seconds.|Divide ln(2) by 34,920.','Decay constant','Radioactive_decay'),
    ('m58609','1170901642410','3','10-3-radioactive-decay','Radioactive Decay',r'(2.40)×10−2.*?half-life is (6.00) h.*?After (36.0) h',('2.40','6.00','36.0'),
     'Six Half-Lives',0,'A sample starts with {0} × 10⁻² mol of nuclei. The half-life is {1} h. How many moles of the original isotope remain after {2} h?',.024/64,'mol',
     'Halve the initial quantity once per half-life.','n(t) = n₀ × 2^(−t/T½)','Divide 36 by 6 to count six half-lives.|Divide the original 0.024 mol by 2⁶.','Exponential decay','Half-life')],
  11: [
    ('m58309','1165037867393','1','7-3-work-energy-theorem','Work–Energy Theorem',r'(60.0)-kg.*?from (2.00) to (8.00).*?of (25.0) m.*?of (30.0) N',('60.0','2.00','8.00','25.0','30.0'),
     'Sprint into a Headwind',2,'Over {3} m, a {0} kg sprinter speeds up from {1} to {2} m/s against {4} N of drag. Find the average backward force the runner applies to the track.',102,'N',
     'Compute the net force first, then account for drag.','Ftrack = m(v² − u²)/(2d) + Fdrag','The kinetic energy increases by 1,800 J. Divide by 25 m for 72 N of net force.|Add 30 N of drag. The runner applies the same magnitude in the opposite direction.','Work and energy','Work_(physics)'),
    ('m58309','1165038183594','1','7-3-work-energy-theorem','Work–Energy Theorem',r'(10)-N.*?(20)-kg.*?(8.0) m',('10','20','8.0'),
     'A Cart on a Smooth Floor',0,'A {0} N push moves a stationary {1} kg cart through {2} m on a frictionless level floor. Find its final speed.',math.sqrt(8),'m/s',
     'The work becomes kinetic energy.','v = √(2Fd/m)','The force does 80 J of work.|Set ½ × 20 × v² equal to 80 and take the positive root.','Work and energy','Kinetic_energy')]
}


def physics_exercise(topic, rec):
    module, serial, vol, section, loc, pattern, expected, title, level, prompt, *rest = rec
    xml = download(CNXML+module+'/index.cnxml')
    if b'<!DOCTYPE' in xml:
        raise ValueError('DTD not accepted')
    root = ET.fromstring(xml)
    item = root.find(f'.//{{*}}exercise[@id="fs-id{serial}"]')
    if item is None or item.find('{*}solution') is None or item.find('{*}problem') is None:
        raise ValueError('Missing OpenStax exercise or answer')
    question = clean(''.join(item.find('{*}problem').itertext()))
    match = re.search(pattern,question)
    if not match or match.groups()!=expected:
        raise ValueError('Exercise changed: '+title)
    base = f'https://openstax.org/books/university-physics-volume-{vol}/pages/'
    # The chapter problem pages collect exercises from the individual sections.
    url = base + section.split('-')[0] + '-problems#fs-id'+serial
    ref = source('openstax/'+serial, 'OpenStax', url, 'University Physics '+vol+' · '+loc,
                 'S. J. Ling, J. Sanny, W. Moebs and OpenStax contributors')
    return [title,topic,level,prompt.format(*match.groups()),*rest,ref]


def worksheet(module, heading):
    url = MODEL+'mod_'+module
    text = download(url+'.latex').decode()
    if 'Creative Commons Attribution License International 4.0' not in text[:600]:
        raise ValueError('Unknown worksheet license')
    marker = r'\subsection{'+heading+'}'
    if marker not in text:
        raise ValueError('Missing worksheet section')
    return clean(text.split(marker,1)[1].split(r'\vfil',1)[0])


def model_ref(module, heading, part):
    return source(f'model/{module}/{heading}/{part}', 'ModEL', MODEL+'mod_'+module+'.pdf',
                  heading+' · '+part, 'Tony R. Kuphaldt, Modular Electronics Learning Project')


def engineering(topic):
    if topic == 2:
        module,heading='matterenergy','Analog-digital converter signals'
        text=worksheet(module,heading)
        if '5 Volts DC = 255 counts' not in text:
            raise ValueError('Unexpected ADC scale')
        for i,v in enumerate(re.findall(r'\$V_\{in\}\$ = (\d+\.\d+) Volts',text)):
            if not 0<float(v)<5:
                continue
            yield [f'Digitizing {v} V',2,0,f'An ADC maps 0 V to code 0 and 5 V to 255. Using this linear endpoint calibration, what integer code is nearest to {v} V?',
                   round(float(v)*51),'counts','Use the slope between the calibrated endpoints.','code = round(255V / 5)',
                   f'The slope is 51 counts per volt.|Multiply {v} by 51 and round to the nearest whole code.','ADC scaling','Analog-to-digital_converter',model_ref(module,heading,f'item {i+1}')]
        for i,v in enumerate(re.findall(r'Output count = (\d+) ',text)):
            if not 0<int(v)<255:
                continue
            yield [f'Voltage at Code {v}',2,1,f'An 8-bit ADC is calibrated to 0 V at code 0 and 5 V at code 255. Which input voltage corresponds to code {v} under linear interpolation?',
                   int(v)/51,'V','Reverse the conversion from voltage to counts.','V = 5 × code / 255',
                   f'Each step represents 5/255 V.|Multiply by {v}.','ADC scaling','Analog-to-digital_converter',model_ref(module,heading,f'item {i+4}')]
    if topic == 8:
        module='ohm'
        for head in ['Voltage, Current, and Resistance calculations','Power, Voltage, Current, and Resistance calculations']:
            text=worksheet(module,head).split(r'\end{itemize}')[0]
            units={'Voltage':('Volts','V'),'Current':('Amperes','A'),'Resistance':('Ohms','Ω'),'Power':('Watts','W')}
            for i,item in enumerate(text.split(r'\item ')[1:],1):
                pairs=re.findall(r'(Voltage|Current|Resistance|Power) = (\d+(?:\.\d+)?) (Volts|Amperes|Ohms|Watts)\b',item)
                if len(pairs)!=2 or not all(units[k][0]==u and 0<float(v)<10000 for k,v,u in pairs):
                    continue
                (a,x,u),(b,y,w)=pairs
                rule={('Voltage','Resistance'):('Current','I = V/R',float(x)/float(y)),
                      ('Current','Resistance'):('Voltage','V = IR',float(x)*float(y)),
                      ('Voltage','Current'):('Resistance','R = V/I',float(x)/float(y)),
                      ('Power','Current'):('Resistance','R = P/I²',float(x)/float(y)**2),
                      ('Power','Voltage'):('Current','I = P/V',float(x)/float(y))}.get((a,b))
                if not rule:
                    continue
                target,formula,answer=rule
                inputs=f'{x} {units[a][1]} and {y} {units[b][1]}'
                yield [f'{target} from {a} and {b}',8,int(a=='Power'),f'A single resistor operates at {inputs}. Calculate the {target.lower()}.',
                       answer,units[target][1],'Use Ohm’s law and the definition of electrical power.',formula,
                       f'Use the relation {formula}.|Substitute {inputs}, with both quantities already in SI units.','Resistive circuits','Ohm%27s_law',model_ref(module,head,f'item {i}')]
        head='Number of time constants'
        text=worksheet('capacitor',head)
        scale={'':1,'k':1000,'μ':1e-6,'n':1e-9,'p':1e-12}
        text=text.replace(r'$\Omega$','Ω').replace(r'$\mu$','μ')
        pattern=r'R = ([\d.]+) (k?)Ω, C = ([\d.]+) ([μnp])F ; ([\d.]+) sec'
        for i,(r,rp,c,cp,t) in enumerate(re.findall(pattern,text),1):
            tau=float(r)*scale[rp]*float(c)*scale[cp]
            if not 0 < tau < 100 or not 0 < float(t) < 60:
                continue
            yield [f'RC Decay · {c} {cp}F',8,1,f'A {r} {rp}Ω resistor discharges a {c} {cp}F capacitor. How many time constants elapse in {t} seconds?',
                   float(t)/tau,'time constants','Convert the resistance to ohms and capacitance to farads.','n = t / (RC)',
                   f'One time constant is RC = {tau:.6g} s.|Divide {t} s by this time.','RC time constant','RC_time_constant',model_ref('capacitor',head,f'item {i}')]
    if topic == 0:
        head='Hydroelectric generator ratings'
        text=worksheet('powerfactor',head)
        for i,match in enumerate(re.finditer(r'(\d+) MW.{0,40}?(\d+) kV.{0,40}?(\d+\.\d+) kA',text)):
            p,v,a=match.groups()
            if i > 1 or not (0<float(p)<2000 and 0<float(v)<100 and 0<float(a)<100):
                continue
            rating=['continuous','overload'][i]
            yield [f'Grand Coulee · {rating} rating',0,2,f'At its {rating} rating a balanced three-phase alternator delivers {p} MW with line voltage {v} kV and line current {a} kA. Find its power factor as a percentage.',
                   100*float(p)/(math.sqrt(3)*float(v)*float(a)),'%','Use line quantities in the three-phase apparent power equation.',
                   'PF = P / (√3 Vₗ Iₗ)',f'The apparent power is √3 × {v} × {a} MVA.|Divide {p} MW by that magnitude and convert to percent.',
                   'Power factor','Power_factor',model_ref('powerfactor',head,rating)]
        head='Power factor from wattmeter'
        match=re.search(r'voltage is (\d+) V .*?current is (\d+) Amperes .*?registers (\d+) kW',worksheet('powerfactor',head))
        if match and match.groups()==('600','48','20'):
            v,i,p=match.groups()
            yield ['The Power Triangle',0,1,f'A sinusoidal single-phase load draws {i} A RMS at {v} V RMS. Its real power is {p} kW. Find the magnitude of the phase angle between voltage and current.',
                   math.degrees(math.acos(20000/28800)),'degrees','Apparent power is the product of RMS voltage and current.','φ = arccos(P / VI)',
                   'The apparent power is 600 × 48 = 28,800 VA.|Divide 20,000 W by 28,800 VA and take the inverse cosine in degrees.','Power factor','Power_factor',model_ref('powerfactor',head,'phase angle')]
    if topic == 13:
        head='Miscalibrated speedometer'
        match=re.search(r'actual road speed is (\d+) km/h, this speedometer reads ([\d.]+) km/h',worksheet('feedback',head))
        if match and match.groups()==('50','47.5'):
            v,m=match.groups()
            yield ['Speed Sensor Bias',13,1,f'A linear speed sensor reads zero at rest and {m} km/h at an actual {v} km/h. A feedback controller holds the indicated speed at {v} km/h. Find the true speed.',
                   50/.95,'km/h','The controller tracks the measured speed.','v = reference / sensor gain',
                   'The sensor gain is 47.5/50 = 0.95.|Divide the displayed target of 50 by 0.95.','Feedback control','Feedback',model_ref('feedback',head,'speed error')]
        head="Harold Black's gain formula"
        match=re.search(r'nearly\) (\d+).*?open-loop gain of ([\d,]+)',worksheet('feedback',head))
        if match and match.groups()==('5','200,000'):
            g,a=match.groups()
            yield ['Amplifier Feedback',13,2,f'An amplifier has open-loop gain {a}. With a fraction β of the output subtracted from the input, what positive β sets the closed-loop gain to {g}?',
                   .2-1/200000,'ratio','Take the reciprocal of the closed-loop gain.','G = A / (1 + Aβ)',
                   'Rearrange the gain equation to obtain 1/G = 1/A + β.|Subtract 1/200,000 from 1/5.','Negative feedback amplifier','Negative-feedback_amplifier',model_ref('feedback',head,'gain calculation')]

# Courses whose assignment and answer PDFs share an exercise heading.
# Keep notation and diagrams in the original documents for these longer tasks.
PAIRS = {
    7: ('math','mit6_042jf10_rec{:02}','mit6_042jf10_rec{:02}_sol',range(2,26),'Discrete mathematics','Discrete_mathematics','List the hypotheses and the claim separately. Test the smallest example.','Induction uses P(0) and P(n) ⇒ P(n+1) for all n ≥ 0.'),
    1: ('prob','mit6_041f10_assn{:02}','mit6_041f10_assn{:02}_sol',range(3,12),'Probability','Probability_theory','Define the event and write its probability in terms of simpler events.','P(A ∩ B) = P(A ∣ B) P(B)'),
    2: ('bits','mit6_004s09_tutor{:02}','mit6_004s09_tutor{:02}_sol',range(3,22),'Digital systems','Digital_electronics','Start with the inputs, outputs and legal states. Check one boundary case.','n binary signals can represent at most 2ⁿ states.'),
    6: ('econ','mit14_01_f23_pset{}_pdf','mit14_01_f23_pset{}sol_pdf',range(3,9),'Microeconomics','Microeconomics','Identify each decision maker and which variables they control.','Profit = total revenue − total cost'),
    10: ('linear','mit18_06scf11_ses{}prob','mit18_06scf11_ses{}sol',
         [f'{part}-{n}' for part,size in [(1,12),(2,11),(3,11)] for n in range(1,size+1) if (part,n) not in [(1,2),(1,5)]],
         'Linear algebra','Linear_algebra','Check matrix shapes and write down the linear transformations involved.','An m × n matrix maps n input coordinates to m output coordinates.'),
    14: ('signals','homework-{}','homework-{}-solutions',range(3,15),'Signals and systems','Signal_processing','Determine the time domain and note any boundary or initial conditions.','For a discrete LTI system, y[n] = Σ x[k]h[n−k].')
}


def paired(topic, used):
    course,problem,answer,numbers,concept,article,hint,formula = PAIRS[topic]
    prefix = OCW+COURSES[course][2]
    index = download(prefix+'/sitemap.xml').decode()
    attempts = 0
    for number in numbers:
        slug, sol = problem.format(number), answer.format(number)
        if any(key.startswith('mit/'+slug+'/') for key in used):
            continue
        if not all(f'/resources/{s}/' in index for s in (slug,sol)):
            continue
        if attempts >= 3:
            break
        attempts += 1
        url, pages = document(course,slug)
        solution, answers = document(course,sol)
        # Match the same first numbered exercise and initial words in both
        # files. A PDF pair with no common question is never auto-published.
        pattern = {10:r'Problem (\d+\.1): ', 2:r'Problem (1)\. ', 6:r'accepted\. (1) ',
                   7:r'Recitation \d+ (1) (?:Team )?Problem: '}.get(topic,r'\b(1)\. ')
        for page,text in enumerate(pages[:2],1):
            found = re.search(pattern,text)
            if not found:
                continue
            fragment = text[found.end():found.end()+100]
            words = re.findall('[A-Za-z]{2,}',fragment)[:5]
            if len(words)<4 or re.search(r'#\d+|textbook|Strang\)',fragment):
                break
            for i,reply in enumerate(answers,1):
                if found.group(1) not in reply or ' '.join(words) not in ' '.join(re.findall('[A-Za-z]{2,}',reply)):
                    continue
                kind={2:'Tutorial',7:'Recitation',10:'Session',14:'Homework'}.get(topic,'Set')
                loc=f'{kind} {number} · Problem {found[1]}'
                ref=mit_source(course,slug,loc,url,page,solution+f'#page={i}')
                title=f'{concept} · {kind} {number}'
                return [title,topic,2,f'Work through problem {found[1]} in the linked MIT {COURSES[course][0]} {kind.lower()} {number}. Keep the original notation and justify your answer.',None,'worksheet',
                        hint,formula,'Compare each part with the course solution. Check the assumptions as well as the result.',concept,article,ref]
            break


def choose(topic, used):
    """Only skip reviewed entries when already published or no longer available."""
    for record in MIT.get(topic, []):
        key = f'mit/{record[1]}/{record[3]}'
        if key not in used:
            try:
                return mit_exercise(topic,record)
            except (ValueError, IndexError):
                logging.warning('Skipping unverified MIT exercise %s', key)
    for record in PHYSICS.get(topic, []):
        if 'openstax/'+record[1] not in used:
            try:
                return physics_exercise(topic,record)
            except (ValueError, ET.ParseError):
                logging.warning('Skipping unverified OpenStax exercise %s', record[1])
    if topic in (0,2,8,13):
        for row in engineering(topic):
            if row[-1]['key'] not in used:
                return row
    if topic in PAIRS:
        return paired(topic,used)


def valid_source(ref):
    if not isinstance(ref,dict) or not all(isinstance(ref.get(k),str) and 0 < len(ref[k]) <= 350
            for k in ['name','key','link','where','credit']):
        return False
    origins={'MIT OCW':OCW,'ModEL':MODEL,'OpenStax':'https://openstax.org/books/'}
    return (ref['name'] in origins and ref['link'].startswith(origins[ref['name']])
            and ('solution' not in ref or (ref['name']=='MIT OCW' and isinstance(ref['solution'],str)
                 and ref['solution'].startswith(OCW))))
